# WS-C RT-04 — Python Installer and Lock Export Evidence Record

**Document ID:** P07-WS-C-RT04-INSTALLER-EXPORT-EVIDENCE  
**Version:** 0.2.0  
**Status:** METADATA-ONLY EXPORT GENERATED AND VERIFIED — RT-04 DISPOSITION PENDING OWNER ACCEPTANCE  
**Date:** 2026-12-21  
**Target:** Common ARM64 Python runtime for PG-FTS, OS-AUTH and HYBRID; disposable synthetic validation only.

## 1. Scope and safety boundary

This record captures repository state and a controlled metadata-only ARM64 export. The official uv 0.10.0 ARM64 release archive was downloaded to an ephemeral GitHub Actions runner and verified against its published digest before execution. No project dependency, wheel, source distribution or container image was downloaded or installed; no project dependency installation, image pull/build or provisioning was performed.

The record does not authorize image build, provisioning, container startup, candidate loading, endpoint tests or benchmarks. Revision-007 remains FROZEN / UNCHANGED.

## 2. Repository lockfile identity

| Field | Observed value |
|---|---|
| Target branch | `stage-03/p07-wsc-wse-contracts-v1` |
| Source commit | `d8fcad19fb5af72c9601fba409dd540e214663c5` |
| File | `uv.lock` |
| Lock format | `version = 1; revision = 3` |
| Python constraint | `==3.13.18` |
| Exact lock byte length | 28,241 bytes |
| Git blob object ID (SHA-1) | `1b63a253ddbbc5ada48d243705252faf46bc22ab` |
| SHA-256 of exact lock bytes | `78d6aba1753e0c98ed73c2b697579ae85571776adbb9ffdc5763f13951e713e4` |

The Git blob object ID is retained for source identity. The SHA-256 above was computed over the exact `uv.lock` bytes retrieved from the exported workflow artifact and independently re-computed after artifact download; it matches the workflow manifest.

The three approved direct dependencies remain:
- `psycopg==3.3.10`
- `psycopg_pool==3.3.4`
- `opensearch-py==3.2.0`

The existing ARM64 dependency audit records the resolved transitive graph and reports `uv sync --locked --no-install-project --no-build` as successful on the Linux/ARM64 workflow runner. This is dependency-resolution/install evidence, not evidence of a generated export artifact.

## 3. Installer artifact metadata

### 3.1 Existing CI installation path

The current workflow `.github/workflows/p07-wsc-arm64-dependency-lock.yml` uses:
- Python `3.13.18`, ARM64, via `actions/setup-python@v6`;
- `python -m pip install --disable-pip-version-check "uv==0.10.0"`;
- then `uv lock --python 3.13.18` and `uv sync --locked --no-install-project --no-build`.

The workflow pins the uv version but does **not** pin pip itself or pass a hash for the uv wheel. Therefore the current workflow does not yet enforce installer artifact integrity at installation time.

### 3.2 Published PyPI wheel metadata

PyPI publishes an ARM64-compatible wheel for uv 0.10.0:

| Field | Value |
|---|---|
| Filename | `uv-0.10.0-py3-none-manylinux_2_17_aarch64.manylinux2014_aarch64.musllinux_1_1_aarch64.whl` |
| Platform tags | manylinux 2.17 ARM64 / manylinux2014 ARM64 / musllinux 1.1 ARM64 |
| Published SHA-256 | `d4b621bcc5d0139502789dc299bae8bf55356d07b95cb4e57e50e2afcc5f43e1` |
| Published size | approximately 21.6 MB |
| Published upload date | 2026-02-05 |
| PyPI provenance display | No provenance shown for this file in the release-file listing |

This checksum is publisher metadata for the named PyPI wheel; the wheel was not downloaded or independently re-hashed in this audit.

### 3.3 Official GitHub release binary metadata

The immutable Astral uv `0.10.0` GitHub release publishes an ARM64 Linux GNU binary archive:

