#!/usr/bin/env python3
"""Fail-closed validation of pinned RT-02 APT inputs and solver plan.

Standard-library-only. Never invokes APT, accesses the network, downloads,
installs packages, or changes the host package database.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

EXPECTED_SOURCE_SHA256 = "6eb8be254dd72b1125a80be41769684054f3a5e1dc79323cccac70bc36320132"
EXPECTED_MANIFEST_SHA256 = "968bd95d00cde88285f387574d24f83fddf6b9424413160397467e3ca74d1c09"
EXPECTED_KEY_SHA256 = {
    "archive": "6f1d277429dd7ffedcc6f8688a7ad9a458859b1139ffa026d1eeaadcbffb0da7",
    "security": "844c07d242db37f283afab9d5531270a0550841e90f9f1a9c3bd599722b808b7",
}
SUMMARY_RE = re.compile(
    r"(?m)^\s*(\d+) upgraded,\s*(\d+) newly installed,\s*"
    r"(\d+) to remove and\s*(\d+) not upgraded\.?\s*$"
)
INST_RE = re.compile(r"(?m)^Inst\s+(\S+?)(?:\s+\[[^\]]+\])?\s+\((\S+)")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_and_verify_inputs(manifest_path: Path, sidecar_path: Path, source_path: Path) -> dict:
    manifest_bytes = manifest_path.read_bytes()
    manifest_digest = hashlib.sha256(manifest_bytes).hexdigest()
    sidecar_fields = sidecar_path.read_text(encoding="ascii").split()
    if not sidecar_fields or sidecar_fields[0].lower() != EXPECTED_MANIFEST_SHA256:
        raise ValueError("manifest checksum sidecar does not contain the approved SHA-256")
    if manifest_digest != EXPECTED_MANIFEST_SHA256:
        raise ValueError("package manifest bytes differ from the approved SHA-256")

    manifest = json.loads(manifest_bytes)
    source_digest = sha256_file(source_path)
    if source_digest != EXPECTED_SOURCE_SHA256:
        raise ValueError("RT-02 source evidence differs from the approved SHA-256")
    if manifest.get("source_evidence", {}).get("sha256") != source_digest:
        raise ValueError("manifest source-evidence binding does not match source bytes")

    source = json.loads(source_path.read_text(encoding="utf-8"))
    if source.get("binary_payloads_downloaded") is not False:
        raise ValueError("RT-02 source evidence violates the no-payload-download boundary")
    if source.get("package_count") != 10 or len(source.get("packages", [])) != 10:
        raise ValueError("RT-02 source evidence package count is not exactly ten")
    expected_resolution = {
        "dependency_scope": "Depends and Pre-Depends only",
        "method": "apt-get -s --no-install-recommends",
        "not_upgraded": 0,
        "package_count": 10,
        "recommends": "excluded",
        "removals": 0,
        "total_package_archive_bytes": 1070980,
        "upgrades": 0,
    }
    if manifest.get("resolution") != expected_resolution:
        raise ValueError("package manifest resolver contract differs from approved RT-02 result")

    def projection(items):
        return sorted(
            (item["package"], item["version"], item["architecture"], item["size_bytes"], item["sha256"])
            for item in items
        )

    if projection(manifest.get("packages", [])) != projection(source["packages"]):
        raise ValueError("manifest package records differ from bound RT-02 source evidence")
    packages = manifest["packages"]
    if len(packages) != 10 or any(item.get("architecture") != "arm64" for item in packages):
        raise ValueError("package manifest must contain exactly ten ARM64 packages")
    return manifest


def expected_targets(manifest: dict) -> dict[str, str]:
    result = {}
    for item in manifest["packages"]:
        name = item["package"]
        if name in result:
            raise ValueError(f"duplicate package in manifest: {name}")
        if item["architecture"] != "arm64":
            raise ValueError(f"unexpected package architecture for {name}")
        result[name] = item["version"]
    return result


def validate_simulation(simulation: str, expected: dict[str, str]) -> None:
    summary = SUMMARY_RE.search(simulation)
    if not summary:
        raise ValueError("APT simulation summary is missing or unrecognized")
    counts = tuple(map(int, summary.groups()))
    if counts != (0, 10, 0, 0):
        raise ValueError("APT solver drift: expected 0 upgrades / 10 new / 0 removals / 0 not-upgraded")
    if re.search(r"(?m)^Remv\s+", simulation):
        raise ValueError("APT simulation contains a removal action")

    observed = {}
    for name, version in INST_RE.findall(simulation):
        normalized = name.removesuffix(":arm64")
        if normalized in observed:
            raise ValueError(f"duplicate APT install action: {normalized}")
        observed[normalized] = version
    if observed != expected:
        missing = sorted(set(expected) - set(observed))
        extra = sorted(set(observed) - set(expected))
        changed = sorted(
            (name, expected[name], observed[name])
            for name in set(expected) & set(observed)
            if expected[name] != observed[name]
        )
        raise ValueError(
            f"APT solver package delta mismatch; missing={missing}, extra={extra}, "
            f"version_mismatch={changed}"
        )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--manifest-sha256", type=Path)
    parser.add_argument("--source-evidence", type=Path)
    parser.add_argument("--print-targets", action="store_true")
    parser.add_argument("--simulation", type=Path)
    parser.add_argument("--check-secret", choices=sorted(EXPECTED_KEY_SHA256))
    parser.add_argument("--secret-path", type=Path)
    args = parser.parse_args()

    try:
        if args.check_secret:
            if not args.secret_path:
                raise ValueError("--secret-path is required with --check-secret")
            actual = sha256_file(args.secret_path)
            if actual != EXPECTED_KEY_SHA256[args.check_secret]:
                raise ValueError(f"{args.check_secret} Debian key SHA-256 mismatch")
            print(f"DEBIAN_{args.check_secret.upper()}_KEY_SHA256=PASS")
            return 0

        if not all((args.manifest, args.manifest_sha256, args.source_evidence)):
            raise ValueError("--manifest, --manifest-sha256 and --source-evidence are required")
        manifest = load_and_verify_inputs(args.manifest, args.manifest_sha256, args.source_evidence)
        targets = expected_targets(manifest)
        if args.print_targets:
            for name in sorted(targets):
                print(f"{name}:arm64={targets[name]}")
            return 0
        if args.simulation:
            validate_simulation(args.simulation.read_text(encoding="utf-8", errors="replace"), targets)
            print("RT02_APT_SOLVER_PLAN=PASS (exact ten-package ARM64 delta; zero upgrades/removals)")
            return 0
        raise ValueError("select --print-targets, --simulation or --check-secret")
    except (OSError, KeyError, ValueError, json.JSONDecodeError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
