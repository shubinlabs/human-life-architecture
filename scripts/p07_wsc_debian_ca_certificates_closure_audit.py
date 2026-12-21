#!/usr/bin/env python3
"""Metadata-only Debian snapshot audit comparing libpq5 with/without ca-certificates.

Only signed repository indexes and pinned archive public keys are fetched.
APT simulations resolve Depends/Pre-Depends; no .deb payload is downloaded or installed.
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import tempfile
import urllib.request
from pathlib import Path

SNAPSHOT = "20261219T084158Z"
LIBPQ_VERSION = "17.12-0+deb13u1"
ARCH = "arm64"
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


def run(command: list[str]) -> str:
    print("+", " ".join(command), flush=True)
    result = subprocess.run(command, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    print(result.stdout, flush=True)
    if result.returncode:
        raise RuntimeError(f"Command failed ({result.returncode}): {' '.join(command)}")
    return result.stdout


def fetch(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "HLA-P07-WS-C-CA-metadata-audit/1.0"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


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


def selected_packages(simulation: str) -> dict[str, str]:
    selected = {}
    for line in simulation.splitlines():
        match = re.match(r"^Inst\s+(\S+)(?:\s+\[[^]]*\])?\s+\((\S+)", line)
        if match:
            name = match.group(1).split(":", 1)[0]
            selected[name] = match.group(2)
    return selected


def main() -> None:
    output = Path("p07-wsc-debian-arm64-ca-certificates-comparison.json")
    with tempfile.TemporaryDirectory(prefix="p07-wsc-ca-closure-") as tmp:
        root = Path(tmp)
        keyring_parts = []
        key_records = []
        for filename, (url, expected_sha, expected_fingerprint) in KEYS.items():
            raw = fetch(url)
            actual_sha = hashlib.sha256(raw).hexdigest()
            if actual_sha != expected_sha:
                raise RuntimeError(f"Signing-key SHA-256 mismatch for {filename}: {actual_sha}")
            asc = root / filename
            asc.write_bytes(raw)
            listing = run(["gpg", "--show-keys", "--with-colons", str(asc)])
            fingerprints = [line.split(":")[9] for line in listing.splitlines() if line.startswith("fpr:")]
            if not fingerprints or fingerprints[0] != expected_fingerprint:
                raise RuntimeError(f"Signing-key fingerprint mismatch for {filename}")
            dearmored = root / (filename + ".gpg")
            run(["gpg", "--batch", "--yes", "--dearmor", "--output", str(dearmored), str(asc)])
            keyring_parts.append(dearmored)
            key_records.append({"file": filename, "sha256": actual_sha, "primary_fingerprint": expected_fingerprint})

        keyring = root / "debian-trixie-keyring.gpg"
        keyring.write_bytes(b"".join(path.read_bytes() for path in keyring_parts))
        sources = root / "sources.list"
        sources.write_text(
            f"deb [arch=arm64 signed-by={keyring}] https://snapshot.debian.org/archive/debian/{SNAPSHOT}/ trixie main\n"
            f"deb [arch=arm64 signed-by={keyring}] https://snapshot.debian.org/archive/debian-security/{SNAPSHOT}/ trixie-security main\n",
            encoding="utf-8",
        )
        lists = root / "lists"
        (lists / "partial").mkdir(parents=True)
        status = root / "status"
        status.write_text("", encoding="utf-8")
        common = [
            "-o", f"Dir::Etc::sourcelist={sources}",
            "-o", "Dir::Etc::sourceparts=-",
            "-o", f"Dir::State::lists={lists}",
            "-o", f"Dir::State::status={status}",
            "-o", "APT::Architecture=arm64",
            "-o", "APT::Architectures=arm64",
            "-o", "Acquire::Check-Valid-Until=false",
            "-o", "Acquire::AllowInsecureRepositories=false",
        ]
        update_log = run(["apt-get", *common, "update"])
        profiles = {
            "without_ca_certificates": ["libpq5:arm64=" + LIBPQ_VERSION],
            "with_ca_certificates": ["libpq5:arm64=" + LIBPQ_VERSION, "ca-certificates"],
        }
        resolved = {}
        for profile, targets in profiles.items():
            simulation = run(["apt-get", *common, "-s", "--no-install-recommends", "install", *targets])
            if re.search(r"^Remv\s", simulation, re.MULTILINE):
                raise RuntimeError(f"{profile}: APT simulation proposes package removals")
            selected = selected_packages(simulation)
            if selected.get("libpq5") != LIBPQ_VERSION:
                raise RuntimeError(f"{profile}: did not select exact libpq5 pin")
            if profile == "with_ca_certificates" and "ca-certificates" not in selected:
                raise RuntimeError("APT did not select ca-certificates")
            packages = []
            for name, version in sorted(selected.items()):
                show = run(["apt-cache", *common, "show", f"{name}={version}"])
                paragraphs = re.split(r"\n\s*\n", show.strip())
                matches = [parse_control(p) for p in paragraphs if p.strip()]
                matches = [p for p in matches if p.get("Package") == name and p.get("Version") == version]
                if not matches:
                    raise RuntimeError(f"Missing exact metadata for {name}={version}")
                meta = matches[0]
                if meta.get("Architecture") not in (ARCH, "all"):
                    raise RuntimeError(f"Unexpected architecture for {name}: {meta.get('Architecture')}")
                for field in ("Filename", "Size", "SHA256"):
                    if not meta.get(field):
                        raise RuntimeError(f"Missing {field} for {name}={version}")
                packages.append({
                    "package": name,
                    "version": version,
                    "architecture": meta["Architecture"],
                    "filename": meta["Filename"],
                    "size_bytes": int(meta["Size"]),
                    "sha256": meta["SHA256"],
                    "pre_depends": meta.get("Pre-Depends", ""),
                    "depends": meta.get("Depends", ""),
                    "recommends_not_included": meta.get("Recommends", ""),
                })
            resolved[profile] = {
                "targets": targets,
                "package_count": len(packages),
                "total_package_archive_bytes": sum(p["size_bytes"] for p in packages),
                "packages": packages,
                "apt_simulation_log": simulation,
            }

        baseline = {p["package"]: p["version"] for p in resolved["without_ca_certificates"]["packages"]}
        with_ca = {p["package"]: p["version"] for p in resolved["with_ca_certificates"]["packages"]}
        delta = [
            {"package": name, "version": version}
            for name, version in sorted(with_ca.items())
            if baseline.get(name) != version
        ]
        result = {
            "schema_version": "1.0.0",
            "audit_scope": "metadata-only; signed Debian snapshot; ARM64 APT simulation; Depends and Pre-Depends only",
            "snapshot": {
                "timestamp": SNAPSHOT,
                "sources": [
                    {"archive": "debian", "suite": "trixie", "component": "main"},
                    {"archive": "debian-security", "suite": "trixie-security", "component": "main"},
                ],
                "historical_valid_until_check_disabled": True,
                "apt_signature_verification": "required; apt-get update succeeded",
            },
            "trust": {"debian_archive_keys": key_records},
            "resolver": {
                "architecture": ARCH,
                "empty_installed_package_status": True,
                "recommends": "excluded",
                "binary_package_payloads_downloaded": False,
                "packages_installed": False,
            },
            "profiles": resolved,
            "with_ca_delta_vs_without_ca": delta,
            "delta_count": len(delta),
            "delta_archive_bytes": sum(
                p["size_bytes"] for p in resolved["with_ca_certificates"]["packages"]
                if any(d["package"] == p["package"] and d["version"] == p["version"] for d in delta)
            ),
            "apt_update_log": update_log,
            "images_pulled_or_built": False,
            "provisioning_performed": False,
        }
        output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote {output}; with-CA delta: {len(delta)} packages", flush=True)


if __name__ == "__main__":
    main()
