# WS-C — Common ARM64 Python Runtime Recipe & Hardening

**Document ID:** P07-WS-C-ARM64-RUNTIME-RECIPE  
**Version:** 0.1.7  
**Status:** OWNER DECISIONS RECORDED — VARIANT B AND HARDENING BASELINE APPROVED — FINAL IMAGE RECIPE NOT YET BUILD-READY  
**Date:** 2026-12-22  
**Scope:** Common adapter runtime for PG-FTS, OS-AUTH and HYBRID; disposable synthetic validation only.

## 1. Purpose and invariants

This document defines a minimal, reproducible runtime design and hardening profile without authorizing or performing an image pull, build, package installation, provisioning, container startup, engine startup, candidate load or benchmark.

The common runtime must remain identical across PG-FTS, OS-AUTH and HYBRID. Candidate-specific behavior belongs in configuration and service topology, not in the Python base or shared client dependencies.

Already owner-ratified inputs (disposable synthetic validation only):

| Input | Exact value |
|---|---|
| Platform | `linux/arm64/v8` |
| Python base | `docker.io/library/python:3.13.18-slim-trixie@sha256:fef1bf0551bb3484ded65b80d46c43ac63aad610c92c162baccf0350554ece72` |
| Python | `3.13.18` |
| Debian release | Debian 13 (Trixie) |
| PostgreSQL client library | `libpq5=17.12-0+deb13u1`, ARM64 |
| libpq package SHA-256 | `bd9032e803a1513fa85aea93e9b239cf4ecbebf9ec0f87b5ecd70448f9c1c3bb` |
| Debian snapshot | `20261219T084158Z` |
| Snapshot suites | `trixie` + `trixie-security`, component `main` |
| Python direct dependencies | `psycopg==3.3.10`, `psycopg_pool==3.3.4`, `opensearch-py==3.2.0` |
| Python dependency lock | Existing repository `uv.lock`; no new direct dependency approved |

These pins do not approve a derived image digest or any provisioning/build action.

## 2. Verified OS package baseline

The signed Debian snapshot audit resolved the mandatory `Depends` / `Pre-Depends` closure for `libpq5=17.12-0+deb13u1` with an empty installed-package status and `--no-install-recommends`:

- 18 ARM64 packages, including `libpq5`.
- Aggregate package archive size from signed index metadata: 7,740,800 bytes.
- Exact versions, filenames, sizes, SHA-256 hashes and dependency fields: `WS_C_DEBIAN_ARM64_LIBPQ5_DEPENDENCY_CLOSURE_V1.md`.
- Snapshot signing keys were checked by pinned SHA-256 and primary fingerprint; APT signature verification succeeded.
- No `.deb` payloads were downloaded or installed.

The 18 packages are a **conservative empty-status reference closure**, not an instruction to reinstall or downgrade all 18 packages into the Python base. The owner-approved read-only inspection of the exact pinned ARM64 child digest subsequently established the installed base inventory (87 installed records: 74 arm64 and 13 all). A base-aware APT simulation against the exact dpkg status and APT extended-state files then resolved the actual incremental plan for `libpq5=17.12-0+deb13u1`: 10 new ARM64 packages, 1,070,980 bytes of archive metadata, zero upgrades, zero removals and zero not-upgraded packages. No `.deb` payload was downloaded and no package was installed. See §7 RT-01/RT-02 and the machine-readable evidence linked there.

The previous mandatory audit excluded `Recommends`, including `ca-certificates`. A separate signed-snapshot metadata audit has now resolved the optional CA profile from the same timestamp: 21 packages / 9,511,444 bytes from empty status, versus 18 / 7,740,800 bytes without the CA package. The three-package delta is 1,770,644 bytes: `ca-certificates=20250419+deb13u1` (all, 160,720 bytes), `debconf=1.5.91` (all, 121,088 bytes), and `openssl=3.5.10-1~deb13u1` (arm64, 1,488,836 bytes). Exact SHA-256 values and workflow evidence are recorded in `WS_C_DEBIAN_ARM64_CA_CERTIFICATES_OPTIONAL_CLOSURE_V1.md`. This remains an empty-status closure, not the incremental delta against the Python base.

## 3. Minimal runtime recipe — reproducibility contract

The final image recipe must be generated from these inputs, not from floating tags or live Debian mirrors:

