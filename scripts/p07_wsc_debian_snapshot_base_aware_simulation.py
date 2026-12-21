#!/usr/bin/env python3
"""Base-aware metadata-only APT simulation for libpq5 on the pinned ARM64 base.

Uses the owner-approved read-only dpkg status and APT extended_states extracted
from the exact pinned child digest. Downloads signed repository indexes only.
APT simulation (-s) is used; no .deb payload is downloaded or installed.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path

PACKAGE = "libpq5"
VERSION = "17.12-0+deb13u1"
ARCH = "arm64"
PINNED_TIMESTAMP = "20261219T084158Z"
INSPECTION_ROOT = Path("p07-rt01-readonly-dpkg-inspection/package-db/var/lib")
EXPECTED_STATUS_SHA256 = "fe4cce1f787a07f532c4eec2f1d22af33d52b8ed54495e48beb3c1875c3eb870"
EXPECTED_EXTENDED_STATES_SHA256 = "0b4e49a4a831504a83c4fb788151a7dde6d98b472211c3504d6e24e0d0200146"
SUITE_MAIN = "trixie"
SUITE_SECURITY = "trixie-security"
API = "https://metasnap.debian.net/cgi-bin/api"
KEYS = {
    "archive-key-13.asc": (
        "https://ftp-master.debian.org/keys/archive-key-13.asc",
        "6f1d277429dd7ffedcc6f8688a7ad9a458859b1139ffa026d1eeaadcbffb0da7",
        "04B54C3CDCA79751B16BC6B5225629DF75B188BD",
    ),
    "archive-key-13-security.asc": (
        "https://ftp-master.debian.org/keys/archive-key-13-security.asc",
        "844c07d242db37f283afab9d5531270a0550841e90f9f1a9c3bd599722b808b7",
        "5E04A1E3223A19A20706E20F9904613D4CCE68C6",
    ),
}


def fetch(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "HLA-P07-WS-C-metadata-audit/1.0"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def run(command: list[str], *, env: dict[str, str] | None = None) -> str:
    print("+", " ".join(command), flush=True)
    result = subprocess.run(command, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)
    print(result.stdout, flush=True)
    if result.returncode:
        raise RuntimeError(f"Command failed ({result.returncode}): {' '.join(command)}")
    return result.stdout


def parse_control(text: str) -> dict[str, str]:
    fields: dict[str, str] = {}
    current = None
    for line in text.splitlines():
        if not line:
            continue
        if line[0].isspace() and current:
            fields[current] += "\n" + line[1:]
        elif ": " in line:
            current, value = line.split(": ", 1)
            fields[current] = value
    return fields


def snapshot_candidates() -> list[dict[str, str]]:
    candidates = []
    for archive in ("debian", "debian-security"):
        query = urllib.parse.urlencode({
            "archive": archive, "pkg": PACKAGE, "arch": ARCH, "ver": VERSION
        })
        url = f"{API}?{query}"
        try:
            body = fetch(url).decode("utf-8", "replace")
        except Exception as exc:
            print(f"metasnap query unavailable for {archive}: {exc}", flush=True)
            continue
        for line in body.splitlines():
            parts = line.split()
            # API 4.6: suite component first_seen last_seen
            if len(parts) != 4:
                continue
            suite, component, first_seen, last_seen = parts
            if component != "main" or suite not in (SUITE_MAIN, SUITE_SECURITY):
                continue
            candidates.append({
                "archive": archive, "suite": suite,
                "first_seen": first_seen, "last_seen": last_seen,
            })
    if not candidates:
        raise RuntimeError(
            f"metasnap has no indexed range for {PACKAGE}={VERSION} ({ARCH}) "
            "in Trixie main or Trixie security"
        )
    # Prefer the most recent exact-version snapshot range.
    candidates.sort(key=lambda item: item["last_seen"], reverse=True)
    return candidates


def main() -> None:
    out = Path(os.environ.get("GITHUB_WORKSPACE", ".")) / "p07-wsc-debian-arm64-libpq5-closure.json"
    with tempfile.TemporaryDirectory(prefix="p07-wsc-debian-closure-") as tmp:
        root = Path(tmp)
        keyring_parts = []
        key_records = []
        for filename, (url, expected_sha, expected_fingerprint) in KEYS.items():
            raw = fetch(url)
            actual_sha = hashlib.sha256(raw).hexdigest()
            if actual_sha != expected_sha:
                raise RuntimeError(f"Debian signing-key SHA256 mismatch for {filename}: {actual_sha}")
            asc = root / filename
            asc.write_bytes(raw)
            key_listing = run(["gpg", "--show-keys", "--with-colons", str(asc)])
            fingerprints = [
                line.split(":")[9]
                for line in key_listing.splitlines()
                if line.startswith("fpr:")
            ]
            if not fingerprints or fingerprints[0] != expected_fingerprint:
                raise RuntimeError(
                    f"Debian signing-key fingerprint mismatch for {filename}: "
                    f"{fingerprints[0] if fingerprints else 'no fingerprint'}"
                )
            dearmored = root / (filename + ".gpg")
            run(["gpg", "--batch", "--yes", "--dearmor", "--output", str(dearmored), str(asc)])
            keyring_parts.append(dearmored)
            key_records.append({
                "file": filename, "sha256": actual_sha,
                "primary_fingerprint": expected_fingerprint,
            })
        keyring = root / "debian-trixie-archive-keyring.gpg"
        keyring.write_bytes(b"".join(part.read_bytes() for part in keyring_parts))

        # Reuse the owner-ratified timestamp already validated by the signed empty-status closure audit.
        candidates = [{"archive": "debian", "suite": SUITE_MAIN, "snapshot_timestamp": PINNED_TIMESTAMP}]
        last_error = None
        resolved = None
        for candidate in candidates:
            timestamp = candidate["snapshot_timestamp"]
            sources = root / "sources.list"
            sources.write_text(
                f"deb [arch=arm64 signed-by={keyring}] https://snapshot.debian.org/archive/debian/{timestamp}/ {SUITE_MAIN} main\n"
                f"deb [arch=arm64 signed-by={keyring}] https://snapshot.debian.org/archive/debian-security/{timestamp}/ {SUITE_SECURITY} main\n",
                encoding="utf-8",
            )
            lists = root / "lists"
            lists.mkdir(exist_ok=True)
            (lists / "partial").mkdir(exist_ok=True)
            status = root / "status"
            status_source = INSPECTION_ROOT / "dpkg" / "status"
            extended_states_source = INSPECTION_ROOT / "apt" / "extended_states"
            if not status_source.is_file() or not extended_states_source.is_file():
                raise RuntimeError("Read-only inspection artifact is missing dpkg status or APT extended_states")
            status_bytes = status_source.read_bytes()
            extended_states_bytes = extended_states_source.read_bytes()
            status_sha256 = hashlib.sha256(status_bytes).hexdigest()
            extended_states_sha256 = hashlib.sha256(extended_states_bytes).hexdigest()
            if status_sha256 != EXPECTED_STATUS_SHA256:
                raise RuntimeError(f"dpkg status SHA-256 mismatch: {status_sha256}")
            if extended_states_sha256 != EXPECTED_EXTENDED_STATES_SHA256:
                raise RuntimeError(f"APT extended_states SHA-256 mismatch: {extended_states_sha256}")
            status.write_bytes(status_bytes)
            extended_states = root / "extended_states"
            extended_states.write_bytes(extended_states_bytes)
            common = [
                "-o", f"Dir::Etc::sourcelist={sources}",
                "-o", "Dir::Etc::sourceparts=-",
                "-o", f"Dir::State::lists={lists}",
                "-o", f"Dir::State::status={status}",
                "-o", f"Dir::State::extended_states={extended_states}",
                "-o", "APT::Architecture=arm64",
                "-o", "APT::Architectures=arm64",
                "-o", "Acquire::Check-Valid-Until=false",
                "-o", "Acquire::AllowInsecureRepositories=false",
            ]
            try:
                update_output = run(["apt-get", *common, "update"])
                simulation = run([
                    "apt-get", *common, "-s", "--no-install-recommends",
                    "install", f"{PACKAGE}:{ARCH}={VERSION}",
                ])
                summary = re.search(
                    r"(\d+) upgraded, (\d+) newly installed, (\d+) to remove and (\d+) not upgraded",
                    simulation,
                )
                if not summary:
                    raise RuntimeError("APT simulation did not emit the expected package-action summary")
                upgraded, newly_installed, removed, not_upgraded = map(int, summary.groups())
                if upgraded != 0 or removed != 0 or not_upgraded != 0:
                    raise RuntimeError(
                        "APT simulation must not upgrade, remove or leave packages not upgraded; "
                        f"summary={summary.group(0)}"
                    )
                selected = {}
                for line in simulation.splitlines():
                    match = re.match(r"^Inst\s+(\S+)(?:\s+\[[^]]*\])?\s+\((\S+)", line)
                    if match:
                        name = match.group(1).split(":", 1)[0]
                        selected[name] = match.group(2)
                if selected.get(PACKAGE) != VERSION:
                    raise RuntimeError(f"APT did not resolve the exact target pin; selected={selected.get(PACKAGE)!r}")
                if not selected:
                    raise RuntimeError("APT simulation returned no install actions")
                if newly_installed != len(selected):
                    raise RuntimeError(
                        f"APT summary reports {newly_installed} new packages but parsed {len(selected)} Inst actions"
                    )
                packages = []
                for name, version in sorted(selected.items()):
                    show = run(["apt-cache", *common, "show", f"{name}={version}"])
                    paragraphs = re.split(r"\n\s*\n", show.strip())
                    matches = [parse_control(p) for p in paragraphs if p.strip()]
                    matches = [p for p in matches if p.get("Package") == name and p.get("Version") == version]
                    if not matches:
                        raise RuntimeError(f"Cannot retrieve exact package metadata for {name}={version}")
                    meta = matches[0]
                    arch = meta.get("Architecture", "")
                    if arch not in (ARCH, "all"):
                        raise RuntimeError(f"Unexpected architecture for {name}: {arch}")
                    required = ("Filename", "Size", "SHA256")
                    missing = [field for field in required if not meta.get(field)]
                    if missing:
                        raise RuntimeError(f"Missing metadata fields for {name}={version}: {missing}")
                    packages.append({
                        "package": name,
                        "version": version,
                        "architecture": arch,
                        "filename": meta["Filename"],
                        "size_bytes": int(meta["Size"]),
                        "sha256": meta["SHA256"],
                        "pre_depends": meta.get("Pre-Depends", ""),
                        "depends": meta.get("Depends", ""),
                        "recommends_not_included": meta.get("Recommends", ""),
                    })
                target = next(p for p in packages if p["package"] == PACKAGE)
                resolved = {
                    "schema_version": "1.0.0",
                    "audit_scope": "base-aware metadata-only APT simulation; ARM64 binary dependency delta; Depends and Pre-Depends only",
                    "target": {"package": PACKAGE, "version": VERSION, "architecture": ARCH},
                    "snapshot": {
                        "timestamp": timestamp,
                        "selected_snapshot": candidate,
                        "sources": [
                            {"archive": "debian", "suite": SUITE_MAIN, "component": "main"},
                            {"archive": "debian-security", "suite": SUITE_SECURITY, "component": "main"},
                        ],
                        "valid_until_check_disabled_for_historical_snapshot": True,
                        "apt_signature_verification": "required; apt-get update succeeded against pinned Debian 13 archive signing keys",
                    },
                    "trust": {
                        "debian_archive_keys": key_records,
                    },
                    "resolver": {
                        "architecture": ARCH,
                        "empty_installed_package_status": False,
                        "base_status_sha256": status_sha256,
                        "base_extended_states_sha256": extended_states_sha256,
                        "base_installed_package_records": 87,
                        "base_installed_architecture_counts": {"arm64": 74, "all": 13},
                        "base_auto_marked_installed_records": 60,
                        "recommends": "not installed/resolved; recorded separately per package",
                        "simulation": "apt-get -s --no-install-recommends using the exact pinned base dpkg status and APT extended_states; no package archives downloaded",
                    },
                    "package_count": len(packages),
                    "total_package_archive_bytes": sum(p["size_bytes"] for p in packages),
                    "simulation_summary": summary.group(0),
                    "simulation_counts": {
                        "upgraded": upgraded,
                        "newly_installed": newly_installed,
                        "removed": removed,
                        "not_upgraded": not_upgraded,
                    },
                    "packages": packages,
                    "apt_update_log": update_output,
                    "apt_simulation_log": simulation,
                    "binary_payloads_downloaded": False,
                    "base_status_unchanged_after_simulation": hashlib.sha256(status.read_bytes()).hexdigest() == status_sha256,
                    "base_extended_states_unchanged_after_simulation": hashlib.sha256(extended_states.read_bytes()).hexdigest() == extended_states_sha256,
                    "packages_installed": False,
                    "containers_or_images_created": False,
                }
                if hashlib.sha256(status.read_bytes()).hexdigest() != status_sha256:
                    raise RuntimeError("APT simulation unexpectedly changed the copied base dpkg status")
                if hashlib.sha256(extended_states.read_bytes()).hexdigest() != extended_states_sha256:
                    raise RuntimeError("APT simulation unexpectedly changed the copied base APT extended_states")
                break
            except Exception as exc:
                last_error = exc
                print(f"Snapshot candidate {timestamp} did not resolve cleanly: {exc}", flush=True)
                continue
        if resolved is None:
            raise RuntimeError(f"No candidate snapshot produced a complete dependency closure: {last_error}")
        out.write_text(json.dumps(resolved, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote {out}", flush=True)
        print(f"Selected snapshot: {resolved['snapshot']['timestamp']}", flush=True)
        print(f"Resolved packages: {resolved['package_count']}", flush=True)
        print(f"Base-aware incremental packages: {resolved['package_count']}", flush=True)
        print(f"Package archive bytes (metadata only; not downloaded): {resolved['total_package_archive_bytes']}", flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"ERROR: {error}", file=sys.stderr)
        raise