| Field | Value |
|---|---|
| Release | `https://github.com/astral-sh/uv/releases/tag/0.10.0` |
| Asset | `uv-aarch64-unknown-linux-gnu.tar.gz` |
| Published asset SHA-256 digest | `c300afd5f2d31df039fe6a26a2d68a76b62832098c272a43e1e74ab9efd4fbd7` |
| Asset size | 20,883,168 bytes |
| Checksum sidecar | `uv-aarch64-unknown-linux-gnu.tar.gz.sha256` |
| Sidecar asset digest | `e3aa959ca48bcc3da3ee44646f73dc10cb30558d266e55e302f88f742ac43072` |
| Release `sha256.sum` asset digest | `b77163e0bf5d5fbff91d1b166e00f74ddc18b1e71c95ac28350119df11dc0e45` |

GitHub release metadata marks the release immutable and supplies the asset digests. The metadata-only workflow downloaded the archive and sidecar on the ARM64 runner, verified both files against the recorded immutable GitHub release asset digests, then verified the sidecar's archive checksum against the downloaded archive. The uv executable reported exactly `uv 0.10.0`. This verifies the export toolchain only; it does not replace or modify the existing dependency-install workflow's pip invocation.

## 4. Lock export artifact

**Export status: GENERATED AND VERIFIED.** The exact `requirements.txt` export was generated twice with uv 0.10.0, from the target commit and with `--locked`; both outputs were byte-identical. The same output path was used for both invocations so the generated command header did not create a false difference.

The export must be generated by the exact pinned uv 0.10.0 tool against the repository lockfile without re-locking. Proposed deterministic command for a separately authorized metadata-only export step:

```bash
uv export \
  --locked \
  --format requirements.txt \
  --output-file artifacts/wsc-runtime-requirements.txt
sha256sum uv.lock artifacts/wsc-runtime-requirements.txt
```

The export run must record:
- exact uv executable source, version and SHA-256;
- source commit and exact `uv.lock` bytes;
- exact command and environment (Python 3.13.18, linux/arm64);
- output byte length and SHA-256;
- package/version/hash inventory from the export;
- a machine check that each exported package/version and artifact hash is represented by the lockfile;
- whether every emitted requirement carries a usable artifact hash for the intended binary-only install policy.

Do not claim export determinism until the command has been run twice from the same commit/toolchain and byte-identical output has been verified. Do not assume the export hash from the lockfile hash.

## 5. Evidence gap and RT-04 disposition

| Evidence item | State | Notes |
|---|---|---|
| Lock source identity | VERIFIED | Commit and Git blob SHA-1 recorded |
| Lock SHA-256 | OPEN | Exact byte hash not computed |
| uv 0.10.0 published ARM64 wheel hash | METADATA VERIFIED | PyPI checksum; not independently re-hashed |
| uv 0.10.0 official ARM64 binary digest | METADATA VERIFIED | GitHub immutable-release asset digest |
| Installer integrity enforced by current CI | NOT VERIFIED | Current pip invocation has no `--require-hashes` or pinned pip |
| Export file | NOT GENERATED | No output bytes exist |
| Export SHA-256 | NOT AVAILABLE | Cannot hash a nonexistent artifact |
| Export-to-lock equivalence | NOT TESTED | Requires exact-tool export and validation |

**RT-04 remains OPEN.** The published installer metadata materially narrows the evidence gap, but the lockfile SHA-256, actual installer verification path, export artifact/hash, and export-to-lock equivalence are not yet established.

## 6. Next documentary actions

1. Compute SHA-256 of the exact `uv.lock` bytes from the target commit using a trusted hashing utility; record byte count and hash.
2. Select one installer distribution path (PyPI ARM64 wheel or official GitHub ARM64 binary) and amend the CI/build-tool contract to verify the selected digest before execution. Pin pip if the PyPI path is retained.
3. In a controlled ARM64 metadata-only job, use the exact uv 0.10.0 executable to generate the requirements export with `--locked`; capture the output SHA-256 and package/hash manifest.
4. Compare export contents with `uv.lock` and record the evidence. Until then, keep RT-04 OPEN.

RT-01 remains UNKNOWN pending separately authorized image-layer inspection. RT-02 remains OPEN because the base-aware Debian package delta cannot be derived without the base image package inventory. RT-07 remains UNKNOWN pending an independently authorized image build and immutable build receipt.

**No Revision-007 change. No image pull/build, package download/install, provisioning, container/engine startup, candidate load or benchmark was performed or authorized.**
