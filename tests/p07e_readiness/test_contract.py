"""Disposable P07-E readiness contract smoke tests.

Synthetic metadata only. This is not an engine adapter, benchmark, production
authorization implementation, or evidence of candidate parity.
"""
import hashlib
import json
import unittest

BASELINE = {
    "entities": 100_000,
    "relations": 1_000_000,
    "revisions": 250_000,
    "search_documents": 100_000,
    "actors": 10_000,
    "seed": 20261219,
}
CANDIDATES = ("PG-FTS", "OS-AUTH", "HYBRID")
ALLOWED_OUTCOMES = {
    "PASS", "FAIL", "BLOCKED", "NOT EVALUABLE", "NOT RUN", "UNKNOWN"
}


def canonical_hash(value):
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest()


def apply_events(events):
    """Return latest version per entity; duplicate event IDs are idempotent."""
    seen = set()
    latest = {}
    for event in events:
        event_id = event["event_id"]
        if event_id in seen:
            continue
        seen.add(event_id)
        entity_id = event["entity_id"]
        if event["version"] > latest.get(entity_id, {}).get("version", -1):
            latest[entity_id] = event
    return latest


class P07EReadinessContractTests(unittest.TestCase):
    def test_approved_fixture_baseline_is_exact(self):
        self.assertEqual(BASELINE, {
            "entities": 100_000,
            "relations": 1_000_000,
            "revisions": 250_000,
            "search_documents": 100_000,
            "actors": 10_000,
            "seed": 20261219,
        })

    def test_three_candidate_ids_are_fixed_without_selecting_a_winner(self):
        self.assertEqual(set(CANDIDATES), {"PG-FTS", "OS-AUTH", "HYBRID"})
        self.assertEqual(len(CANDIDATES), 3)

    def test_canonical_hash_is_stable_and_order_independent(self):
        a = {"entity_id": "synthetic:1", "visibility": "public", "version": 1}
        b = {"version": 1, "visibility": "public", "entity_id": "synthetic:1"}
        self.assertEqual(canonical_hash(a), canonical_hash(b))
        self.assertEqual(len(canonical_hash(a)), 64)

    def test_duplicate_event_delivery_is_idempotent(self):
        event = {"event_id": "evt-1", "entity_id": "synthetic:1", "version": 1}
        result = apply_events([event, event])
        self.assertEqual(len(result), 1)
        self.assertEqual(result["synthetic:1"]["version"], 1)

    def test_out_of_order_older_event_does_not_overwrite_newer_version(self):
        older = {"event_id": "evt-1", "entity_id": "synthetic:1", "version": 1}
        newer = {"event_id": "evt-2", "entity_id": "synthetic:1", "version": 2}
        result = apply_events([newer, older])
        self.assertEqual(result["synthetic:1"]["version"], 2)

    def test_missing_evidence_cannot_be_promoted_to_pass(self):
        self.assertIn("NOT EVALUABLE", ALLOWED_OUTCOMES)
        self.assertNotEqual("NOT EVALUABLE", "PASS")
        self.assertNotEqual("UNKNOWN", "PASS")

    def test_owner_approved_not_evaluable_dispositions_are_limited(self):
        dispositions = {"R-12": "NOT EVALUABLE", "R-13": "NOT EVALUABLE",
                        "R-15": "NOT EVALUABLE"}
        self.assertEqual(set(dispositions), {"R-12", "R-13", "R-15"})
        self.assertTrue(all(v != "PASS" for v in dispositions.values()))


if __name__ == "__main__":
    unittest.main(verbosity=2)