1. Pin the exact ARM64 child manifest digest shown in §1; never use the floating `python:3.13` or `slim-trixie` tag as the build input.
2. Configure only the two Debian snapshot sources at `20261219T084158Z` (`trixie` and `trixie-security`, `main`). Use the two previously audited Debian 13 archive key files, validating their exact SHA-256 values and primary fingerprints before APT accepts signed Release metadata.
3. Keep APT signature verification enabled. Disabling the historical snapshot `Valid-Until` freshness check is permitted only for this fixed historical snapshot; it must not disable Release signature verification or allow insecure repositories.
4. Install only exact package versions required by the base-image-aware dependency simulation, with `--no-install-recommends`. Do not run `apt-get upgrade`, use an unpinned live mirror, or silently include suggested/recommended packages.
5. Use the existing `uv.lock` as the Python dependency source of truth. Install only the three approved direct dependencies and their locked transitive dependencies; binary distributions only, no source builds. The build-time mechanism and exact tool artifact/hash must be recorded before the Dockerfile is declared build-ready. Do not add `uv` as an application runtime dependency.
6. Remove APT lists and temporary package-manager material from the same image layer in which they are created. Do not retain package archives, compiler toolchains, build caches, credentials, repository keys not needed at runtime, or audit artifacts in the final runtime filesystem.
7. Record source commit, base child digest, Debian snapshot, key fingerprints/hashes, resolved OS package manifest, `uv.lock` hash, build-tool digest, build command, resulting image digest and SBOM/provenance as one immutable build receipt.

### Recipe skeleton (not an executable/approved Dockerfile)

```dockerfile
FROM docker.io/library/python:3.13.18-slim-trixie@sha256:fef1bf0551bb3484ded65b80d46c43ac63aad610c92c162baccf0350554ece72

# The final recipe must COPY a separately verified Debian 13 archive keyring,
# configure only snapshot 20261219T084158Z, and install the exact 10-package
# base-aware delta recorded in the RT-02 simulation evidence. The 18-package
# empty-status closure is a conservative reference, not a bulk install list.
# Include the owner-approved ca-certificates Variant B profile, subject to the base-aware APT plan.

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    TZ=Etc/UTC \
    LANG=C.UTF-8 \
    LC_ALL=C.UTF-8

WORKDIR /app

# Install the locked Python runtime dependencies using a separately pinned
# build-time installer and a hash-checked export of the existing uv.lock.
# The final installer command is intentionally withheld until its artifact
# provenance and the exact export are recorded.

# Create an unprivileged runtime identity and grant write access only to
# explicitly declared application/temp paths.
USER 10001:10001

# Copy application source with non-root ownership; do not copy secrets.
```

The skeleton deliberately omits the APT install command and Python installer invocation. The base-aware OS package delta is verified by RT-02, and RT-03 confirms that the approved CA package is already present in the pinned base (zero incremental CA actions). The exact executable Python dependency-install path remains unresolved: RT-04 closes only owner-accepted metadata/export evidence and does not prove the existing pip-based project dependency-install path. The skeleton is not a runnable Dockerfile and must not be treated as one.

### 3.1 B-01 — Static Python environment contract (v1.0.0)

B-01 is **CLOSED at the static-specification level**. The authoritative contract is `WS_C_B01_PYTHON_ENVIRONMENT_STATIC_SPEC_V1.md`.

The common environment is fixed as follows:

| Property | Required value |
|---|---|
| Builder and final base | Same exact pinned Python ARM64 child digest from §1 |
| Python executable in base | `/usr/local/bin/python3.13` |
| Virtual environment | `/opt/venv` |
| Venv interpreter | `/opt/venv/bin/python` |
| Runtime `VIRTUAL_ENV` | `/opt/venv` |
| Runtime `PATH` | `/opt/venv/bin:/usr/local/bin:/usr/bin:/bin` |
| Interpreter entrypoint | `["/opt/venv/bin/python"]` |
| Runtime UID/GID | `10001:10001` |

The builder stage creates the environment at `/opt/venv`; the final stage starts from the same exact base digest and receives that directory at the identical absolute path. The environment is not relocated or recreated. The final stage must not receive the `uv` installer, build caches, package caches, temporary exports or toolchains. The runtime identity requires read/execute access to the environment, not write access.

The common dependency project has `package = false` and no service module or console-script entrypoint. B-01 therefore fixes the interpreter entrypoint only; the owning candidate runtime profile must supply the approved application command in exec form. No application command is inferred here.

This is a static contract, not implemented Dockerfile instructions or runtime evidence. B-02 through B-05 remain open, and the recipe remains **NOT BUILD-READY**.

### 3.2 B-02 — Locked wheel-only Python installation contract

