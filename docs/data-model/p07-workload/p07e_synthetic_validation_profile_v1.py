#!/usr/bin/env python3
"""Deterministic P-07-E Synthetic Validation Profile v1.0 corpus generator.

Synthetic fixture generation only: no database, search engine, load generator,
production IAM adapter, or performance benchmark is contacted or exercised.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator

PROFILE_ID = "P07E-SYNTHETIC-VALIDATION-PROFILE-1.0"
SEED_DEFAULT = 20261219


@dataclass(frozen=True)
class Counts:
    entities: int = 100_000
    relations: int = 1_000_000
    content_revisions: int = 250_000
    search_documents: int = 100_000
    actors: int = 10_000


APPROVED_COUNTS = Counts()
NODE_TYPES = tuple(f"K-{i:02d}" for i in range(1, 10))
RELATION_TYPES = tuple(f"REL-{i:03d}" for i in range(1, 31))
SOURCE_KINDS = ("knowledge_entity", "content_revision", "relation", "learning_path", "publication_event")
LOCALES = ("en", "ru", "de")
TEXT_BANDS = (("short", 50, 200, 50), ("medium", 201, 2_000, 35), ("long", 2_001, 12_000, 15))


def quotas(total: int, percentages: tuple[int, ...]) -> list[int]:
    """Largest-remainder integer quotas; stable left-to-right tie breaking."""
    raw = [total * p / 100 for p in percentages]
    base = [int(x) for x in raw]
    order = sorted(range(len(raw)), key=lambda i: (raw[i] - base[i], -i), reverse=True)
    for index in order[:total - sum(base)]:
        base[index] += 1
    return base


def equal_counts(total: int, buckets: int) -> list[int]:
    base, extra = divmod(total, buckets)
    return [base + (1 if i < extra else 0) for i in range(buckets)]


def labels(total: int, values: tuple[str, ...], percentages: tuple[int, ...]) -> list[str]:
    return [value for value, count in zip(values, quotas(total, percentages)) for _ in range(count)]


def equal_labels(total: int, values: tuple[str, ...]) -> list[str]:
    return [value for index, value in enumerate(values)
            for _ in range(total // len(values) + (1 if index < total % len(values) else 0))]


def graph_degrees(entity_count: int) -> list[int]:
    """Approved graph B: 80% × 4, 15% × 12, 5% × 100 outgoing edges."""
    if entity_count % 20:
        raise ValueError("graph B requires entity_count divisible by 20")
    return ([4] * (entity_count * 80 // 100)
            + [12] * (entity_count * 15 // 100)
            + [100] * (entity_count * 5 // 100))


def revision_counts(entity_count: int) -> list[int]:
    if entity_count % 20:
        raise ValueError("revision profile requires entity_count divisible by 20")
    return ([1] * (entity_count // 2) + [2] * (entity_count * 30 // 100)
            + [4] * (entity_count * 15 // 100) + [16] * (entity_count * 5 // 100))


def text_of(length: int, seed_index: int, locale: str) -> str:
    phrases = {
        "en": f"synthetic knowledge graph evidence concept {seed_index:06d} ",
        "ru": f"синтетические знания граф доказательство понятие {seed_index:06d} ",
        "de": f"synthetisches Wissen Graph Beleg Begriff {seed_index:06d} ",
    }
    token = phrases[locale]
    return (token * (length // len(token) + 1))[:length]


def iter_records(seed: int, counts: Counts = APPROVED_COUNTS) -> Iterator[dict]:
    if counts.relations != counts.entities * 10:
        raise ValueError("approved graph B requires exactly 10 relations per entity on average")
    if counts.search_documents % 5:
        raise ValueError("five source kinds require search_documents divisible by five")
    n = counts.entities

    node_types = [x for x in NODE_TYPES for _ in range(n // len(NODE_TYPES))]
    node_types.extend(NODE_TYPES[i] for i in range(n - len(node_types)))
    lifecycle = labels(n, ("Active", "Retired", "Merged"), (70, 20, 10))
    entity_locales = equal_labels(n, LOCALES)
    alias_buckets = labels(n, ("none", "few", "many"), (60, 30, 10))
    degrees = graph_degrees(n)
    rev_counts = revision_counts(n)

    for i in range(n):
        bucket = alias_buckets[i]
        alias_count = 0 if bucket == "none" else (1 + i % 3 if bucket == "few" else 4 + i % 9)
        yield {
            "dataset": "entities", "id": f"ent-{i:06d}", "node_type": node_types[i],
            "lifecycle": lifecycle[i], "locale": entity_locales[i], "alias_bucket": bucket,
            "aliases": [f"{entity_locales[i]}-alias-{i:06d}-{j:02d}" for j in range(alias_count)],
            "out_degree": degrees[i], "revision_count": rev_counts[i],
        }

    relation_no = 0
    for source_index, degree in enumerate(degrees):
        for edge_index in range(degree):
            target_index = (source_index + edge_index + 1) % n
            yield {
                "dataset": "relations", "id": f"rel-{relation_no:07d}",
                "source_ref": f"ent-{source_index:06d}", "target_ref": f"ent-{target_index:06d}",
                "relation_type": RELATION_TYPES[relation_no % len(RELATION_TYPES)],
                "state": "Active" if relation_no % 5 else "Retired",
            }
            relation_no += 1

    revision_total = sum(rev_counts)
    if revision_total != counts.content_revisions:
        raise ValueError(f"revision profile requires {revision_total} revisions, got {counts.content_revisions}")
    revision_locales = equal_labels(counts.content_revisions, LOCALES)
    revision_no = 0
    for entity_index, amount in enumerate(rev_counts):
        for version in range(1, amount + 1):
            yield {
                "dataset": "content_revisions", "id": f"rev-{revision_no:06d}",
                "entity_ref": f"ent-{entity_index:06d}", "revision_no": version,
                "locale": revision_locales[revision_no],
            }
            revision_no += 1

    docs_per_kind = counts.search_documents // len(SOURCE_KINDS)
    doc_source_kinds = [kind for kind in SOURCE_KINDS for _ in range(docs_per_kind)]
    doc_locales = equal_labels(counts.search_documents, LOCALES)
    doc_publication = labels(counts.search_documents, ("Published", "Draft", "Retracted"), (70, 20, 10))
    doc_visibility = labels(counts.search_documents, ("Public", "Restricted", "Private"), (70, 20, 10))
    doc_freshness = labels(counts.search_documents, ("current", "stale"), (90, 10))
    band_names = tuple(x[0] for x in TEXT_BANDS)
    doc_bands = labels(counts.search_documents, band_names, tuple(x[3] for x in TEXT_BANDS))
    band_bounds = {name: (low, high) for name, low, high, _ in TEXT_BANDS}

    for i in range(counts.search_documents):
        kind = doc_source_kinds[i]
        if kind == "knowledge_entity":
            source_ref = f"ent-{i % n:06d}"
        elif kind == "content_revision":
            source_ref = f"rev-{i % counts.content_revisions:06d}"
        elif kind == "relation":
            source_ref = f"rel-{i % counts.relations:07d}"
        elif kind == "learning_path":
            source_ref = f"learning-path-{i:06d}"
        else:
            source_ref = f"publication-event-{i:06d}"
        low, high = band_bounds[doc_bands[i]]
        body_length = low + (i % (high - low + 1))
        body = text_of(body_length, i, doc_locales[i])
        if len(body) != body_length:
            raise RuntimeError(f"synthetic body length mismatch for doc-{i:06d}")
        yield {
            "dataset": "search_documents", "id": f"doc-{i:06d}",
            "source_kind": kind, "source_ref": source_ref,
            "publication_state": doc_publication[i], "visibility": doc_visibility[i],
            "is_current": doc_freshness[i] == "current", "projection_state": doc_freshness[i],
            "locale": doc_locales[i], "text_band": doc_bands[i],
            "body_length": body_length, "body": body,
        }

    for i in range(counts.actors):
        yield {"dataset": "actors", "id": f"actor-{i:05d}", "synthetic": True}


def expected_counts(counts: Counts) -> dict[str, int]:
    return {
        "entities": counts.entities, "relations": counts.relations,
        "content_revisions": counts.content_revisions,
        "search_documents": counts.search_documents, "actors": counts.actors,
    }


def write_corpus(seed: int, output: Path, counts: Counts = APPROVED_COUNTS) -> dict:
    digest = hashlib.sha256()
    record_counts: Counter[str] = Counter()
    dist: dict[str, Counter[str]] = {k: Counter() for k in (
        "node_type", "lifecycle", "entity_locale", "relation_type", "alias_bucket", "out_degree",
        "revision_count", "locale", "content_revision_locale", "search_document_locale",
        "text_band", "publication_state", "visibility", "projection_state", "source_kind",
    )}
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("wb") as raw, gzip.GzipFile(
        filename="", mode="wb", fileobj=raw, compresslevel=6, mtime=0
    ) as gz:
        for record in iter_records(seed, counts):
            line = (json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n").encode("utf-8")
            digest.update(line)
            gz.write(line)
            record_counts[record["dataset"]] += 1
            for key in dist:
                if key not in record:
                    continue
                value = record[key]
                if key == "locale":
                    if record["dataset"] == "entities":
                        dist["entity_locale"][str(value)] += 1
                    else:
                        target = "content_revision_locale" if record["dataset"] == "content_revisions" else "search_document_locale"
                        dist[target][str(value)] += 1
                else:
                    dist[key][str(value)] += 1

    actual = {key: record_counts[key] for key in expected_counts(counts)}
    expected = expected_counts(counts)
    if actual != expected:
        raise RuntimeError(f"record count mismatch: expected={expected}, actual={actual}")

    expected_dist = {
        "node_type": Counter(dict(zip(NODE_TYPES, equal_counts(counts.entities, len(NODE_TYPES))))),
        "lifecycle": Counter(dict(zip(("Active", "Retired", "Merged"), quotas(counts.entities, (70, 20, 10))))),
        "entity_locale": Counter(dict(zip(LOCALES, equal_counts(counts.entities, len(LOCALES))))),
        "relation_type": Counter(dict(zip(RELATION_TYPES, equal_counts(counts.relations, len(RELATION_TYPES))))),
        "alias_bucket": Counter(dict(zip(("none", "few", "many"), quotas(counts.entities, (60, 30, 10))))),
        "out_degree": Counter({"4": counts.entities * 80 // 100, "12": counts.entities * 15 // 100, "100": counts.entities * 5 // 100}),
        "revision_count": Counter({"1": counts.entities // 2, "2": counts.entities * 30 // 100, "4": counts.entities * 15 // 100, "16": counts.entities * 5 // 100}),
        "content_revision_locale": Counter(dict(zip(LOCALES, equal_counts(counts.content_revisions, len(LOCALES))))),
        "search_document_locale": Counter(dict(zip(LOCALES, equal_counts(counts.search_documents, len(LOCALES))))),
        "text_band": Counter(dict(zip(("short", "medium", "long"), quotas(counts.search_documents, (50, 35, 15))))),
        "publication_state": Counter(dict(zip(("Published", "Draft", "Retracted"), quotas(counts.search_documents, (70, 20, 10))))),
        "visibility": Counter(dict(zip(("Public", "Restricted", "Private"), quotas(counts.search_documents, (70, 20, 10))))),
        "projection_state": Counter(dict(zip(("current", "stale"), quotas(counts.search_documents, (90, 10))))),
        "source_kind": Counter({kind: counts.search_documents // len(SOURCE_KINDS) for kind in SOURCE_KINDS}),
    }
    for key, expected_values in expected_dist.items():
        actual_values = Counter(dist[key])
        if actual_values != expected_values:
            raise RuntimeError(
                f"distribution mismatch for {key}: expected={dict(expected_values)}, actual={dict(actual_values)}"
            )

    return {
        "profile_id": PROFILE_ID, "status": "PASS", "seed": seed,
        "python": sys.version.split()[0], "counts": actual, "records_total": sum(actual.values()),
        "logical_jsonl_sha256": digest.hexdigest(), "compressed_corpus_bytes": output.stat().st_size,
        "corpus_file": output.name,
        "approved_parameters": {
            "graph_degree_variant": "B", "graph_out_degree_percent": {"4": 80, "12": 15, "100": 5},
            "revisions_per_entity_percent": {"1": 50, "2": 30, "4": 15, "16": 5},
            "entity_types": "K-01..K-09 equal quotas; max count delta 1",
            "lifecycle_percent": {"Active": 70, "Retired": 20, "Merged": 10},
            "relation_types": "REL-001..REL-030 equal quotas; max count delta 1",
            "languages": "en/ru/de equal quotas; max count delta 1 per dataset",
            "text_length_percent": {"short_50_200": 50, "medium_201_2000": 35, "long_2001_12000": 15},
            "aliases_percent": {"none": 60, "one_to_three": 30, "four_to_twelve": 10},
            "publication_percent": {"Published": 70, "Draft": 20, "Retracted": 10},
            "visibility_percent": {"Public": 70, "Restricted": 20, "Private": 10},
            "projection_freshness_percent": {"current": 90, "stale": 10},
            "search_source_kinds": {kind: counts.search_documents // len(SOURCE_KINDS) for kind in SOURCE_KINDS},
            "concurrency_targets": {"sustained": 100, "burst": 500}, "repeats_per_phase": 5,
        },
        "realized_distributions": {k: dict(sorted(v.items())) for k, v in dist.items() if k != "locale"},
        "limitations": [
            "Synthetic corpus generation and structural validation only; no DB/search engine is loaded.",
            "No concurrent requests, latency, throughput, EXPLAIN, resource or SLO benchmark is run.",
            "No production IAM/RLS, module-owner adapters, real user data or production traffic distribution is represented.",
            "learning_path and publication_event source references are synthetic fixture identifiers, not separate source tables.",
            "Q01-Q18 known-answer checksums remain separate contract fixtures; no relevance labels are inferred.",
        ],
    }


def self_test() -> dict:
    small = Counts(entities=100, relations=1_000, content_revisions=250,
                   search_documents=100, actors=10)
    a = list(iter_records(SEED_DEFAULT, small))
    b = list(iter_records(SEED_DEFAULT, small))

    def hash_rows(rows: list[dict]) -> str:
        h = hashlib.sha256()
        for row in rows:
            h.update((json.dumps(row, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n").encode())
        return h.hexdigest()

    if hash_rows(a) != hash_rows(b):
        raise RuntimeError("same-seed fixture self-test is not deterministic")
    counts = Counter(row["dataset"] for row in a)
    if dict(counts) != expected_counts(small):
        raise RuntimeError(f"small fixture counts mismatch: {dict(counts)}")
    entities = [r for r in a if r["dataset"] == "entities"]
    if Counter(str(e["out_degree"]) for e in entities) != Counter({"4": 80, "12": 15, "100": 5}):
        raise RuntimeError("graph B degree distribution mismatch")
    revisions = [r for r in a if r["dataset"] == "content_revisions"]
    per_entity = Counter(r["entity_ref"] for r in revisions)
    if Counter(str(v) for v in per_entity.values()) != Counter({"1": 50, "2": 30, "4": 15, "16": 5}):
        raise RuntimeError("revision distribution mismatch")
    return {
        "status": "PASS", "records": len(a), "same_seed_sha256": hash_rows(a),
        "checks": ["determinism", "exact dataset counts", "graph B degree quotas", "revision quotas"],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=SEED_DEFAULT)
    parser.add_argument("--output-dir", type=Path, default=Path("artifacts"))
    args = parser.parse_args()
    test = self_test()
    output = args.output_dir / "hla-growing-public-profile-001.jsonl.gz"
    result = write_corpus(args.seed, output)
    result["self_test"] = test
    manifest = args.output_dir / "hla-growing-public-profile-001.manifest.json"
    manifest.write_text(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
