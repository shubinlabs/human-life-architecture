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

| Field | Verified value |
|---|---|
| Workflow | [Run #10 — successful](https://github.com/shubinlabs/human-life-architecture/actions/runs/50893781397) |
| Workflow commit | `fa7fec2dfd536ef2258c1ffbf823beac5dec7397` |
| Runner | `ubuntu-24.04-arm`, `aarch64` |
| Python | `3.13.18` |
| uv | `0.10.0` |
| Export command | `uv export --locked --format requirements.txt --no-emit-project --output-file $RUNNER_TEMP/requirements.txt` |
| Export byte length | 7,796 bytes |
| Export SHA-256 | `d7ae962551c4391e2627c8bda7c2e4e4900d3ac7104cf15bdbf6e00743c62078` |
| Lock byte length | 28,241 bytes |
| Lock SHA-256 | `78d6aba1753e0c98ed73c2b697579ae85571776adbb9ffdc5763f13951e713e4` |
| Exported packages | 15 |
| Direct dependencies | 3/3 present |
| Exported SHA-256 hashes | 80 |
| Lock membership | PASS — all 15 package/version pairs present in `uv.lock` |
| Export hash references | PASS — all 80 hashes present in the matching lock package/version entry |
| Reproducibility | PASS — two exports byte-identical |
 
The GitHub artifact `p07-rt04-uv010-arm64-export` (artifact ID `17478411164`) contains `uv.lock`, the exact export, the SHA-256 file and the runner manifest. Artifact ZIP size: 13,021 bytes. GitHub's artifact digest and the independently computed ZIP SHA-256 both equal `e151bd5c5656758666de7944c0ac0988b21908360499296c378994b3b581103b`. The ZIP was downloaded and its contents read back; the manifest and individual file hashes match the workflow logs.

An additional read-back check traversed the lock dependency graph from the three direct dependencies without evaluating marker expressions. All 15 non-virtual lock packages were reachable and exactly matched the 15 exported package names. This is a supplementary graph check, not a marker-aware resolver simulation.

The successful run records the exact uv release asset digest and sidecar digest, source commit, exact lock and export byte hashes, runtime versions, and package/hash inventory. No project dependency installation was attempted.
## 5. Evidence gap and RT-04 disposition

| Evidence item | State | Notes |
|---|---|---|
| Lock source identity | VERIFIED | Target commit, Git blob ID and exact bytes recorded |
| Lock SHA-256 | VERIFIED | Exact bytes independently hashed and matched to workflow manifest |
| uv 0.10.0 official ARM64 binary digest | VERIFIED IN RUNNER | Archive and sidecar digest checks passed before execution |
| uv executable version | VERIFIED | `uv 0.10.0` |
| Installer integrity in existing dependency-install CI | NOT VERIFIED | Existing pip invocation still lacks a pinned pip/hash-enforced wheel |
| Export file and SHA-256 | VERIFIED | 7,796 bytes; exact SHA-256 recorded |
| Export reproducibility | VERIFIED | Two byte-identical exports |
| Export package/version membership | VERIFIED | 15/15 package/version pairs found in `uv.lock` |
| Export hash references | VERIFIED | All 80 exported SHA-256 hashes found in matching lock entries |
| Direct dependency coverage | VERIFIED | All 3 exact direct pins present |
| Dependency graph coverage | VERIFIED BY READ-BACK | 15/15 reachable package names; marker expressions not evaluated |

**RT-04 evidence is complete for the metadata-only installer/export deliverable.** The existing dependency-install workflow still uses an un-hash-pinned pip invocation; the successful run verified the standalone uv tool used to produce the export, not the package-install step. Keep the global RT-04 gate OPEN until the owner accepts this evidence and decides whether the existing CI installer path must be changed before marking the gate closed.
## 6. Next documentary actions

1. Owner reviews this evidence and decides whether the metadata-only export deliverable satisfies RT-04's closure criteria.
2. If the final build-time installer command must be represented in CI, define and approve that exact invocation separately; do not execute package installation as part of this evidence run.
3. Keep RT-01, RT-02 and RT-07 unchanged; they require separately authorized image-layer/package-inventory/build evidence.

RT-01 remains UNKNOWN pending separately authorized image-layer inspection. RT-02 remains OPEN because the base-aware Debian package delta cannot be derived without the base image package inventory. RT-07 remains UNKNOWN pending an independently authorized image build and immutable build receipt.

**No Revision-007 change. No project dependency package download/install, image pull/build, provisioning, container/engine startup, candidate load or benchmark was performed or authorized. Only the uv standalone tool archive was downloaded to the ephemeral metadata-only runner.**