B-02 is **CLOSED at the static-specification level**. The authoritative contract is `WS_C_B02_LOCKED_WHEEL_INSTALL_STATIC_SPEC_V1.md` v1.0.0.

The future builder-stage invocation is fixed as:

```sh
UV_PROJECT_ENVIRONMENT=/opt/venv \
uv sync \
  --locked \
  --no-install-project \
  --no-build \
  --no-cache \
  --python /usr/local/bin/python3.13
```

The command binds the environment to the B-01 path and exact interpreter; `--locked` forbids lockfile refresh; `--no-install-project` excludes the virtual dependency project; `--no-build` enforces wheel-only behavior (equivalent to `--only-binary :all:`); and `--no-cache` prevents reuse of persistent cached wheels, including wheels previously built from source. Hash verification remains enabled by default and must not be disabled.

Static inspection of the current `uv.lock` (Git blob `1b63a253ddbbc5ada48d243705252faf46bc22ab`; accepted RT-04 file SHA-256 `78d6aba1753e0c98ed73c2b697579ae85571776adbb9ffdc5763f13951e713e4`) found 16 package records: 15 third-party registry dependencies and one virtual project record excluded by the command. All 67 wheel records have SHA-256 values, and every one of the 15 third-party packages has at least one compatible Linux ARM64 / CPython 3.13 wheel. Native ARM64 wheels are present for `charset-normalizer`, `grpcio` and `protobuf`; the remaining packages have compatible universal wheels.

The previous ARM64 audit ran `uv sync --locked --no-install-project --no-build` successfully with uv 0.10.0 and Python 3.13.18. That is command-level evidence only; the exact final invocation above and the pinned-base stage path have not been executed. This contract is not implementation or runtime proof. B-03 through B-05 remain open and the recipe remains **NOT BUILD-READY**.

### 3.3 B-03 — APT same-layer cleanup and stage exclusion contract

B-03 is **CLOSED at the static-specification level**. The authoritative contract is `WS_C_B03_APT_LAYER_CLEANUP_AND_STAGE_EXCLUSIONS_STATIC_SPEC_V1.md` v1.0.0.

The final runtime stage may add only the exact ten-package RT-02 ARM64 delta (with the pinned versions in the B-03 specification), and only if a future base-aware solver plan still matches the immutable RT-02 manifest: 10 packages, zero upgrades, zero removals and zero not-upgraded packages. The approved `ca-certificates=20250419+deb13u1` package is already present in the pinned base and must not be redundantly installed. Recommendations and the conservative empty-status 18/21-package closures are not install lists.

All transient APT work in the final stage MUST be performed in one Dockerfile `RUN` instruction: enable only the two signed Debian snapshot suites at `20261219T084158Z`; validate the approved archive-key fingerprints and SHA-256 values; run `apt-get update`; install the ten exact version-pinned packages with `--no-install-recommends`; run `apt-get clean`; and remove `/var/lib/apt/lists/*`, `/var/cache/apt/archives/*`, and temporary source/configuration files before that layer commits. Signature verification remains enabled; only the historical snapshot's `Valid-Until` freshness check may be disabled.

The builder stage owns `uv`, its installer/checksum material, any specifically justified fetch/verification utility, and all caches, temporary files or build tools. The final stage MUST NOT receive `uv`, installer archives, APT indexes/archives, wheel caches, temporary snapshot source/key material, compilers, linkers, headers, build backends, credentials, build logs or builder home directories. The approved cross-stage environment transfer remains only B-01's `/opt/venv`, plus separately enumerated application/runtime inputs. Preserve `/var/lib/dpkg`, installed runtime libraries, the approved system CA bundle and base-managed trust files.

This is a static behavior contract, not a Dockerfile or image-layer verification. B-04 and B-05 remain open; the recipe remains **NOT BUILD-READY**.

## 4. CA trust-store comparison — Variant B approved by owner

There are two distinct trust mechanisms and they must not be conflated:

- Python `requests` / the OpenSearch client dependency tree already resolves `certifi` through the approved `opensearch-py==3.2.0` lock. This supplies a Python CA bundle; it does **not** install Debian's system CA bundle.
- PostgreSQL `libpq` system trust mode (`sslrootcert=system`) depends on the operating-system trust store. The prior Debian package audit explicitly recorded `ca-certificates` as a recommendation and excluded it from the mandatory 18-package closure.

