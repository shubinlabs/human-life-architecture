"""Validate the bounded P07-E synthetic fixture contract; no engine access."""
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent / "fixtures"


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def validate():
    manifest = read("fixture_manifest.json")
    queries = read("query_catalog.json")
    acl = read("acl_matrix.json")
    workload = read("workload_contract.json")
    errors = []

    profile = manifest.get("approved_growth_profile", {})
    expected = {
        "entities": 100_000, "relations": 1_000_000,
        "revisions": 250_000, "search_documents": 100_000,
        "actors": 10_000, "logical_jsonl_sha256":
        "ec74df05b47bf1f2f3b68412dfcfeb32ca857f69ba2786d2247ec3afd7c72461",
    }
    if profile != expected:
        errors.append("approved growth profile metadata mismatch")

    cases = queries.get("cases", [])
    if len(cases) != 18 or {c.get("case_id") for c in cases} != {
        f"Q{i:02d}" for i in range(1, 19)
    }:
        errors.append("query catalogue must contain Q01-Q18 exactly once")
    if any(not c.get("expected_ids") or not c.get("request") for c in cases):
        errors.append("query case missing request or expected IDs")

    for case in cases:
        ids_digest = hashlib.sha256(json.dumps(
            case.get("expected_ids", []), separators=(",", ":"), ensure_ascii=False
        ).encode("utf-8")).hexdigest()
        descriptor = {key: case.get(key) for key in (
            "case_id", "family", "language", "principal", "request", "expected_ids"
        )}
        case_digest = hashlib.sha256(json.dumps(
            descriptor, separators=(",", ":"), ensure_ascii=False
        ).encode("utf-8")).hexdigest()
        if case.get("expected_ids_sha256") != ids_digest:
            errors.append(f"known-answer ID checksum mismatch: {case.get('case_id')}")
        if case.get("case_checksum_sha256") != case_digest:
            errors.append(f"known-answer case checksum mismatch: {case.get('case_id')}")

        corpus_ids = case.get("expected_corpus_ids", [])
        if len(corpus_ids) != len(case.get("expected_ids", [])) or not corpus_ids:
            errors.append(f"corpus binding cardinality mismatch: {case.get('case_id')}")
        if any(not re.fullmatch(r"(ent-[0-9]{6}|rev-[0-9]{6}|rel-[0-9]{7}|doc-[0-9]{6}|actor-[0-9]{5})", x) for x in corpus_ids):
            errors.append(f"invalid stable corpus ID namespace: {case.get('case_id')}")

    sample = manifest.get("sample_fixture", {})
    entity_ids = {e.get("id") for e in sample.get("entities", [])}
    if len(entity_ids) != len(sample.get("entities", [])):
        errors.append("duplicate sample entity IDs")
    for relation in sample.get("relations", []):
        if relation.get("source") not in entity_ids or relation.get("target") not in entity_ids:
            errors.append(f"dangling relation: {relation.get('id')}")

    resources = {r.get("id"): r for r in acl.get("resources", [])}
    if {r.get("visibility") for r in resources.values()} != {"public", "restricted", "closed"}:
        errors.append("ACL fixture must cover public/restricted/closed")
    for scenario in acl.get("scenarios", []):
        if scenario.get("resource") not in resources:
            errors.append(f"ACL scenario has unknown resource: {scenario.get('id')}")

    # WS-B: request mix, lifecycle overlay and ordered phase semantics.
    mix = workload.get("operation_mix", {})
    operations = mix.get("operations", [])
    if sum(x.get("percent", 0) for x in operations if x.get("family") == "read") != 90:
        errors.append("WS-B read operation shares must total 90%")
    if sum(x.get("percent", 0) for x in operations if x.get("family") == "write") != 10:
        errors.append("WS-B write operation shares must total 10%")
    if sum(x.get("percent", 0) for x in operations) != 100:
        errors.append("WS-B operation shares must total 100%")
    if mix.get("read_percent") != 90 or mix.get("write_percent") != 10:
        errors.append("WS-B read/write summary mismatch")
    mapped_cases = {case_id for operation in operations for case_id in operation.get("query_cases", [])}
    if mapped_cases != {f"Q{i:02d}" for i in range(1, 19)}:
        errors.append("WS-B operation families must map Q01-Q18 exactly as a set")
    lifecycle = workload.get("lifecycle", {})
    if lifecycle.get("initial_state_distribution_percent") != {"active": 70, "retired": 20, "merged": 10}:
        errors.append("WS-B initial lifecycle distribution must preserve Synthetic Validation Profile v1.0")
    transitions = lifecycle.get("allowed_transitions", [])
    if sum(x.get("percent_of_overlay_events", 0) for x in transitions) != 100:
        errors.append("WS-B lifecycle transition shares must total 100%")
    if lifecycle.get("overlay_event_count") != 10000 or not lifecycle.get("overlay_is_separate_from_request_mix"):
        errors.append("WS-B lifecycle overlay must be a separate 10,000-event fixture")
    if any(x.get("from") == "merged" for x in transitions):
        errors.append("WS-B merged lifecycle state must remain terminal")
    phases = workload.get("phases", [])
    if [x.get("id") for x in phases] != [f"P{i}" for i in range(9)]:
        errors.append("WS-B phases must be ordered P0-P8 exactly once")
    phase_map = {x.get("id"): x for x in phases}
    if phase_map.get("P3", {}).get("concurrency_target") != 100 or phase_map.get("P4", {}).get("concurrency_target") != 500:
        errors.append("WS-B sustained/burst targets must remain 100/500")
    if phase_map.get("P1", {}).get("repeats") != 5 or phase_map.get("P7", {}).get("repeats") != 5:
        errors.append("WS-B cold/warm repeats must remain five each")
    if any(x.get("duration_seconds") is not None for x in phases):
        errors.append("WS-B phase durations must remain explicitly open")
    if workload.get("compatibility", {}).get("revision_007") != "FROZEN_UNCHANGED":
        errors.append("WS-B must preserve Revision-007 freeze")
    if workload.get("authorization_boundary", {}).get("campaign_start") is not False:
        errors.append("WS-B must not authorize campaign start")

    if errors:
        print("\n".join(f"FAIL: {e}" for e in errors))
        return 1
    print("PASS: fixture metadata, sample referential integrity, Q01-Q18 catalogue and ACL matrix structure")
    print("LIMITATION: no candidate receipts supplied; engine-backed parity is NOT EVALUABLE")
    return 0


if __name__ == "__main__":
    sys.exit(validate())
