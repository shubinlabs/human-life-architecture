#!/usr/bin/env python3
"""Deterministically regenerate/check the P-07 RT-02 package manifest.

Uses only the Python standard library. No network, APT, package download,
installation, container, or image operations are performed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "docs/data-model/p07-workstreams/evidence/WS_C_RT02_BASE_AWARE_LIBPQ5_APT_SIMULATION_V1.json"
OUTPUT = ROOT / "docs/data-model/p07-workstreams/evidence/P07_RT02_BASE_AWARE_PACKAGE_MANIFEST_V1.json"
CHECKSUM = OUTPUT.with_suffix(OUTPUT.suffix + ".sha256")
EXPECTED_SOURCE_SHA256 = "6eb8be254dd72b1125a80be41769684054f3a5e1dc79323cccac70bc36320132"
EXPECTED_PACKAGES = 10
EXPECTED_TOTAL_BYTES = 1_070_980
EXPECTED_TARGET = ("arm64", "libpq5", "17.12-0+deb13u1")
PACKAGE_FIELDS = ("package", "architecture", "version", "filename", "size_bytes", "sha256", "depends", "pre_depends")


def fail(message: str) -> None:
    raise SystemExit(f"ERROR: {message}")


def build_manifest() -> bytes:
    raw = SOURCE.read_bytes()
    source_hash = hashlib.sha256(raw).hexdigest()
    if source_hash != EXPECTED_SOURCE_SHA256:
        fail(f"RT-02 source SHA-256 mismatch: {source_hash}")
    evidence = json.loads(raw)
    if evidence.get("schema_version") != "1.0.0":
        fail("unexpected RT-02 schema_version")
    target = evidence.get("target", {})
    if (target.get("architecture"), target.get("package"), target.get("version")) != EXPECTED_TARGET:
        fail("RT-02 target does not match the ratified libpq5 target")
    if evidence.get("package_count") != EXPECTED_PACKAGES or len(evidence.get("packages", [])) != EXPECTED_PACKAGES:
        fail("RT-02 package count mismatch")
    resolver = evidence.get("resolver", {})
    if resolver.get("architecture") != "arm64":
        fail("RT-02 resolver architecture is not arm64")
    snapshot = evidence.get("snapshot", {})
    selected = snapshot.get("selected_snapshot", {})
    if selected.get("snapshot_timestamp") != "20261219T084158Z":
        fail("RT-02 snapshot timestamp mismatch")
    if evidence.get("packages_installed") is not False or evidence.get("binary_payloads_downloaded") is not False:
        fail("RT-02 must remain metadata-only with no package installation/download")
    if evidence.get("containers_or_images_created") is not False:
        fail("RT-02 must not claim container/image creation")
    packages = []
    seen = set()
    for item in sorted(evidence["packages"], key=lambda p: p["package"]):
        if any(field not in item for field in PACKAGE_FIELDS):
            fail(f"incomplete package record: {item.get('package', '<unknown>')}")
        if item["architecture"] != "arm64":
            fail(f"non-ARM64 package in delta: {item['package']}")
        if item["package"] in seen:
            fail(f"duplicate package: {item['package']}")
        seen.add(item["package"])
        if len(item["sha256"]) != 64 or any(c not in "0123456789abcdef" for c in item["sha256"]):
            fail(f"invalid package SHA-256: {item['package']}")
        packages.append({field: item[field] for field in PACKAGE_FIELDS})
    total = sum(p["size_bytes"] for p in packages)
    if total != EXPECTED_TOTAL_BYTES or evidence.get("total_package_archive_bytes") != EXPECTED_TOTAL_BYTES:
        fail(f"archive byte total mismatch: {total}")
    manifest = {
        "manifest_type": "p07.rt02.base_aware_package_delta",
        "packages": packages,
        "resolution": {
            "dependency_scope": "Depends and Pre-Depends only",
            "method": "apt-get -s --no-install-recommends",
            "not_upgraded": 0,
            "package_count": EXPECTED_PACKAGES,
            "removals": 0,
            "recommends": "excluded",
            "total_package_archive_bytes": EXPECTED_TOTAL_BYTES,
            "upgrades": 0,
        },
        "schema_version": "1.0.0",
        "snapshot": {
            "component": "main",
            "suites": ["trixie", "trixie-security"],
            "timestamp": "20261219T084158Z",
        },
        "source_evidence": {"path": SOURCE.relative_to(ROOT).as_posix(), "sha256": source_hash},
        "target": {"architecture": "arm64", "package": "libpq5", "version": "17.12-0+deb13u1"},
    }
    return (json.dumps(manifest, sort_keys=True, separators=(",", ":"), ensure_ascii=True)).encode("ascii")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="verify committed manifest and checksum without writing")
    args = parser.parse_args()
    payload = build_manifest()
    digest = hashlib.sha256(payload).hexdigest()
    checksum = f"{digest}  {OUTPUT.name}\n".encode("ascii")
    if args.check:
        if not OUTPUT.exists() or OUTPUT.read_bytes() != payload:
            fail("committed package manifest differs from deterministic RT-02 derivation")
        if not CHECKSUM.exists() or CHECKSUM.read_bytes() != checksum:
            fail("committed package manifest checksum sidecar mismatch")
        print(f"PASS manifest_sha256={digest} packages={EXPECTED_PACKAGES} bytes={EXPECTED_TOTAL_BYTES}")
        return 0
    OUTPUT.write_bytes(payload)
    CHECKSUM.write_bytes(checksum)
    print(f"WROTE {OUTPUT.relative_to(ROOT)}")
    print(f"SHA256 {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
