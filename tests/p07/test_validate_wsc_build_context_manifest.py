import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "p07"))
from validate_wsc_build_context_manifest import (
    EXTERNAL_INPUTS,
    FRONTEND,
    FRONTEND_DIGEST,
    INPUTS,
    REPOSITORY,
    REPOSITORY_URL,
    SECRET_INPUTS,
    SCHEMA_URI,
    validate_schema_instance,
    validate_semantics,
)

SCHEMA = json.loads((ROOT / "schemas/p07-wsc-build-context-manifest.schema.json").read_text())


def valid_manifest():
    entries = [
        {
            "path": path,
            "size_bytes": 123,
            "sha256": f"{index + 1:064x}",
            "git_blob_sha": f"{index + 1:040x}",
        }
        for index, path in enumerate(sorted(INPUTS))
    ]
    by_path = {entry["path"]: entry for entry in entries}
    return {
        "schema_version": "1.0.0",
        "repository": {"full_name": REPOSITORY, "url": REPOSITORY_URL},
        "source": {"commit": "a" * 40, "clean_tree": True},
        "target": {"platform": "linux/arm64/v8", "architecture": "arm64"},
        "base_image": {
            "reference": "docker.io/library/python:3.13.18-slim-trixie",
            "index_digest": "sha256:608ead88b4be5e5f73e861b3fc7cc07076c9565a907051140a252e4d7be36534",
            "child_digest": "sha256:fef1bf0551bb3484ded65b80d46c43ac63aad610c92c162baccf0350554ece72",
        },
        "recipe": {
            "dockerfile": "Dockerfile",
            "dockerfile_sha256": by_path["Dockerfile"]["sha256"],
            "frontend_reference": FRONTEND,
            "frontend_digest": FRONTEND_DIGEST,
            "ignore_file": "Dockerfile.dockerignore",
            "ignore_file_sha256": by_path["Dockerfile.dockerignore"]["sha256"],
        },
        "inputs": entries,
        "external_inputs": copy.deepcopy(EXTERNAL_INPUTS),
        "secret_inputs": copy.deepcopy(SECRET_INPUTS),
        "context_policy": {
            "allow_list_only": True,
            "contains_secret_bytes": False,
            "paths_sorted": True,
        },
        "producer": {
            "generator": "scripts/p07/generate_wsc_build_context_manifest.py",
            "generator_sha256": "b" * 64,
            "schema_version": "1.0.0",
        },
    }


class ManifestValidationTests(unittest.TestCase):
    def assert_rejected(self, document, pattern=None):
        with self.assertRaises(ValueError) as caught:
            validate_schema_instance(document, SCHEMA)
        if pattern:
            self.assertRegex(str(caught.exception), pattern)

    def test_complete_schema_and_semantics_pass(self):
        document = valid_manifest()
        validate_schema_instance(document, SCHEMA)
        validate_semantics(document, verify_working_tree=False)

    def test_missing_required_property_fails(self):
        document = valid_manifest()
        del document["producer"]
        self.assert_rejected(document, "missing required")

    def test_unknown_top_level_property_fails(self):
        document = valid_manifest()
        document["unreviewed"] = True
        self.assert_rejected(document, "additional properties")

    def test_malformed_digest_fails_schema(self):
        document = valid_manifest()
        document["inputs"][0]["sha256"] = "not-a-digest"
        self.assert_rejected(document, "pattern")

    def test_manifest_input_allowlist_mismatch_fails(self):
        document = valid_manifest()
        document["inputs"].pop()
        with self.assertRaisesRegex(ValueError, "exact sorted"):
            validate_semantics(document)

    def test_unsorted_input_paths_fail(self):
        document = valid_manifest()
        document["inputs"].reverse()
        with self.assertRaisesRegex(ValueError, "exact sorted"):
            validate_semantics(document)

    def test_duplicate_input_path_fails(self):
        document = valid_manifest()
        document["inputs"][1]["path"] = document["inputs"][0]["path"]
        with self.assertRaisesRegex(ValueError, "exact sorted"):
            validate_semantics(document)

    def test_recipe_hash_must_bind_to_input_hash(self):
        document = valid_manifest()
        document["recipe"]["dockerfile_sha256"] = "c" * 64
        with self.assertRaisesRegex(ValueError, "does not bind"):
            validate_semantics(document)

    def test_external_artifact_pin_must_match(self):
        document = valid_manifest()
        document["external_inputs"][0]["sha256"] = "c" * 64
        with self.assertRaisesRegex(ValueError, "external input"):
            validate_semantics(document)

    def test_secret_identity_must_match(self):
        document = valid_manifest()
        document["secret_inputs"][0]["primary_fingerprint"] = "0" * 40
        with self.assertRaisesRegex(ValueError, "secret IDs"):
            validate_semantics(document)

    def test_platform_architecture_must_be_consistent(self):
        document = valid_manifest()
        document["target"]["architecture"] = "amd64"
        with self.assertRaisesRegex(ValueError, "target platform"):
            validate_semantics(document)

    def test_schema_unknown_keyword_fails_closed(self):
        schema = copy.deepcopy(SCHEMA)
        schema["unevaluatedProperties"] = False
        with self.assertRaisesRegex(ValueError, "unsupported schema keywords"):
            validate_schema_instance(valid_manifest(), schema)

    def test_boolean_is_not_accepted_as_integer(self):
        document = valid_manifest()
        document["inputs"][0]["size_bytes"] = True
        self.assert_rejected(document, "expected integer")


if __name__ == "__main__":
    unittest.main()
