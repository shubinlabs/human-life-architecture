#!/usr/bin/env python3
"""Read-only base-aware APT simulation for the owner-approved CA package.

Uses the exact dpkg status and APT extended_states extracted from the pinned
Python ARM64 child digest. Downloads signed repository indexes only; does not
download .deb payloads, install packages, build images, or start containers.
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import tempfile
import urllib.request
from pathlib import Path

PACKAGE = "ca-certificates"
VERSION = "20250419+deb13u1"
ARCH = "all"
PINNED_TIMESTAMP = "20261219T084158Z"
INSPECTION_ROOT = Path("p07-rt01-readonly-dpkg-inspection/package-db/var/lib")
EXPECTED_STATUS_SHA256 = "fe4cce1f787a07f532c4eec2f1d22af33d52b8ed54495e48beb3c1875c3eb870"
EXPECTED_EXTENDED_STATES_SHA256 = "0b4e49a4a831504a83c4fb788151a7dde6d98b472211c3504d6e24e0d0200146"
EXPECTED_PACKAGE_SHA256 = "c10585ac22c7f617a73d394eea29ba71d0356f350ae973b19043d1b017f80f54"
EXPECTED_PACKAGE_SIZE = 160720
SUITE_MAIN = "trixie"
SUITE_SECURITY = "trixie-security"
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
    request = urllib.request.Request(
        url, headers={"User-Agent": "HLA-P07-RT03-CA-metadata-audit/1.0"}
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def run(command: list[str]) -> str:
    print("+", " ".join(command), flush=True)
    result = subprocess.run(
        command, text=True, stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT, check=False
    )
    print(result.stdout, flush=True)
    if result.returncode:
        raise RuntimeError(f"Command failed ({result.returncode}): {' '.join(command)}")
    return result.stdout


def parse_stanzas(text: str) -> list[dict[str, str]]:
    records: list[dict[str, str]] = []
    for stanza in re.split(r"\n\s*\n", text.strip()):
        fields: dict[str, str] = {}
        current = None
        for line in stanza.splitlines():
            if line[:1].isspace() and current:
                fields[current] += "\n" + line[1:]
            elif ": " in line:
                current, value = line.split(": ", 1)
                fields[current] = value
        if fields:
            records.append(fields)
    return records


def main() -> None:
    status_source = INSPECTION_ROOT / "dpkg" / "status"
    extended_source = INSPECTION_ROOT / "apt" / "extended_states"
    if not status_source.is_file() or not extended_source.is_file():
        raise RuntimeError("Read-only RT-01 artifact lacks dpkg status or APT extended_states")

    status_bytes = status_source.read_bytes()
    extended_bytes = extended_source.read_bytes()
    status_sha = hashlib.sha256(status_bytes).hexdigest()
    extended_sha = hashlib.sha256(extended_bytes).hexdigest()
    if status_sha != EXPECTED_STATUS_SHA256:
        raise RuntimeError(f"Base dpkg status SHA-256 mismatch: {status_sha}")
    if extended_sha != EXPECTED_EXTENDED_STATES_SHA256:
        raise RuntimeError(f"Base APT extended_states SHA-256 mismatch: {extended_sha}")

    base_records = [
        record for record in parse_stanzas(status_bytes.decode("utf-8"))
        if record.get("Package") == PACKAGE
    ]
    installed = [
        record for record in base_records
        if record.get("Status") == "install ok installed"
        and record.get("Version") == VERSION
        and record.get("Architecture") == ARCH
    ]
    if len(installed) != 1:
        raise RuntimeError(
            f"Expected exactly one installed {PACKAGE}={VERSION}:{ARCH}, found {len(installed)}"
        )

    auto_records = [
        record for record in parse_stanzas(extended_bytes.decode("utf-8"))
        if record.get("Package") == PACKAGE and record.get("Auto-Installed") == "1"
    ]
    apt_mark = "auto" if auto_records else "not-listed-as-auto"
    if apt_mark != "not-listed-as-auto":
        raise RuntimeError("CA package APT mark differs from the inspected inventory evidence")

    with tempfile.TemporaryDirectory(prefix="p07-rt03-ca-simulation-") as tmp:
        root = Path(tmp)
        keyring_parts = []
        key_records = []
        for filename, (url, expected_sha, expected_fingerprint) in KEYS.items():
            raw = fetch(url)
            actual_sha = hashlib.sha256(raw).hexdigest()
            if actual_sha != expected_sha:
                raise RuntimeError(f"Debian signing-key SHA-256 mismatch for {filename}: {actual_sha}")
            asc = root / filename
            asc.write_bytes(raw)
            listing = run(["gpg", "--show-keys", "--with-colons", str(asc)])
            fingerprints = [
                line.split(":")[9] for line in listing.splitlines()
                if line.startswith("fpr:")
            ]
            if not fingerprints or fingerprints[0] != expected_fingerprint:
                raise RuntimeError(f"Debian signing-key fingerprint mismatch for {filename}")
            dearmored = root / (filename + ".gpg")
            run(["gpg", "--batch", "--yes", "--dearmor", "--output", str(dearmored), str(asc)])
            keyring_parts.append(dearmored)
            key_records.append({
                "file": filename,
                "sha256": actual_sha,
                "primary_fingerprint": expected_fingerprint,
            })

        keyring = root / "debian-trixie-archive-keyring.gpg"
        keyring.write_bytes(b"".join(part.read_bytes() for part in keyring_parts))
        sources = root / "sources.list"
        sources.write_text(
            f"deb [arch=arm64 signed-by={keyring}] https://snapshot.debian.org/archive/debian/{PINNED_TIMESTAMP}/ {SUITE_MAIN} main\n"
            f"deb [arch=arm64 signed-by={keyring}] https://snapshot.debian.org/archive/debian-security/{PINNED_TIMESTAMP}/ {SUITE_SECURITY} main\n",
            encoding="utf-8",
        )
        lists = root / "lists"
        lists.mkdir()
        (lists / "partial").mkdir()
        status = root / "status"
        status.write_bytes(status_bytes)
        extended = root / "extended_states"
        extended.write_bytes(extended_bytes)
        common = [
            "-o", f"Dir::Etc::sourcelist={sources}",
            "-o", "Dir::Etc::sourceparts=-",
            "-o", f"Dir::State::lists={lists}",
            "-o", f"Dir::State::status={status}",
            "-o", f"Dir::State::extended_states={extended}",
            "-o", "APT::Architecture=arm64",
            "-o", "APT::Architectures=arm64",
            "-o", "Acquire::Check-Valid-Until=false",
            "-o", "Acquire::AllowInsecureRepositories=false",
        ]
        update_log = run(["apt-get", *common, "update"])
        simulation_log = run([
            "apt-get", *common, "-s", "--no-install-recommends",
            "install", f"{PACKAGE}={VERSION}",
        ])

        installs = [line for line in simulation_log.splitlines() if re.match(r"^Inst\s", line)]
        removals = [line for line in simulation_log.splitlines() if re.match(r"^Remv\s", line)]
        summary = re.search(
            r"(\d+) upgraded, (\d+) newly installed, (\d+) to remove and (\d+) not upgraded",
            simulation_log,
        )
        if installs or removals or not summary or tuple(map(int, summary.groups())) != (0, 0, 0, 0):
            raise RuntimeError(
                f"Expected zero incremental CA actions; installs={installs}, removals={removals}, summary={summary.group(0) if summary else 'missing'}"
            )

        show_log = run(["apt-cache", *common, "show", f"{PACKAGE}={VERSION}"])
        metadata = [
            record for record in parse_stanzas(show_log)
            if record.get("Package") == PACKAGE and record.get("Version") == VERSION
        ]
        if len(metadata) != 1:
            raise RuntimeError(f"Expected one signed-index metadata record for {PACKAGE}={VERSION}")
        package = metadata[0]
        if package.get("Architecture") != ARCH:
            raise RuntimeError(f"Unexpected CA package architecture: {package.get('Architecture')}")
        if int(package.get("Size", "0")) != EXPECTED_PACKAGE_SIZE:
            raise RuntimeError(f"CA package size mismatch: {package.get('Size')}")
        if package.get("SHA256") != EXPECTED_PACKAGE_SHA256:
            raise RuntimeError(f"CA package SHA-256 mismatch: {package.get('SHA256')}")

        if hashlib.sha256(status.read_bytes()).hexdigest() != status_sha:
            raise RuntimeError("APT simulation changed copied dpkg status")
        if hashlib.sha256(extended.read_bytes()).hexdigest() != extended_sha:
            raise RuntimeError("APT simulation changed copied APT extended_states")

        evidence = {
            "schema_version": "1.0.0",
            "audit_scope": "base-aware metadata-only APT simulation for the owner-approved CA trust-store package",
            "target": {"package": PACKAGE, "version": VERSION, "architecture": ARCH},
            "base_installed_version": installed[0]["Version"],
            "base_installed_status": installed[0]["Status"],
            "base_installed_apt_mark": apt_mark,
            "snapshot": {
                "timestamp": PINNED_TIMESTAMP,
                "suites": [SUITE_MAIN, SUITE_SECURITY],
                "component": "main",
                "apt_signature_verification": "required; apt-get update succeeded against pinned Debian archive keys",
                "valid_until_check_disabled_for_historical_snapshot": True,
            },
            "trust": {"debian_archive_keys": key_records},
            "base_status_sha256": status_sha,
            "base_extended_states_sha256": extended_sha,
            "target_package_metadata": {
                "filename": package.get("Filename"),
                "size_bytes": int(package["Size"]),
                "sha256": package["SHA256"],
                "depends": package.get("Depends", ""),
                "recommends": package.get("Recommends", ""),
            },
            "package_count": len(installs),
            "packages": [],
            "simulation_summary": summary.group(0),
            "apt_update_log": update_log,
            "apt_simulation_log": simulation_log,
            "binary_payloads_downloaded": False,
            "packages_installed": False,
            "containers_or_images_created": False,
            "base_status_unchanged_after_simulation": True,
            "base_extended_states_unchanged_after_simulation": True,
        }
        out = Path("p07-wsc-debian-arm64-ca-base-aware-simulation.json")
        out.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote {out}", flush=True)
        print("RT03_CA_INCREMENTAL_PACKAGE_COUNT=0", flush=True)
        print("RT03_CA_BASE_AWARE_SIMULATION=PASS", flush=True)


if __name__ == "__main__":
    main()
