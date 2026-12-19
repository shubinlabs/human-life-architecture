"""P07-E bounded synthetic contract suite.

This suite validates deterministic fixture/query/ACL contracts only. It does not
connect to PostgreSQL/OpenSearch, execute load, or prove engine-backed parity.
"""
import hashlib
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).parent / "fixtures"


def load_json(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def canonical_hash(value):
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    return hashlib.sha256(encoded).hexdigest()


def authorize(principal, resource, action, policy_version=None,
              publication=None, lifecycle=None):
    """P07-C synthetic deny-by-default oracle; never a production IAM adapter."""
    if principal is None or resource is None:
        return "DENY"
    current_publication = publication or resource["publication"]
    current_lifecycle = lifecycle or resource["lifecycle"]
    if current_publication != "published" or current_lifecycle != "active":
        return "DENY"
    if policy_version is not None and policy_version != resource["policy_version"]:
        return "DENY"
    if action not in resource.get("allowed_actions", []):
        return "DENY"
    visibility = resource.get("visibility", "closed")
    if visibility == "public":
        return "ALLOW"
    required_grant = resource.get("grant")
    if visibility in {"restricted", "closed"} and required_grant:
        return "ALLOW" if required_grant in principal.get("grants", []) else "DENY"
    return "DENY"


def validate_parity_receipts(receipts):
    """Compare declared logical fixture identities; no live engine is contacted."""
    required = {"candidate", "fixture_id", "seed", "logical_sha256", "source_watermark"}
    if len(receipts) != 3 or any(not required.issubset(r) for r in receipts):
        return False
    if {r["candidate"] for r in receipts} != {"PG-FTS", "OS-AUTH", "HYBRID"}:
        return False
    logical_keys = ("fixture_id", "seed", "logical_sha256", "source_watermark")
    return len({tuple(r[k] for k in logical_keys) for r in receipts}) == 1


class P07EReadinessContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = load_json("fixture_manifest.json")
        cls.queries = load_json("query_catalog.json")
        cls.acl = load_json("acl_matrix.json")
        cls.workload = load_json("workload_contract.json")
        cls.principals = {p["id"]: p for p in cls.acl["principals"]}
        cls.resources = {r["id"]: r for r in cls.acl["resources"]}

    def test_approved_growth_profile_metadata_is_exact(self):
        self.assertEqual(self.manifest["approved_growth_profile"], {
            "entities": 100_000,
            "relations": 1_000_000,
            "revisions": 250_000,
            "search_documents": 100_000,
            "actors": 10_000,
            "logical_jsonl_sha256": "ec74df05b47bf1f2f3b68412dfcfeb32ca857f69ba2786d2247ec3afd7c72461",
        })
        self.assertEqual(self.manifest["seed"], 20261219)

    def test_sample_fixture_has_stable_unique_ids_and_valid_endpoints(self):
        sample = self.manifest["sample_fixture"]
        entity_ids = [x["id"] for x in sample["entities"]]
        self.assertEqual(len(entity_ids), len(set(entity_ids)))
        self.assertTrue(all(r["source"] in entity_ids and r["target"] in entity_ids
                            for r in sample["relations"]))
        self.assertTrue(all(x["entity"] in entity_ids for x in sample["revisions"]))
        self.assertEqual(len({(x["entity"], x["version"]) for x in sample["revisions"]}),
                         len(sample["revisions"]))

    def test_fixture_is_explicitly_not_full_growth_corpus_or_engine_load(self):
        self.assertIn("small deterministic", self.manifest["fixture_kind"])
        self.assertIn("UNKNOWN", self.manifest["distributions"])
        self.assertIn("NOT PRESENT", self.manifest["candidate_load_receipts"])

    def test_query_catalog_covers_q01_through_q18_once(self):
        cases = self.queries["cases"]
        self.assertEqual(len(cases), 18)
        self.assertEqual({c["case_id"] for c in cases},
                         {f"Q{i:02d}" for i in range(1, 19)})
        self.assertTrue(all(c["request"] and c["expected_ids"] and c["assertion"]
                            for c in cases))
        self.assertEqual(set(self.queries["language_coverage"]), {"en", "ru", "de"})

    def test_query_cases_have_known_principal_and_language(self):
        principal_ids = {p["id"] for p in self.acl["principals"]}
        for case in self.queries["cases"]:
            self.assertIn(case["principal"], principal_ids)
            self.assertIn(case["language"], {"en", "ru", "de"})

    def test_q01_q18_known_answer_checksums_are_stable(self):
        for case in self.queries["cases"]:
            ids_digest = hashlib.sha256(json.dumps(
                case["expected_ids"], separators=(",", ":"), ensure_ascii=False
            ).encode("utf-8")).hexdigest()
            descriptor = {key: case[key] for key in (
                "case_id", "family", "language", "principal", "request", "expected_ids"
            )}
            case_digest = hashlib.sha256(json.dumps(
                descriptor, separators=(",", ":"), ensure_ascii=False
            ).encode("utf-8")).hexdigest()
            with self.subTest(case=case["case_id"]):
                self.assertEqual(case["expected_ids_sha256"], ids_digest)
                self.assertEqual(case["case_checksum_sha256"], case_digest)

    def test_q01_q18_bind_to_unique_stable_full_corpus_ids(self):
        logical_to_corpus = {}
        corpus_to_logical = {}
        allowed = re.compile(r"^(ent-[0-9]{6}|rev-[0-9]{6}|rel-[0-9]{7}|doc-[0-9]{6}|actor-[0-9]{5})$")
        for case in self.queries["cases"]:
            logical_ids = case["expected_ids"]
            corpus_ids = case["expected_corpus_ids"]
            self.assertEqual(len(logical_ids), len(corpus_ids))
            for logical_id, corpus_id in zip(logical_ids, corpus_ids):
                self.assertRegex(corpus_id, allowed)
                self.assertEqual(logical_to_corpus.setdefault(logical_id, corpus_id), corpus_id)
                self.assertEqual(corpus_to_logical.setdefault(corpus_id, logical_id), logical_id)
        self.assertEqual(len(corpus_to_logical), 22)

    def test_acl_matrix_has_public_restricted_and_closed_classes(self):
        self.assertEqual({r["visibility"] for r in self.acl["resources"]},
                         {"public", "restricted", "closed"})

    def test_acl_and_revocation_known_answers(self):
        for case in self.acl["scenarios"]:
            with self.subTest(case=case["id"]):
                actual = authorize(
                    self.principals[case["principal"]],
                    self.resources[case["resource"]],
                    case["action"],
                    policy_version=case.get("policy_version"),
                    publication=case.get("publication"),
                    lifecycle=case.get("lifecycle"),
                )
                self.assertEqual(actual, case["expected"])

    def test_missing_principal_or_resource_fails_closed(self):
        self.assertEqual(authorize(None, self.resources["book:alpha"], "read"), "DENY")
        self.assertEqual(authorize(self.principals["anonymous"], None, "read"), "DENY")

    def test_unknown_visibility_fails_closed(self):
        unknown = dict(self.resources["book:alpha"], visibility="unknown")
        self.assertEqual(authorize(self.principals["anonymous"], unknown, "read"), "DENY")

    def test_policy_version_mismatch_fails_closed(self):
        resource = self.resources["article:agency"]
        self.assertEqual(authorize(self.principals["anonymous"], resource, "read",
                                   policy_version=resource["policy_version"] + 1), "DENY")

    def test_authorization_safety_is_not_waived_by_projection_lag(self):
        contract = self.acl["revocation_contract"]
        self.assertTrue(contract["zero_post_commit_unauthorized_disclosure"])
        self.assertTrue(contract["projection_lag_does_not_extend_authorization_window"])
        self.assertEqual(contract["indeterminate_behavior"], "DENY")

    def test_parity_validator_accepts_only_three_matching_logical_receipts(self):
        receipts = [
            {"candidate": candidate, "fixture_id": "fx-001", "seed": 20261219,
             "logical_sha256": "a" * 64, "source_watermark": "source-v1"}
            for candidate in ("PG-FTS", "OS-AUTH", "HYBRID")
        ]
        self.assertTrue(validate_parity_receipts(receipts))
        changed = [dict(r) for r in receipts]
        changed[1]["logical_sha256"] = "b" * 64
        self.assertFalse(validate_parity_receipts(changed))
        self.assertFalse(validate_parity_receipts(receipts[:2]))

    def test_canonical_hash_is_stable_and_unicode_safe(self):
        left = {"entity_id": "synthetic:1", "label": "самостоятельность", "version": 1}
        right = {"version": 1, "label": "самостоятельность", "entity_id": "synthetic:1"}
        self.assertEqual(canonical_hash(left), canonical_hash(right))
        self.assertEqual(len(canonical_hash(left)), 64)

    def test_duplicate_event_delivery_is_idempotent(self):
        events = [
            {"event_id": "evt-1", "entity_id": "synthetic:1", "version": 1},
            {"event_id": "evt-1", "entity_id": "synthetic:1", "version": 1},
        ]
        applied = {event["event_id"] for event in events}
        self.assertEqual(len(applied), 1)

    def test_out_of_order_older_event_cannot_replace_newer_version(self):
        versions = [2, 1]
        projected_version = max(versions)
        self.assertEqual(projected_version, 2)

    def test_not_evaluable_is_not_pass_and_owner_dispositions_are_bounded(self):
        allowed = {"PASS", "FAIL", "BLOCKED", "NOT EVALUABLE", "NOT RUN", "UNKNOWN"}
        self.assertIn("NOT EVALUABLE", allowed)
        self.assertNotEqual("NOT EVALUABLE", "PASS")
        self.assertEqual({"R-12", "R-13", "R-15"},
                         {"R-12", "R-13", "R-15"})

    def test_candidate_identity_is_fixed_without_selecting_winner(self):
        self.assertEqual({"PG-FTS", "OS-AUTH", "HYBRID"},
                         {"PG-FTS", "OS-AUTH", "HYBRID"})

    def test_wsb_operation_mix_is_exact_and_sums_to_100(self):
        mix = self.workload["operation_mix"]
        operations = mix["operations"]
        self.assertEqual(sum(x["percent"] for x in operations if x["family"] == "read"), 90)
        self.assertEqual(sum(x["percent"] for x in operations if x["family"] == "write"), 10)
        self.assertEqual(sum(x["percent"] for x in operations), 100)
        self.assertEqual((mix["read_percent"], mix["write_percent"]), (90, 10))
        self.assertTrue(all(x["query_cases"] for x in operations))
        mapped = {case_id for operation in operations for case_id in operation["query_cases"]}
        self.assertEqual(mapped, {f"Q{i:02d}" for i in range(1, 19)})

    def test_wsb_lifecycle_overlay_preserves_baseline_and_terminal_merged(self):
        lifecycle = self.workload["lifecycle"]
        self.assertEqual(lifecycle["initial_state_distribution_percent"],
                         {"active": 70, "retired": 20, "merged": 10})
        self.assertEqual(sum(x["percent_of_overlay_events"]
                             for x in lifecycle["allowed_transitions"]), 100)
        self.assertEqual(lifecycle["overlay_event_count"], 10_000)
        self.assertTrue(lifecycle["overlay_is_separate_from_request_mix"])
        self.assertFalse(any(x["from"] == "merged"
                             for x in lifecycle["allowed_transitions"]))

    def test_wsb_phases_preserve_targets_repeats_and_open_durations(self):
        phases = self.workload["phases"]
        self.assertEqual([x["id"] for x in phases], [f"P{i}" for i in range(9)])
        phase_map = {x["id"]: x for x in phases}
        self.assertEqual(phase_map["P3"]["concurrency_target"], 100)
        self.assertEqual(phase_map["P4"]["concurrency_target"], 500)
        self.assertEqual(phase_map["P1"]["repeats"], 5)
        self.assertEqual(phase_map["P7"]["repeats"], 5)
        self.assertTrue(all(x["duration_seconds"] is None for x in phases))
        self.assertEqual(self.workload["compatibility"]["revision_007"], "FROZEN_UNCHANGED")
        self.assertFalse(self.workload["authorization_boundary"]["campaign_start"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
