#!/usr/bin/env python3
"""Generate the exact B-05 context manifest without building or downloading anything."""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INPUTS = [
    "Dockerfile",
    "Dockerfile.dockerignore",
    "pyproject.toml",
    "uv.lock",
    "scripts/p07/assert_rt02_apt_plan.py",
    "docs/data-model/p07-workstreams/evidence/P07_RT02_BASE_AWARE_PACKAGE_MANIFEST_V1.json",
    "docs/data-model/p07-workstreams/evidence/P07_RT02_BASE_AWARE_PACKAGE_MANIFEST_V1.json.sha256",
    "docs/data-model/p07-workstreams/evidence/WS_C_RT02_BASE_AWARE_LIBPQ5_APT_SIMULATION_V1.json",
]
BASE_INDEX = "sha256:608ead88b4be5e5f73e861b3fc7cc07076c9565a907051140a252e4d7be36534"
BASE_CHILD = "sha256:fef1bf0551bb3484ded65b80d46c43ac63aad610c92c162baccf0350554ece72"
FRONTEND = "docker/dockerfile:1.7.1"
FRONTEND_DIGEST = "sha256:a57df69d0ea827fb7266491f2813635de6f17269be881f696fbfdf2d83dda33e"


def git(*args: str) -> str:
    result = subprocess.run(
        ["git", *args], cwd=ROOT, check=True, text=True,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    return result.stdout.strip()


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    tracked_inputs = [*INPUTS, "scripts/p07/generate_wsc_build_context_manifest.py"]
    dirty_context = git("status", "--porcelain", "--untracked-files=all", "--", *tracked_inputs)
    if dirty_context:
        raise SystemExit(f"FAIL: an allow-listed input or manifest producer is modified/untracked: {dirty_context}")
    for relative in tracked_inputs:
        git("ls-files", "--error-unmatch", relative)
    commit = git("rev-parse", "HEAD")
    inputs = []
    for relative in sorted(INPUTS):
        path = ROOT / relative
        if not path.is_file() or path.is_symlink():
            raise SystemExit(f"FAIL: missing, non-file or symlink context input: {relative}")
        raw = path.read_bytes()
        blob = git("hash-object", relative)
        inputs.append({
            "path": relative,
            "size_bytes": len(raw),
            "sha256": sha256(raw),
            "git_blob_sha": blob,
        })

    generator_path = Path(__file__).resolve()
    document = {
        "schema_version": "1.0.0",
        "repository": {
            "full_name": "shubinlabs/human-life-architecture",
            "url": "https://github.com/shubinlabs/human-life-architecture",
        },
        "source": {"commit": commit, "clean_tree": True},
        "target": {"platform": "linux/arm64/v8", "architecture": "arm64"},
        "base_image": {
            "reference": "docker.io/library/python:3.13.18-slim-trixie",
            "index_digest": BASE_INDEX,
            "child_digest": BASE_CHILD,
        },
        "recipe": {
            "dockerfile": "Dockerfile",
            "dockerfile_sha256": next(x["sha256"] for x in inputs if x["path"] == "Dockerfile"),
            "frontend_reference": FRONTEND,
            "frontend_digest": FRONTEND_DIGEST,
            "ignore_file": "Dockerfile.dockerignore",
            "ignore_file_sha256": next(x["sha256"] for x in inputs if x["path"] == "Dockerfile.dockerignore"),
        },
        "inputs": inputs,
        "external_inputs": [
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
        ],
        "secret_inputs": [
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
        ],
        "context_policy": {
            "allow_list_only": True,
            "contains_secret_bytes": False,
            "paths_sorted": True,
        },
        "producer": {
            "generator": "scripts/p07/generate_wsc_build_context_manifest.py",
            "generator_sha256": sha256(generator_path.read_bytes()),
            "schema_version": "1.0.0",
        },
    }
    payload = json.dumps(document, sort_keys=True, separators=(",", ":")) + "\n"
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(payload, encoding="utf-8", newline="\n")
    print(f"BUILD_CONTEXT_MANIFEST=PASS commit={commit} files={len(inputs)}")
    print(f"MANIFEST_SHA256={sha256(payload.encode('utf-8'))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
