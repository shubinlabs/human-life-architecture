"""Validate Q01-Q18 stable ID bindings against the full generated corpus.

This checks fixture-to-corpus identity only. It does not execute search queries,
evaluate relevance, load candidate engines, or measure performance.
"""
import argparse
import gzip
import hashlib
import json
from pathlib import Path

PREFIX_DATASET = {
    "ent-": "entities",
    "rev-": "content_revisions",
    "rel-": "relations",
    "doc-": "search_documents",
    "actor-": "actors",
}


def digest(value):
    encoded = json.dumps(value, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def collect_bindings(catalog):
    logical_to_corpus = {}
    corpus_to_logical = {}
    for case in catalog.get("cases", []):
        logical_ids = case.get("expected_ids", [])
        corpus_ids = case.get("expected_corpus_ids", [])
        if len(logical_ids) != len(corpus_ids) or not logical_ids:
            raise ValueError(f"{case.get('case_id')}: logical/corpus ID cardinality mismatch")
        if case.get("expected_corpus_ids_sha256") != digest(corpus_ids):
            raise ValueError(f"{case.get('case_id')}: corpus ID checksum mismatch")
        for logical_id, corpus_id in zip(logical_ids, corpus_ids):
            previous = logical_to_corpus.setdefault(logical_id, corpus_id)
            if previous != corpus_id:
                raise ValueError(f"logical ID has conflicting corpus bindings: {logical_id}")
            reverse = corpus_to_logical.setdefault(corpus_id, logical_id)
            if reverse != logical_id:
                raise ValueError(f"corpus ID is assigned to multiple logical IDs: {corpus_id}")
            if not any(corpus_id.startswith(prefix) for prefix in PREFIX_DATASET):
                raise ValueError(f"unknown corpus ID namespace: {corpus_id}")
    if len(catalog.get("cases", [])) != 18:
        raise ValueError("catalogue must contain exactly Q01-Q18")
    return logical_to_corpus


def validate(corpus_path, manifest_path, catalog_path, report_path):
    catalog = json.loads(Path(catalog_path).read_text(encoding="utf-8"))
    manifest = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    logical_to_corpus = collect_bindings(catalog)
    corpus_to_logical = {value: key for key, value in logical_to_corpus.items()}
    found = {}
    rows_scanned = 0

    with gzip.open(corpus_path, "rt", encoding="utf-8") as stream:
        for line in stream:
            rows_scanned += 1
            record = json.loads(line)
            record_id = record.get("id")
            if record_id not in corpus_to_logical:
                continue
            if record_id in found:
                raise ValueError(f"duplicate stable corpus ID in generated stream: {record_id}")
            expected_dataset = next(
                dataset for prefix, dataset in PREFIX_DATASET.items()
                if record_id.startswith(prefix)
            )
            if record.get("dataset") != expected_dataset:
                raise ValueError(
                    f"{record_id}: expected dataset {expected_dataset}, got {record.get('dataset')}"
                )
            found[record_id] = record.get("dataset")

    missing = sorted(set(corpus_to_logical) - set(found))
    if missing:
        raise ValueError(f"stable corpus IDs absent from generated corpus: {missing}")

    report = {
        "status": "PASS",
        "binding_version": catalog.get("corpus_binding_version"),
        "profile_id": manifest.get("profile_id"),
        "seed": manifest.get("seed"),
        "logical_jsonl_sha256": manifest.get("logical_jsonl_sha256"),
        "records_scanned": rows_scanned,
        "query_cases_bound": len(catalog["cases"]),
        "unique_logical_ids": len(logical_to_corpus),
        "unique_corpus_ids_found": len(found),
        "bindings": [
            {
                "logical_id": logical_id,
                "corpus_record_id": corpus_id,
                "dataset": found[corpus_id],
            }
            for logical_id, corpus_id in sorted(logical_to_corpus.items())
        ],
        "limitations": [
            "Identity binding only; no query execution or engine result is evaluated.",
            "No relevance labels, ranking quality, candidate parity, ACL completeness or performance are inferred.",
            "No candidate engine is loaded or contacted.",
        ],
    }
    Path(report_path).parent.mkdir(parents=True, exist_ok=True)
    Path(report_path).write_text(
        json.dumps(report, indent=2, sort_keys=True, ensure_ascii=False) + "\\n",
        encoding="utf-8",
    )
    print(json.dumps(report, indent=2, sort_keys=True, ensure_ascii=False))
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--corpus", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--query-catalog", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    validate(args.corpus, args.manifest, args.query_catalog, args.report)


if __name__ == "__main__":
    main()