| Consideration | Variant A — without OS `ca-certificates` | Variant B — with OS `ca-certificates` |
|---|---|---|
| Mandatory 18-package libpq closure | Unchanged | Unchanged as a baseline; optional CA package and its own dependency delta must be separately resolved |
| Python OpenSearch TLS | Python `certifi` bundle remains available | Same |
| libpq `sslrootcert=system` | Not a supported assumption; use an explicitly mounted CA file and set `sslrootcert` to that file | Supported once the system bundle is present and configured |
| Generic OS tools / libraries using system trust | No general system CA bundle can be assumed | Standard Debian system trust bundle available |
| Image footprint | Smallest; avoids optional package and its transitive dependencies | Approved CA bundle is already present in the pinned base; RT-03 verified zero incremental CA package actions |
| Operational model | Every TLS client must be configured with an explicit CA path or its own trust bundle | Standard system trust path plus optional explicit private CA mounts |
| Main risk | Hidden dependency on system trust fails at runtime; every client must be audited | Larger image and CA-store update/provenance responsibility |

### Variant A — no system CA package

- Do not configure `sslrootcert=system` for libpq.
- For PostgreSQL, mount the approved CA certificate read-only and set `sslmode=verify-full` plus an explicit `sslrootcert=/run/secrets/.../ca.pem` path.
- For OpenSearch, retain certificate verification; use the locked Python `certifi` bundle or a separately mounted private CA bundle.
- Never use `sslmode=disable`, `sslmode=require` without hostname verification, `verify_certs=False`, or equivalent TLS-verification bypasses.
- This variant is acceptable only if all outbound TLS clients and their CA paths are explicitly enumerated and tested.

### Variant B — system CA package

- Add `ca-certificates` as an explicit package, not by silently changing the meaning of `--no-install-recommends`.
- Use the metadata-verified pins and hashes in `WS_C_DEBIAN_ARM64_CA_CERTIFICATES_OPTIONAL_CLOSURE_V1.md` for the empty-status reference closure.
- The actual pinned-base inventory and base-aware APT simulation are now complete: `ca-certificates=20250419+deb13u1:all` is already installed, so RT-03 records zero incremental CA package actions. Do not add the empty-status three-package delta on top of the pinned base.
- Use the system bundle for libpq only when configured for `sslrootcert=system`; continue to verify server identity with `sslmode=verify-full`.
- Keep private/internal CA roots separately versioned and mounted read-only; do not bake private trust roots or credentials into the image.

**Current owner-approved disposition:** Variant B is APPROVED for the common ARM64 Python runtime: include `ca-certificates=20250419+deb13u1` from snapshot `20261219T084158Z`. The 21-package / 9,511,444-byte figure and three-package / 1,770,644-byte delta are empty-status metadata reference values only. RT-01/RT-03 subsequently verified that the approved CA package is already installed in the pinned Python base and that the base-aware incremental CA package delta is zero. Variant A is not selected.

## 5. Runtime hardening profile

The following controls are OWNER-APPROVED for the common ARM64 Python runtime and disposable synthetic-validation candidates (PG-FTS, OS-AUTH, HYBRID). The approval is limited to the listed settings and does not authorize implementation, provisioning or execution.

| Control | Approved setting | Verification requirement |
|---|---|---|
| User | Non-root UID/GID `10001:10001` | Process UID/GID inspection; application files are not writable by the runtime identity except declared paths |
| Filesystem | Read-only root filesystem at runtime | Runtime configuration inspection; only explicitly declared temp/data paths writable |
| Linux capabilities | Drop all capabilities; add none | Runtime configuration inspection |
| Privilege escalation | `no-new-privileges:true` | Runtime configuration inspection |
| Network | Private candidate network only; no public DB/search ports | Network/port inspection |
| Egress | No general internet egress during measurement windows | Network policy and observed egress evidence |
| Secrets | Read-only secret mounts; never image layers, source, args or logs | Secret scan and mount inspection |

The following are runtime design requirements already present in the recipe, but are not newly ratified by the container-hardening decision: Python environment (`PYTHONDONTWRITEBYTECODE=1`, `PYTHONUNBUFFERED=1`), locale/time (`C.UTF-8`, `Etc/UTC`), mandatory TLS verification, package-cache cleanup and one foreground non-root process. Resource limits remain unapproved and must not be inferred from runner class. The approved controls do not define CPU, memory, storage, network throughput, wall-clock or spend ceilings. Verification evidence is still required after a separately authorized implementation; approval of a control is not evidence that it has been implemented or tested.

## 6. Health and smoke-check contract

Checks to run only after a separately authorized build/container test:

