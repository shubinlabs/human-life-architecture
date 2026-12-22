#!/usr/bin/env python3
"""Fail-closed, standard-library validation for the P-07 B-05 context manifest.

This validates every keyword used by the committed manifest schema and the
project-specific cross-field bindings. It performs no network access,
downloads, package installation, image parsing, or builds.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_URI = "https://json-schema.org/draft/2020-12/schema"
REPOSITORY = "shubinlabs/human-life-architecture"
REPOSITORY_URL = "https://github.com/shubinlabs/human-life-architecture"
BASE_REFERENCE = "docker.io/library/python:3.13.18-slim-trixie"
BASE_INDEX = "sha256:608ead88b4be5e5f73e861b3fc7cc07076c9565a907051140a252e4d7be36534"
BASE_CHILD = "sha256:fef1bf0551bb3484ded65b80d46c43ac63aad610c92c162baccf0350554ece72"
FRONTEND = "docker/dockerfile:1.7.1"
FRONTEND_DIGEST = "sha256:a57df69d0ea827fb7266491f2813635de6f17269be881f696fbfdf2d83dda33e"
GENERATOR = "scripts/p07/generate_wsc_build_context_manifest.py"
MANIFEST_SCHEMA = "schemas/p07-wsc-build-context-manifest.schema.json"
INPUTS = (
    "Dockerfile",
    "Dockerfile.dockerignore",
    "pyproject.toml",
    "uv.lock",
    "scripts/p07/assert_rt02_apt_plan.py",
    "docs/data-model/p07-workstreams/evidence/P07_RT02_BASE_AWARE_PACKAGE_MANIFEST_V1.json",
    "docs/data-model/p07-workstreams/evidence/P07_RT02_BASE_AWARE_PACKAGE_MANIFEST_V1.json.sha256",
    "docs/data-model/p07-workstreams/evidence/WS_C_RT02_BASE_AWARE_LIBPQ5_APT_SIMULATION_V1.json",
)
EXTERNAL_INPUTS = [
    {
        "name": "uv-aarch64-unknown-linux-gnu.tar.gz",
        "immutable_reference": "https://github.com/astral-sh/uv/releases/download/0.10.0/uv-aarch64-unknown-linux-gnu.tar.gz",
        "sha256": "c300afd5f2d31df039fe6a26a2d68a76b62832098c272a43e1e74ab9efd4fbd7",
    },
    {
        "name": "uv-aarch64-unknown-linux-gnu.tar.gz.sha256",
        "immutable_reference": "https://github.com/astral-sh/uv/releases/download/0.10.0/uv-aarch64-unknown-linux-gnu.tar.gz.sha256",
        "sha256": "e3aa959ca48bcc3da3ee44646f73dc10cb30558d266e55e302f88f742ac43072",
    },
]
SECRET_INPUTS = [
    {
        "id": "debian_archive_key",
        "mount_target": "/run/secrets/debian-archive.asc",
        "sha256": "6f1d277429dd7ffedcc6f8688a7ad9a458859b1139ffa026d1eeaadcbffb0da7",
        "primary_fingerprint": "04B54C3CDCA79751B16BC6B5225629DF75B188BD",
        "delivery": "ephemeral-read-only-build-secret",
    },
    {
        "id": "debian_security_key",
        "mount_target": "/run/secrets/debian-security.asc",
        "sha256": "844c07d242db37f283afab9d5531270a0550841e90f9f1a9c3bd599722b808b7",
        "primary_fingerprint": "5E04A1E3223A19A20706E20F9904613D4CCE68C6",
        "delivery": "ephemeral-read-only-build-secret",
    },
]
SCHEMA_KEYS = {
    "$schema", "title", "description", "type", "additionalProperties",
    "required", "properties", "items", "const", "format", "pattern",
    "enum", "minLength", "minimum",
}


def fail(message: str) -> None:
    raise ValueError(message)


def _type_matches(value, expected: str) -> bool:
    if expected == "object":
        return isinstance(value, dict)
    if expected == "array":
        return isinstance(value, list)
    if expected == "string":
        return isinstance(value, str)
    if expected == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if expected == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if expected == "boolean":
        return isinstance(value, bool)
    if expected == "null":
        return value is None
    fail(f"unsupported JSON Schema type: {expected}")


def validate_schema_instance(value, schema: dict, path: str = "$") -> None:
    """Apply all schema keywords used in this repository's B-05 manifest schema."""
    if not isinstance(schema, dict):
        fail(f"{path}: schema node must be an object")
    unknown = set(schema) - SCHEMA_KEYS
    if unknown:
        fail(f"{path}: unsupported schema keywords (fail closed): {sorted(unknown)}")

    expected_type = schema.get("type")
    if expected_type is not None and not _type_matches(value, expected_type):
        fail(f"{path}: expected {expected_type}")

    if "const" in schema and value != schema["const"]:
        fail(f"{path}: value differs from required const")
    if "enum" in schema and value not in schema["enum"]:
        fail(f"{path}: value is not in the allowed enum")

    if isinstance(value, dict):
        required = schema.get("required", [])
        if not isinstance(required, list) or any(not isinstance(k, str) for k in required):
            fail(f"{path}: invalid schema required declaration")
        missing = sorted(set(required) - set(value))
        if missing:
            fail(f"{path}: missing required properties: {missing}")
        properties = schema.get("properties", {})
        if not isinstance(properties, dict):
            fail(f"{path}: schema properties must be an object")
        if schema.get("additionalProperties") is False:
            extras = sorted(set(value) - set(properties))
            if extras:
                fail(f"{path}: additional properties are forbidden: {extras}")
        for key, child_schema in properties.items():
            if key in value:
                validate_schema_instance(value[key], child_schema, f"{path}.{key}")

    if isinstance(value, list) and "items" in schema:
        for index, item in enumerate(value):
            validate_schema_instance(item, schema["items"], f"{path}[{index}]")

    if isinstance(value, str):
        if "minLength" in schema and len(value) < schema["minLength"]:
            fail(f"{path}: string shorter than minLength")
        if "pattern" in schema and re.search(schema["pattern"], value) is None:
            fail(f"{path}: string does not match required pattern")
        if schema.get("format") == "uri":
            parsed = urlsplit(value)
            if not parsed.scheme or not parsed.netloc:
                fail(f"{path}: expected an absolute URI")
        elif "format" in schema:
            fail(f"{path}: unsupported string format (fail closed): {schema['format']}")

    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            fail(f"{path}: number is below minimum")


