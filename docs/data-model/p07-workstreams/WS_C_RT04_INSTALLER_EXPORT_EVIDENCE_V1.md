# WS-C — RT-04 Python installer/export metadata evidence

**Document ID:** P07-WS-C-RT04-INSTALLER-EXPORT-EVIDENCE  
**Version:** 1.0.0  
**Status:** OWNER-ACCEPTED METADATA-ONLY EVIDENCE — RT-04 CLOSED  
**Date:** 2026-12-22  
**Scope:** ARM64 verification of the locked Python dependency export. This record does not claim that project dependencies were installed or that the existing pip-based installation path was exercised.

## 1. Source and execution

- GitHub Actions run: [50893781397](https://github.com/shubinlabs/human-life-architecture/actions/runs/50893781397), SUCCESS.
- Job: Verify pinned ARM64 tooling and export locked requirements (job ID 157096445507).
- Source commit: `fa7fec2dfd536ef2258c1ffbf823beac5dec7397`.
- Runner architecture: `aarch64`; Python: `3.13.18`; `uv`: `0.10.0`.
- The pinned ARM64 `uv` archive was downloaded and its SHA-256 checked against the official release sidecar before execution.
- `uv export --locked --format requirements.txt --no-emit-project` was run twice; the two output files were byte-identical.

## 2. Artifact and hashes

- Artifact: `p07-rt04-uv010-arm64-export`, ID `17478411164`.
- ZIP size: 13,021 bytes.
- ZIP SHA-256: `e151bd5c5656758666de7944c0ac0988b21908360499296c378994b3b581103b`.
- Artifact contains the source `uv.lock`, exported `wsc-runtime-requirements.txt`, `rt04-sha256.txt`, and `rt04-export-manifest.txt`.
- `uv.lock` SHA-256: `78d6aba1753e0c98ed73c2b697579ae85571776adbb9ffdc5763f13951e713e4`.
- Export SHA-256: `d7ae962551c4391e2627c8bda7c2e4e4900d3ac7104cf15bdbf6e00743c62078`.
- The archived `uv.lock` was byte-identical to the current main-branch `uv.lock` at this checkpoint (same Git blob SHA `1b63a253ddbbc5ada48d243705252faf46bc22ab`).

## 3. Assertions recorded in the successful job

- Reproducibility: PASS — two exports byte-identical.
- Lock membership: PASS — all 15 exported package/version pairs exist in `uv.lock`.
- Hash references: PASS — all 80 exported SHA-256 hashes are present in matching lock package entries.
- Direct dependency pins: PASS — all 3 exact direct pins are present in the export and lock.
- Exported package/version pairs: 15.
- No project dependency installation was performed. The workflow downloaded only the pinned `uv` tooling archive and generated/validated the export.

## 4. Closure boundary

**RT-04 is CLOSED for the owner-accepted metadata/export evidence scope.** The result establishes a reproducible, lock-backed, hash-referenced ARM64 requirements export. It does not establish successful installation of project dependencies, does not exercise or harden the existing pip-based dependency-install path, and does not provide a derived-image digest or build receipt. RT-07 remains separate and UNKNOWN. No package installation, image build, provisioning, container/engine startup, candidate load, endpoint test or benchmark is implied.

Revision-007 remains FROZEN / UNCHANGED.