1. Python reports exactly `3.13.18` and `aarch64`.
2. Import `psycopg`, `psycopg_pool`, and `opensearchpy`; verify exact distribution versions against the approved pins.
3. Resolve `libpq.so.5` and verify the loaded libpq major is 17; do not accept the earlier runner-only observation of libpq 19.0 as evidence for the image.
4. Record `ssl.get_default_verify_paths()`, Python `certifi.where()` and (if Variant B is selected) the Debian system CA bundle path.
5. Verify the process runs as the selected non-root UID and the root filesystem is read-only except declared mounts.
6. Verify TLS configuration rejects an untrusted CA and a hostname mismatch; never connect to production.
7. A process-local health check may test imports and local application readiness without contacting PostgreSQL/OpenSearch. A separate readiness check may test candidate service connectivity only in an explicitly authorized disposable environment.

No health check, import test, TLS test, image inspection or container execution was performed as part of this documentation task.

## 7. Unresolved metadata and owner decisions

| ID | Item | State / next evidence |
|---|---|---|
| RT-01 | Actual package inventory of the pinned Python base | **CLOSED — INSTALLED INVENTORY VERIFIED**; exact pinned ARM64 dpkg state: 87/87 installed records (74 arm64, 13 all), 60 APT auto-marked, 27 not listed as auto, no holds; all 87 qualified SPDX binary PURLs match exact installed name/version/architecture; 35 unqualified source PURLs map to installed binary packages; see `WS_C_RT01_BASE_IMAGE_PACKAGE_INVENTORY_EVIDENCE_V1.md` §2.7 and `evidence/WS_C_RT01_PINNED_ARM64_DPKG_INVENTORY_V1.json` |
| RT-02 | Base-aware exact incremental APT plan for libpq | **CLOSED — SIMULATION + DETERMINISTIC PACKAGE MANIFEST VERIFIED**; exact pinned ARM64 dpkg status + APT extended_states and signed snapshot `20261219T084158Z` resolve 10 new ARM64 packages (1,070,980 bytes), 0 upgrades, 0 removals and 0 not-upgraded; no `.deb` payload downloaded/installed. Recipe input is `evidence/P07_RT02_BASE_AWARE_PACKAGE_MANIFEST_V1.json`, exact-byte SHA-256 `968bd95d00cde88285f387574d24f83fddf6b9424413160397467e3ca74d1c09`; generated from `evidence/WS_C_RT02_BASE_AWARE_LIBPQ5_APT_SIMULATION_V1.json` (SHA-256 `6eb8be254dd72b1125a80be41769684054f3a5e1dc79323cccac70bc36320132`) by `scripts/p07/generate_rt02_package_manifest.py`; see workflow `.github/workflows/p07-rt02-package-manifest.yml` |
| RT-03 | `ca-certificates` exact version/hash/size and base-aware incremental delta | **CLOSED — BASE-AWARE APT SIMULATION VERIFIED; ZERO INCREMENTAL PACKAGES**; exact pinned base already contains `ca-certificates=20250419+deb13u1:all`; signed snapshot metadata SHA-256/size verified; simulation returned zero upgrades/installs/removals; see §9 and `WS_C_RT03_CA_BASE_AWARE_SIMULATION_V1.md` |
| RT-04 | Python installer/export artifact and hashes derived from `uv.lock` | **CLOSED — OWNER ACCEPTED METADATA-ONLY EVIDENCE**; export reproducibility, lock membership and hash references verified; see `WS_C_RT04_INSTALLER_EXPORT_EVIDENCE_V1.md` and Actions run [50893781397](https://github.com/shubinlabs/human-life-architecture/actions/runs/50893781397). Existing pip-based dependency-install path was not exercised and is outside the accepted RT-04 closure scope. |
| RT-05 | Final runtime UID/GID and filesystem/security policy ratification | APPROVED — UID/GID `10001:10001` and hardening controls ratified in §§16–17; implementation verification remains pending |
| RT-06 | CA variant selection | APPROVED — Variant B (`ca-certificates=20250419+deb13u1`) ratified in §15; RT-03 CLOSED — package already present in pinned base; zero incremental CA package actions |
| RT-07 | Final derived image digest/SBOM/build receipt | UNKNOWN; no build authorized/performed |

Owner disposition (2026-12-21): RT-04 is CLOSED on the basis of the accepted metadata-only ARM64 evidence. The controlled run verified the uv 0.10.0 tool archive before execution, generated two byte-identical locked exports, recorded exact SHA-256 values for `uv.lock` and the export, and validated all 15 exported package/version pairs plus all 80 exported hashes against matching lock entries. This closure does not claim that the existing pip-based dependency-install workflow was exercised or independently hardened; no project dependencies were installed. The accepted evidence record is `WS_C_RT04_INSTALLER_EXPORT_EVIDENCE_V1.md`; workflow run [50893781397](https://github.com/shubinlabs/human-life-architecture/actions/runs/50893781397).

## 8. Evidence and explicit non-actions

- Debian closure audit: [workflow run 50574899857](https://github.com/shubinlabs/human-life-architecture/actions/runs/50574899857), source commit `5963846a94c2582c0d029123b5b4863cf60d3989`.
- Machine-readable closure artifact: [17345306228](https://github.com/shubinlabs/human-life-architecture/actions/runs/50574899857/artifacts/17345306228), SHA-256 `a3ce06514483b6269ff0bbc7d5d2220a7753ee86c02c36d50302dcca89e5ac67`.
- Optional CA closure comparison: [workflow run 50654670739](https://github.com/shubinlabs/human-life-architecture/actions/runs/50654670739), SUCCESS; artifact [17377835831](https://github.com/shubinlabs/human-life-architecture/actions/runs/50654670739/artifacts/17377835831), SHA-256 `90d7e51b7d22bc36148c197e8dc3f115c733e66c000dc56e61c1e6ac03517182`.
- Exact CA package metadata: `WS_C_DEBIAN_ARM64_CA_CERTIFICATES_OPTIONAL_CLOSURE_V1.md`.
- Existing Python dependency lock/import evidence is recorded in `WS_C_ARM64_DEPENDENCY_AUDIT.md` and `WS_C_ARM64_RUNTIME_PARITY_AUDIT.md`.

RT-01/RT-02 evidence disposition (supersedes the earlier metadata-only assessment in this section): RT-01 is **CLOSED — INSTALLED INVENTORY VERIFIED** based on the owner-approved read-only inspection of the exact pinned ARM64 child digest. Four OCI layer blobs were downloaded and verified; only selected dpkg/APT database paths were reconstructed, without running the image. The resulting 87 installed package/version/architecture tuples (74 arm64, 13 all) reconcile exactly with the 87 architecture-qualified binary PURLs in the digest-bound SPDX SBOM; the 35 unqualified PURLs are source-package references. See `WS_C_RT01_BASE_IMAGE_PACKAGE_INVENTORY_EVIDENCE_V1.md` §2.7 and inventory JSON SHA-256 `c9a46a7339f0324e2a1108242ef0fce832925fa4b8fd68f675ec17e0dae54d8f`; inspection run [50899714792](https://github.com/shubinlabs/human-life-architecture/actions/runs/50899714792).

RT-02 is **CLOSED — BASE-AWARE APT SIMULATION VERIFIED**. The exact inspected dpkg status and APT extended-state files were used with signed Debian Snapshot metadata to simulate 10 new ARM64 packages (1,070,980 bytes), zero upgrades, zero removals and zero not-upgraded packages. No `.deb` payload was downloaded or installed. See `WS_C_DEBIAN_ARM64_LIBPQ5_DEPENDENCY_CLOSURE_V1.md` §8, simulation JSON SHA-256 `6eb8be254dd72b1125a80be41769684054f3a5e1dc79323cccac70bc36320132`, and Actions run [50901007187](https://github.com/shubinlabs/human-life-architecture/actions/runs/50901007187).

RT-01 through RT-04 are **CLOSED** within their bounded evidence scopes. RT-07's derived-image/build receipt remains unresolved. The runtime recipe is NOT BUILD-READY. No image build, package archive download/install, provisioning, container/engine start, candidate load, TLS endpoint test or benchmark was performed. Revision-007 remains FROZEN / UNCHANGED.


## 9. RT-03 base-aware CA package delta — verified — 2026-12-22

The owner-approved CA trust-store package is already present in the exact pinned ARM64 base at the owner-ratified version. A separate signed-snapshot APT simulation verified that no incremental CA package action is required.

- Workflow: [GitHub Actions run 50923438162](https://github.com/shubinlabs/human-life-architecture/actions/runs/50923438162), SUCCESS.
- Base-aware job: `Verify CA package is already present in the pinned ARM64 base`, job ID `157197582817`, SUCCESS.
- Artifact: `p07-rt03-ca-base-aware-arm64-simulation`, ID `17489883794`; ZIP SHA-256 `74f196bfb33e6a2abd287883c75d2e26fea92beeea46ac0f1255e7d535d1ea14`.
- Normalized JSON SHA-256: `8fe2f3bcaa095749ad5096f40159cbde474cfebba9cce2ae8eb02b240bd613c0`.
- Target: `ca-certificates=20250419+deb13u1:all`; base dpkg status reports `install ok installed`; APT mark is not-listed-as-auto.
- Signed snapshot: `20261219T084158Z`, suites `trixie` and `trixie-security`; package metadata filename `pool/main/c/ca-certificates/ca-certificates_20250419+deb13u1_all.deb`, size 160,720 bytes, SHA-256 `c10585ac22c7f617a73d394eea29ba71d0356f350ae973b19043d1b017f80f54`.
- Exact RT-01 base dpkg status SHA-256 `fe4cce1f787a07f532c4eec2f1d22af33d52b8ed54495e48beb3c1875c3eb870`; APT extended_states SHA-256 `0b4e49a4a831504a83c4fb788151a7dde6d98b472211c3504d6e24e0d0200146`.
- Simulation: `0 upgraded, 0 newly installed, 0 to remove and 0 not upgraded`. No .deb payload downloaded; no package installed; both copied base-state hashes remained unchanged; no container/image created.

**RT-03: CLOSED — base-aware incremental CA package delta is zero.** The earlier 21-package empty-status CA closure remains a conservative reference profile; it is not an incremental install list for the pinned base. RT-07 remains UNKNOWN and the runtime recipe remains NOT BUILD-READY. No image build, provisioning, container/engine startup, endpoint test, candidate load or benchmark is authorized by this evidence. Revision-007 remains FROZEN / UNCHANGED.

## 15. Owner decision — system CA trust store — 2026-12-20

**APPROVED BY OWNER: Variant B.** The common ARM64 Python runtime shall include Debian `ca-certificates`, using the metadata-verified package version `20250419+deb13u1` from snapshot `20261219T084158Z`. The corresponding empty-status reference closure is 21 packages / 9,511,444 bytes, with a three-package delta (`ca-certificates`, `debconf`, `openssl`) of 1,770,644 bytes over the no-CA profile. Exact hashes and sizes remain in `WS_C_DEBIAN_ARM64_CA_CERTIFICATES_OPTIONAL_CLOSURE_V1.md`.

This approval selects the system trust-store design only. The three-package / 1,770,644-byte delta is an empty-status reference closure, not the pinned-base incremental plan; RT-03 verifies that the approved CA package is already installed and the incremental CA package delta is zero. Private/internal CA roots must still be supplied separately where needed, mounted read-only, and must not be replaced by disabling TLS verification.

**Authorization boundary:** this decision does NOT authorize image pull, image build, package archive download, package installation, provisioning, container/engine startup, candidate loading, endpoint tests or benchmark execution. Those actions require separate explicit authorization. The Dockerfile remains a non-executable skeleton until the exact executable Python dependency-install path is resolved and separately validated.


## 16. Owner decision — runtime UID/GID — 2026-12-20

**APPROVED BY OWNER: UID/GID `10001:10001`.** The common ARM64 Python runtime shall use UID `10001` and GID `10001` for its non-root runtime identity across PG-FTS, OS-AUTH and HYBRID disposable synthetic-validation candidates.

This approval fixes the runtime identity only. It does not approve the remaining hardening proposals (read-only root filesystem, dropping all Linux capabilities, `no-new-privileges`, secret-mount policy, network/egress restrictions), nor does it authorize image pull/build, package archive download, package installation, provisioning, container/engine startup, candidate loading, endpoint tests or benchmark execution. Image build/install is explicitly NOT AUTHORIZED. Revision-007 remains FROZEN / UNCHANGED.


## 17. Owner decision — container hardening baseline — 2026-12-20

**APPROVED BY OWNER for the common ARM64 Python runtime and disposable synthetic-validation candidates (PG-FTS, OS-AUTH, HYBRID):**
- Root filesystem: read-only.
- Linux capabilities: drop all capabilities.
- Process security: enable `no-new-privileges`.
- Secrets: mount read-only; no writable secret mounts.
- Network: private candidate network; do not publish DB or search service ports to public interfaces.
- Measurement egress: no general internet egress during measurement windows.

This approval ratifies the listed baseline only. It does not authorize provisioning, image pulls/builds, package downloads/installations, container creation or startup, engine startup, candidate loading, endpoint tests or benchmark execution. Image build/install remains explicitly NOT AUTHORIZED. No provisioning or container launch is authorized. Revision-007 remains FROZEN / UNCHANGED.


### 3.4 B-04 — static recipe implementation boundary

B-04 static design and remaining blockers are documented in `WS_C_B04_EXECUTABLE_RECIPE_STATIC_SPEC_V1.md` v0.1.0. The future recipe must implement the exact B-01/B-02/B-03 contracts, including the pinned uv asset and sidecar, same-digest two-stage ARM64 base, /opt/venv transfer, ephemeral read-only Debian signing-key mounts, exact RT-02 package plan and same-RUN APT cleanup.

No executable Dockerfile is accepted yet. The BuildKit frontend digest, solver-plan assertion, final context allow-list, candidate application arguments and secret-source custody remain explicit pre-build blockers. This recipe remains NOT BUILD-READY.

### 3.5 B-05 — manifest and receipt contracts

B-05 defines the future build-context manifest and build-receipt contracts in `WS_C_B05_BUILD_CONTEXT_AND_RECEIPT_SCHEMA_V1.md` v1.0.0 and the two JSON Schemas under `schemas/`. The manifest must bind the clean source commit, exact platform/base, Dockerfile/frontend, all admitted file hashes, immutable external inputs and non-secret key identities/digests. The future receipt must bind actual installed inventories, output image digests, SBOM/provenance and evidence hashes.

No manifest instance or build receipt exists. Schema checks do not establish image provenance or build success. No build or runtime operation is authorized by these contracts.


## 18. B-04 static Dockerfile implementation — 2026-12-22

The static source implementation is now present in the repository:
- `Dockerfile` — two-stage ARM64 Python runtime, pinned frontend, pinned uv assets, same-layer signed-snapshot APT transaction and ephemeral secret mounts.
- `Dockerfile.dockerignore` — default-deny context allow-list.
- `scripts/p07/assert_rt02_apt_plan.py` — standard-library source/hash/key/solver guard.
- `tests/p07/test_assert_rt02_apt_plan.py` — synthetic APT output tests.

The shared image intentionally has the Python interpreter entrypoint and no CMD; candidate service commands remain in the later candidate launch profile. The exact frontend index digest is recorded in B-04 v0.2.0. No Dockerfile parser or frontend was invoked and no image operation was performed.

The static CI workflow also generates the B-05 exact-commit build-context manifest and checksum artifact. External Debian key files and the actual builder identity/version remain pre-build inputs. Overall build readiness remains NOT BUILD-READY and build remains NOT AUTHORIZED.


## 19. Package 3 — Pre-Build Readiness Review (2026-12-22)

The static review is recorded in `WS_C_RT07_PACKAGE_3_PRE_BUILD_READINESS_REVIEW_V1.md`. Its outcome is **REVIEW COMPLETE — NOT READY**.

Packages 1 and 2 are closed; their evidence has been owner-verified/accepted. The current Dockerfile and B-01 through B-04 implementation pass static source review. B-05 now includes a fail-closed standard-library validator that applies every keyword used by the committed manifest schema and verifies cross-field bindings against the exact clean checkout. Exact-head static CI run #50944399945 passed the synthetic tests and generated-manifest verification. The build receipt remains uncreated.

The Debian key bytes remain outside the repository and have not been provisioned to the future BuildKit execution environment. The accepted GitHub-hosted ARM64 builder is ephemeral and must be recaptured/compared in the actual future build job; relevant BuildKit configuration and entitlements remain to be recorded. Dockerfile frontend/parser validation has not been performed and remains outside the current authorization boundary. Runtime hardening controls beyond the image's non-root UID/GID require a separately reviewed launch profile and runtime verification.

**Overall: NOT BUILD-READY / BUILD NOT AUTHORIZED.** No frontend/image/package download, installation, parser invocation, build, provisioning, container startup, endpoint/runtime test, candidate load or benchmark was performed. Revision-007 remains **FROZEN / UNCHANGED**.


### B-05 manifest-instance validation update (2026-12-22)

The validator and CI integration are implemented in HLA PR #89. Exact-head run [#50944399945](https://github.com/shubinlabs/human-life-architecture/actions/runs/50944399945) passed on `f312e83c26209dad27e8c170b4eb6205fa1d8983`, including schema-instance validation, cross-field semantics, clean-checkout/HEAD binding, generator digest and all context input byte/Git-blob bindings. This is a static metadata check only; it does not validate Dockerfile syntax, fetch a frontend, build an image or verify runtime behavior.