def _git(root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *args], cwd=root, check=True, text=True,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    return result.stdout.strip()


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def validate_semantics(document: dict, root: Path = ROOT, verify_working_tree: bool = False) -> None:
    """Enforce B-05 cross-field bindings not expressible by the JSON Schema."""
    if document["repository"] != {"full_name": REPOSITORY, "url": REPOSITORY_URL}:
        fail("repository identity does not match the canonical HLA repository")
    if document["target"] != {"platform": "linux/arm64/v8", "architecture": "arm64"}:
        fail("target platform and architecture are inconsistent")
    if document["base_image"] != {
        "reference": BASE_REFERENCE,
        "index_digest": BASE_INDEX,
        "child_digest": BASE_CHILD,
    }:
        fail("base-image reference/digests differ from approved B-01 pins")
    recipe = document["recipe"]
    if recipe["dockerfile"] != "Dockerfile" or recipe["ignore_file"] != "Dockerfile.dockerignore":
        fail("recipe paths do not match the approved Dockerfile/context policy")
    if recipe["frontend_reference"] != FRONTEND or recipe["frontend_digest"] != FRONTEND_DIGEST:
        fail("Dockerfile frontend pin differs from the approved B-04 digest")

    entries = document["inputs"]
    paths = [entry["path"] for entry in entries]
    if paths != sorted(INPUTS):
        fail("manifest inputs must be the exact sorted B-04 allow-list")
    if len(paths) != len(set(paths)):
        fail("manifest input paths contain duplicates")
    for entry in entries:
        path = PurePosixPath(entry["path"])
        if path.is_absolute() or "\\" in entry["path"] or ".." in path.parts or "." in path.parts:
            fail(f"input path is not canonical and repository-relative: {entry['path']}")

    by_path = {entry["path"]: entry for entry in entries}
    if recipe["dockerfile_sha256"] != by_path["Dockerfile"]["sha256"]:
        fail("recipe Dockerfile SHA-256 does not bind to the Dockerfile input entry")
    if recipe["ignore_file_sha256"] != by_path["Dockerfile.dockerignore"]["sha256"]:
        fail("recipe ignore-file SHA-256 does not bind to the ignore-file input entry")

    if document["external_inputs"] != EXTERNAL_INPUTS:
        fail("external input names, immutable references or hashes differ from approved pins")
    if document["secret_inputs"] != SECRET_INPUTS:
        fail("secret IDs, mount targets, hashes, fingerprints or delivery policy differ from verified pins")
    policy = document["context_policy"]
    if policy != {"allow_list_only": True, "contains_secret_bytes": False, "paths_sorted": True}:
        fail("context policy must be allow-list-only, secret-free and sorted")

    producer = document["producer"]
    if producer["generator"] != GENERATOR or producer["schema_version"] != "1.0.0":
        fail("manifest producer identity/schema version is not the approved generator")
    if verify_working_tree:
        if _git(root, "rev-parse", "HEAD") != document["source"]["commit"]:
            fail("manifest source commit does not equal the checked-out HEAD")
        if _git(root, "status", "--porcelain", "--untracked-files=all"):
            fail("working tree is not clean")
        generator_path = root / GENERATOR
        if not generator_path.is_file() or generator_path.is_symlink():
            fail("manifest generator is missing or is a symlink")
        if _sha256(generator_path.read_bytes()) != producer["generator_sha256"]:
            fail("producer generator SHA-256 does not match the checked-out generator")
        schema_path = root / MANIFEST_SCHEMA
        if not schema_path.is_file() or schema_path.is_symlink():
            fail("manifest schema is missing or is a symlink")
        for entry in entries:
            file_path = root / entry["path"]
            if not file_path.is_file() or file_path.is_symlink():
                fail(f"manifest input is missing, non-file or symlink: {entry['path']}")
            raw = file_path.read_bytes()
            if len(raw) != entry["size_bytes"] or _sha256(raw) != entry["sha256"]:
                fail(f"manifest size/SHA-256 does not match working-tree bytes: {entry['path']}")
            if _git(root, "hash-object", entry["path"]) != entry["git_blob_sha"]:
                fail(f"manifest Git blob SHA does not match the input: {entry['path']}")


def validate_manifest(manifest_path: Path, schema_path: Path, root: Path = ROOT,
                      verify_working_tree: bool = False) -> str:
    try:
        document = json.loads(manifest_path.read_text(encoding="utf-8"))
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        fail(f"cannot read/parse manifest or schema: {error}")
    if schema.get("$schema") != SCHEMA_URI:
        fail("manifest schema must declare JSON Schema draft 2020-12")
    validate_schema_instance(document, schema)
    validate_semantics(document, root=root, verify_working_tree=verify_working_tree)
    return _sha256(manifest_path.read_bytes())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--schema", type=Path, default=ROOT / MANIFEST_SCHEMA)
    parser.add_argument("--verify-working-tree", action="store_true",
                        help="bind commit, generator, input bytes and Git blob IDs to this clean checkout")
    args = parser.parse_args()
    try:
        digest = validate_manifest(args.manifest, args.schema, verify_working_tree=args.verify_working_tree)
        print(f"B05_CONTEXT_MANIFEST_SCHEMA=PASS")
        print("B05_CONTEXT_MANIFEST_SEMANTICS=PASS")
        print(f"B05_CONTEXT_MANIFEST_SHA256={digest}")
        return 0
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
