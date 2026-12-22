# WS-C — RT-07A Inputs & RT-07B Build Procedure Evidence Package

**Document ID:** P07-WS-C-RT07-A-B-EVIDENCE  
**Version:** 0.2.6  
**Status:** B-01/B-02/B-03 STATIC SPECIFICATIONS COMPLETE — B-04 STATIC IMPLEMENTATION CLOSED / B-05 CONTRACT CLOSED — NOT BUILD-READY  
**Date:** 2026-12-22  
**Scope:** Evidence consolidation and static specification for the common `linux/arm64/v8` Python runtime used by PG-FTS, OS-AUTH and HYBRID. This package does not authorize or perform image pulls, image-layer downloads, package downloads/installation, image builds, provisioning, container creation/startup, engine startup, endpoint tests, candidate loads or benchmarks.

## 1. Decision boundary

This package covers only:

- **RT07-A — Build Inputs:** consolidate the approved and evidence-backed source, base, OS, Python and hardening inputs, including explicit unknowns.
- **RT07-B — Build Procedure:** specify the deterministic build sequence and identify the exact installer/install-command evidence still needed before the recipe can be declared build-ready.

It does not close RT-07. It does not create a Dockerfile, execute a build, pull or inspect image layers, install packages, or claim that the final runtime image exists. RT07-C (build receipt) and RT07-D (runtime verification) remain future separately authorized work.

## 2. Baseline and authoritative references

The canonical recipe is `WS_C_ARM64_RUNTIME_RECIPE_AND_HARDENING_V1.md` v0.1.5. The B-01, B-02 and B-03 static specifications are maintained as separate versioned documents. The B-01 static contract is `WS_C_B01_PYTHON_ENVIRONMENT_STATIC_SPEC_V1.md` v1.0.0. This package supplements its unresolved build-input/procedure boundary; it does not silently replace or approve the recipe skeleton.

| Input | Current value | Evidence / disposition |
|---|---|---|
| Target platform | `linux/arm64/v8` | Owner-ratified disposable synthetic-validation target |
| Base image | `docker.io/library/python:3.13.18-slim-trixie@sha256:fef1bf0551bb3484ded65b80d46c43ac63aad610c92c162baccf0350554ece72` | Owner-ratified immutable ARM64 child manifest |
| OCI index | `sha256:608ead88b4be5e5f73e861b3fc7cc07076c9565a907051140a252e4d7be36534` | Previously metadata-verified; child digest is the build input |
| OS | Debian 13 Trixie | Bound to the pinned base |
| Debian snapshot | `20261219T084158Z`, suites `trixie` and `trixie-security`, component `main` | Signed metadata audit; historical Valid-Until handling must not disable signature verification |
| libpq | `libpq5=17.12-0+deb13u1`, `arm64` | Owner-ratified; package SHA-256 `bd9032e803a1513fa85aea93e9b239cf4ecbebf9ec0f87b5ecd70448f9c1c3bb` |
| Base-aware libpq plan | 10 new packages; 0 upgrades; 0 removals; 0 not-upgraded | RT-02 exact-base simulation; metadata only, no package payload download/install |
| System CA | `ca-certificates=20250419+deb13u1:all` | Owner-approved Variant B; RT-03 confirmed already installed in pinned base; zero incremental CA actions |
| Python | `3.13.18` | Owner-ratified |
| Direct Python dependencies | `psycopg==3.3.10`, `psycopg_pool==3.3.4`, `opensearch-py==3.2.0` | Owner-approved exact pins in `pyproject.toml` |
| Python lock | `uv.lock` | Repository source of truth; RT-04 recorded SHA-256 `78d6aba1753e0c98ed73c2b697579ae85571776adbb9ffdc5763f13951e713e4` |
| Python installer | `uv==0.10.0`, asset `uv-aarch64-unknown-linux-gnu.tar.gz` (`aarch64-unknown-linux-gnu`) | Recovered from the exact successful RT-04 workflow source at commit `fa7fec2dfd536ef2258c1ffbf823beac5dec7397` and run [50893781397](https://github.com/shubinlabs/human-life-architecture/actions/runs/50893781397). Asset URL: `https://github.com/astral-sh/uv/releases/download/0.10.0/uv-aarch64-unknown-linux-gnu.tar.gz`; archive SHA-256: `c300afd5f2d31df039fe6a26a2d68a76b62832098c272a43e1e74ab9efd4fbd7`. Sidecar URL: same path plus `.sha256`; sidecar SHA-256: `e3aa959ca48bcc3da3ee44646f73dc10cb30558d266e55e302f88f742ac43072`. Workflow verifies the sidecar digest and then checks the archive against the sidecar's digest before execution. This closes the documentary asset-identity gap; it does not mean the installer is part of the final image. |
| Runtime identity | UID/GID `10001:10001` | Owner-approved |
| Runtime hardening | Read-only root filesystem; drop all capabilities; `no-new-privileges`; read-only secret mounts; private network; no public DB/search ports; no general egress during measurement | Owner-approved configuration baseline; implementation not yet verified |

Authoritative evidence records:

- `WS_C_ARM64_RUNTIME_RECIPE_AND_HARDENING_V1.md`
- `WS_C_ARM64_RUNTIME_PARITY_AUDIT.md`
- `WS_C_DEBIAN_ARM64_LIBPQ5_DEPENDENCY_CLOSURE_V1.md`
- `WS_C_DEBIAN_ARM64_CA_CERTIFICATES_OPTIONAL_CLOSURE_V1.md`
- `WS_C_RT01_BASE_IMAGE_PACKAGE_INVENTORY_EVIDENCE_V1.md` (historical SBOM assessment)
- `evidence/WS_C_RT01_PINNED_ARM64_DPKG_INVENTORY_V1.json` (accepted digest-bound 87-record installed inventory; RT-01 CLOSED)
- `evidence/WS_C_RT02_BASE_AWARE_LIBPQ5_APT_SIMULATION_V1.json` (source SHA-256 `6eb8be254dd72b1125a80be41769684054f3a5e1dc79323cccac70bc36320132`)
- `evidence/P07_RT02_BASE_AWARE_PACKAGE_MANIFEST_V1.json` (deterministic 10-package recipe input; exact-byte SHA-256 `968bd95d00cde88285f387574d24f83fddf6b9424413160397467e3ca74d1c09`; checksum sidecar `.json.sha256`)
- `scripts/p07/generate_rt02_package_manifest.py` (standard-library-only deterministic generator and `--check` verifier)
- `.github/workflows/p07-rt02-package-manifest.yml` (offline deterministic regeneration/hash CI)
- `WS_C_RT03_CA_BASE_AWARE_SIMULATION_V1.md`
- `WS_C_RT04_INSTALLER_EXPORT_EVIDENCE_V1.md`
- `WS_C_ARM64_DEPENDENCY_AUDIT.md`
- `pyproject.toml` and `uv.lock`

## 3. RT07-A — Input manifest and closure rules

### 3.1 Source identity

The future build receipt must bind the exact HLA source commit and the hashes of at least:

- runtime recipe and any eventual Dockerfile;
- `pyproject.toml`;
- `uv.lock`;
- Debian package manifest and snapshot key metadata;
- installer binary and installer verification metadata;
- build scripts and build configuration.

No branch name, mutable tag or floating package version may substitute for a commit or content digest in the receipt.

### 3.2 Debian input rules

1. Use only the pinned Debian snapshot timestamp and suites listed above.
2. Preserve APT Release signature verification and validate the approved archive-key fingerprints and SHA-256 values before trusting repository metadata.
3. Use the exact base-aware RT-02 package delta, not the 18-package empty-status reference closure as an install list.
4. Do not request installation of the CA package again: RT-03 established that the approved exact package is already present in the pinned base.
5. Do not run upgrades, use live mirrors, resolve unpinned versions, or include recommendations implicitly.
6. **A-02 CLOSED:** the RT-02 evidence is now bound to the exact deterministic package manifest consumed as the recipe input. The manifest is generated from the immutable RT-02 JSON and pins its SHA-256; the manifest's own exact-byte SHA-256 is `968bd95d00cde88285f387574d24f83fddf6b9424413160397467e3ca74d1c09`. The recipe must continue to assert the simulation's zero-upgrade/zero-remove/zero-not-upgraded constraints. The manifest is evidence/input metadata only; it does not download or install packages.

### 3.3 Python input rules

1. `uv.lock` is the sole resolution source; no resolver update is permitted during the eventual build.
2. The direct dependency set is limited to the three owner-approved pins in §2.
3. The accepted RT-04 export is metadata evidence: two exports were byte-identical; 15 package/version pairs and 80 hash references matched `uv.lock`; the export SHA-256 was `d7ae962551c4391e2627c8bda7c2e4e4900d3ac7104cf15bdbf6e00743c62078`.
4. RT-04 did not install project dependencies and did not exercise the existing pip-based installation path. It must not be described as proof of a working final-image installation.
5. The separate ARM64 dependency audit did successfully execute `uv sync --locked --no-install-project --no-build` on a hosted ARM64 runner and verified all three direct distribution versions. This is useful command-level evidence, but it is not an installation test inside the pinned Python base image.
6. No additional direct dependency, source build, compiler toolchain or runtime package may be introduced without a separately documented owner decision.

### 3.4 Installer provenance — documentary gap closed

The accepted RT-04 narrative omitted the exact installer asset fields, but the immutable source of its successful workflow supplies them. The workflow at commit [`fa7fec2dfd536ef2258c1ffbf823beac5dec7397`](https://github.com/shubinlabs/human-life-architecture/blob/fa7fec2dfd536ef2258c1ffbf823beac5dec7397/.github/workflows/p07-rt04-metadata-only-arm64-export.yml) and successful run [50893781397](https://github.com/shubinlabs/human-life-architecture/actions/runs/50893781397) records and enforces:

- Release asset: `https://github.com/astral-sh/uv/releases/download/0.10.0/uv-aarch64-unknown-linux-gnu.tar.gz`;
- platform target: `aarch64-unknown-linux-gnu`;
- archive SHA-256: `c300afd5f2d31df039fe6a26a2d68a76b62832098c272a43e1e74ab9efd4fbd7`;
- checksum sidecar: the same release URL with `.sha256` appended;
- sidecar SHA-256: `e3aa959ca48bcc3da3ee44646f73dc10cb30558d266e55e302f88f742ac43072`;
- verification order: verify the downloaded sidecar against its pinned SHA-256, then verify the archive against the digest declared by that sidecar, then execute and assert `uv 0.10.0`.

**A-01 is CLOSED as a documentary/provenance-input gap.** The successful workflow source provides immutable URL, asset name, target and both checksum values. This does not claim that the archive is embedded in the RT-04 artifact or final image, nor does it authorize a new download or build. The eventual build must repeat the pinned verification against the exact bytes it consumes and record the observed digest in its receipt.

## 4. RT07-B — Deterministic build procedure specification

The following is a procedure contract, not an executable script or Dockerfile. Every step must be implemented and statically reviewed before a build is authorized.

### B1 — Establish immutable build context

- Check out the exact source commit.
- Verify all input hashes against the RT07-A manifest.
- Reject dirty/untracked inputs and mutable base references.
- Set and assert target platform `linux/arm64/v8`.

**Acceptance:** build context identity is machine-readable and reproducible.

### B2 — Establish pinned OS package sources

- Configure only the two fixed Debian snapshot suites.
- Verify archive-key fingerprints and hashes.
- Require signed Release metadata.
- Verify `evidence/P07_RT02_BASE_AWARE_PACKAGE_MANIFEST_V1.json.sha256` and the source-evidence SHA-256 recorded inside the manifest.
- Consume the exact 10-package list from `evidence/P07_RT02_BASE_AWARE_PACKAGE_MANIFEST_V1.json`; do not reconstruct it from the 18-package empty-status closure.
- Assert no upgrades, removals or not-upgraded packages.
- Avoid downloading or installing any package during this documentation phase.

**Acceptance:** the proposed recipe's package inputs exactly match the base-aware evidence and cannot silently drift.

### B3 — Establish the Python installer

- Use only the recovered and hash-verified ARM64 `uv==0.10.0` artifact.
- Do not install the resolver from an unpinned live package index in the final image build.
- Keep `uv` in the build stage only; it must not become an application runtime dependency.
- Record the installer artifact digest and provenance in the build manifest.

**Acceptance:** exact installer bytes and provenance are known before a Dockerfile is build-ready.

### B4 — Install the locked Python environment

The candidate command supported by the existing ARM64 dependency audit is:

```sh
uv sync --locked --no-install-project --no-build
```

The future recipe must explicitly decide and document:

- whether this command runs in a dedicated build stage or directly in the final stage;
- the exact `UV_PROJECT_ENVIRONMENT` / virtual-environment path and how the runtime process resolves it;
- how the lock and project metadata are copied into the build context;
- how the environment is transferred to the final stage without copying build tools/caches;
- how the final runtime `PATH` and entrypoint select the intended interpreter;
- how hashes and binary-only policy are enforced for every installed distribution.

No source distribution fallback is allowed. If a locked dependency lacks a compatible ARM64 wheel, the build must fail rather than silently compile from source.

**Acceptance:** a static trace from lockfile to installed environment and final runtime interpreter exists. The command's prior runner success alone does not satisfy this criterion.

### B5 — Final-stage hardening

The eventual final stage must implement the owner-approved controls without adding unapproved runtime assumptions:

- UID/GID `10001:10001`;
- read-only root filesystem at runtime;
- no Linux capabilities;
- `no-new-privileges`;
- private network and no public database/search ports;
- read-only secret mounts;
- no general internet egress during measurement windows;
- no credentials, package caches, installer, compiler toolchain or temporary audit data in the final image.

The recipe must distinguish image-build-time permissions from runtime container security settings; a Dockerfile alone cannot enforce every runtime control.

**Acceptance:** each control has an explicit implementation location and a future verification method. Resource ceilings must remain UNKNOWN until separately approved.

### B6 — Build receipt interface (future RT07-C)

The build process, when separately authorized, must emit a single receipt linking:

- source commit and all input hashes;
- base index and ARM64 child digests;
- Debian snapshot, signing-key identity and exact installed package inventory;
- installer digest and Python lock/export hashes;
- builder identity, build command and target platform;
- final OCI index and ARM64 image digest;
- SBOM and provenance attestations;
- hashes of logs and evidence artifacts.

This section defines required fields only. No build receipt is claimed to exist.

## 5. Pre-build blockers and disposition

| ID | Blocker | Required resolution | Current state |
|---|---|---|---|
| A-01 | Exact `uv` ARM64 asset URL/name/SHA-256 absent from accepted RT-04 narrative | Immutable successful RT-04 workflow source and run now provide asset URL/name/platform, archive SHA-256, sidecar URL/SHA-256 and verification sequence | CLOSED — documentary provenance recovered |
| A-02 | RT-02 machine-readable package list must be bound to the final recipe input file | Deterministic manifest generated from RT-02 source; source and manifest SHA-256 pinned; generator `--check` plus checksum and regeneration CI | CLOSED — MANIFEST BOUND AND HASHED |
| B-01 | Final environment path and stage-transfer semantics | Static contract v1.0.0 fixes `/opt/venv`, same-digest stage transfer, interpreter, runtime PATH and interpreter entrypoint; see `WS_C_B01_PYTHON_ENVIRONMENT_STATIC_SPEC_V1.md` | **CLOSED — STATIC SPECIFICATION ONLY**; implementation/runtime verification pending |
| B-02 | Exact locked wheel-only installation invocation and hash/fail-closed policy | Static specification v1.0.0 fixes the uv 0.10.0 invocation, wheel-only/no-cache policy, lock/hash handling and ARM64 wheel coverage; see `WS_C_B02_LOCKED_WHEEL_INSTALL_STATIC_SPEC_V1.md` | **CLOSED — STATIC SPECIFICATION ONLY**; exact final invocation not executed |
| B-03 | Final image package cleanup and build-stage separation | Static specification v1.0.0 fixes the exact RT-02 package delta, one-RUN APT transaction/cleanup, temporary trust/source handling and builder/final-stage exclusions; see `WS_C_B03_APT_LAYER_CLEANUP_AND_STAGE_EXCLUSIONS_STATIC_SPEC_V1.md` | **CLOSED — STATIC SPECIFICATION ONLY**; Dockerfile implementation/layer verification pending |
| B-04 | Build command/Dockerfile remains a non-executable skeleton | Produce and statically review an executable recipe only after A/B blockers are closed | OPEN |
| B-05 | No exact build-context manifest/receipt schema is implemented | Define schema and deterministic hash coverage | OPEN |

### 5.1 B-01 through B-05 re-audit after A-02 closure — 2026-12-22

A-02 closes only the identity and deterministic derivation of the OS package input list. It does not implement the Python environment or image recipe. The remaining B-items were rechecked against the canonical runtime recipe v0.1.1, this package's procedure contract, the RT-04 export evidence and the ARM64 dependency-audit record:

| ID | Re-audit finding | Evidence observed | Disposition |
|---|---|---|---|
| B-01 | No explicit final virtual-environment location, stage ownership/transfer contract, runtime interpreter path or entrypoint exists. `WORKDIR /app` alone does not define these. | Canonical recipe remains a non-executable skeleton; RT-04 is export metadata, not an installed environment. | **OPEN** — specify exact environment path, build/final-stage transfer and runtime PATH/entrypoint. |
| B-02 | `uv sync --locked --no-install-project --no-build` is a tested ARM64 candidate command, and `--no-build` is the intended fail-closed guard against source builds. However, the exact final invocation, locked wheel/hash behavior and final-stage interpreter path have not been validated together. | ARM64 dependency audit command-level evidence; RT-04 did not install project dependencies or test the final image path. | **OPEN** — define exact command and prove wheel-only/hash enforcement; missing compatible wheel must fail, never fall back to source compilation. |
| B-03 | Cleanup and build/runtime separation are policy requirements only; no Dockerfile layer exists to prove same-layer APT cleanup or exclusion of installer, caches and build tools from the final stage. | Canonical recipe cleanup rule and RT07-B B5 contract; no executable image recipe. | **OPEN** — implement and statically inspect same-layer cleanup and final-stage exclusions. |
| B-04 | There is still no executable Dockerfile/build script to review. | Canonical recipe explicitly labels its Dockerfile block as a non-executable skeleton. | **OPEN** — only after A/B input and procedure contracts are stable, create and statically review the executable recipe. |
| B-05 | The new A-02 manifest covers only the 10-package RT-02 OS delta. It is not a complete build-context manifest or build-receipt schema. | RT07-B B1/B6 are contract descriptions; no full schema or deterministic build-context hash set exists. | **OPEN** — define versioned schema covering source, base, OS, lock, installer, scripts, builder and future output/attestation references. |

**No B-item is closed by A-02.** This re-audit is documentary/static only; no image, package, container or provisioning operation was performed.

**Readiness decision (technical review 2026-12-22, A-02 closure update):** RT07-A is **CLOSED within its bounded input-consolidation scope**: A-01 is CLOSED from immutable RT-04 workflow evidence; A-02 is CLOSED by the deterministic RT-02 package manifest, source/manifest SHA-256 binding and offline regeneration/hash workflow. RT07-B remains SPECIFIED AT CONTRACT LEVEL / NOT IMPLEMENTED: environment path and stage transfer, exact fail-closed binary-only install invocation, same-layer cleanup/final-stage exclusion, executable Dockerfile and build-context manifest/receipt schema remain unresolved (B-01 through B-05). RT-01 is CLOSED within its accepted bounded scope by the digest-bound 87-record inventory JSON (87 installed records: 74 arm64, 13 all; artifact #17481295994). **Conclusion: the runtime recipe is NOT BUILD-READY.**

### 5.2 B-01 static specification completion — 2026-12-22

The B-01 contract has now been specified in `WS_C_B01_PYTHON_ENVIRONMENT_STATIC_SPEC_V1.md` v1.0.0 and incorporated into the canonical runtime recipe v0.1.3.

| B-01 acceptance item | Static disposition |
|---|---|
| Absolute virtual-environment path | `/opt/venv` — defined |
| Base interpreter | `/usr/local/bin/python3.13`, Python `3.13.18` — defined |
| Builder/final-stage compatibility | Same exact pinned ARM64 base digest and platform — defined |
| Stage transfer | `/opt/venv` to identical `/opt/venv`, no relocation/recreation — defined |
| Runtime interpreter | `/opt/venv/bin/python` — defined |
| Runtime environment | `VIRTUAL_ENV=/opt/venv`; `PATH=/opt/venv/bin:/usr/local/bin:/usr/bin:/bin` — defined |
| Entrypoint | Exec-form interpreter entrypoint — defined |
| Candidate application command | Explicitly delegated to the owning candidate runtime profile; not guessed |
| Build-only material | Installer, caches, exports and toolchains excluded from final-stage transfer — defined |
| Runtime permissions | UID/GID `10001:10001` requires read/execute, not venv write access — defined |

**Disposition: B-01 CLOSED — STATIC SPECIFICATION COMPLETE.** This does not claim Dockerfile implementation, copied-environment integrity, or runtime behavior. Those require later static implementation review and, only after separate authorization, runtime verification.

B-02, B-03, B-04 and B-05 remain OPEN. The overall runtime recipe remains **NOT BUILD-READY**. No B-02 work was started in this update; the next task is a separate B-01 completeness review before B-02 begins.

### 5.3 B-02 static locked-wheel installation specification — 2026-12-22

B-02 is now specified in `WS_C_B02_LOCKED_WHEEL_INSTALL_STATIC_SPEC_V1.md` v1.0.0 and incorporated into canonical runtime recipe v0.1.4.

**Exact intended builder-stage command (not executed):**

```sh
UV_PROJECT_ENVIRONMENT=/opt/venv \
uv sync \
  --locked \
  --no-install-project \
  --no-build \
  --no-cache \
  --python /usr/local/bin/python3.13
```

Static lock inspection at Git blob `1b63a253ddbbc5ada48d243705252faf46bc22ab` established:
- 16 lock records: 15 third-party registry packages and one virtual project record excluded by `--no-install-project`;
- 67 wheel artifact records, all with SHA-256 hashes;
- all 15 third-party packages have at least one Linux ARM64 / CPython 3.13-compatible wheel;
- platform-specific ARM64 wheels exist for `charset-normalizer==3.5.3`, `grpcio==1.86.1` and `protobuf==7.37.1`; the other 12 have compatible universal wheels.

The uv 0.10.0 ARM64 dependency audit previously executed the core `uv sync --locked --no-install-project --no-build` command successfully on Python 3.13.18. This does not validate the exact final command, `/opt/venv` path, pinned base or multi-stage transfer. Astral documents `--no-build` as equivalent to `--only-binary :all:`; source builds fail when required, while the current project is excluded from installation and the lock contains no local/editable third-party dependencies. `--no-cache` prevents persistent cached wheels from bypassing the wheel-only source policy. Hash verification remains enabled and no hash-bypass setting is permitted.

**Disposition: B-02 CLOSED — STATIC SPECIFICATION COMPLETE.** No installation or package download was performed. B-03, B-04 and B-05 remain OPEN; runtime recipe remains **NOT BUILD-READY**. No B-03 work was started in this update.

### 5.4 B-03 APT layer cleanup and stage exclusions — 2026-12-22

B-03 is specified in `WS_C_B03_APT_LAYER_CLEANUP_AND_STAGE_EXCLUSIONS_STATIC_SPEC_V1.md` v1.0.0 and incorporated into canonical runtime recipe v0.1.5.

**Runtime package set:** the exact ten RT-02 base-aware ARM64 package/version pairs are fixed in the specification and bound to manifest `P07_RT02_BASE_AWARE_PACKAGE_MANIFEST_V1.json` (source SHA-256 `6eb8be254dd72b1125a80be41769684054f3a5e1dc79323cccac70bc36320132`; manifest SHA-256 `968bd95d00cde88285f387574d24f83fddf6b9424413160397467e3ca74d1c09`). Expected delta: 10 packages, 1,070,980 bytes from signed metadata, zero upgrades, zero removals and zero not-upgraded packages. The approved CA package is already in the pinned base (RT-03: zero incremental CA actions); it is not part of the install list.

**Same-layer contract:** APT snapshot source configuration, signed `apt-get update`, exact pinned install with `--no-install-recommends`, `apt-get clean`, deletion of `/var/lib/apt/lists/*` and `/var/cache/apt/archives/*`, and removal of temporary source/configuration files must all occur in one final-stage Dockerfile `RUN` instruction. Only the approved signed snapshot suites are allowed; no live mirror, recommendations, upgrades or unpinned packages. Signature validation remains enabled.

**Stage boundary:** `uv`, its installer/checksum material, caches, temporary package/wheel archives, fetch/verification utilities and any future justified build-only tools remain in the builder stage or ephemeral mounts. The final stage receives only runtime OS libraries, the B-01 `/opt/venv`, and separately enumerated application/runtime inputs. Preserve dpkg state, runtime libraries, the system CA bundle and base-managed trust files; remove only transient recipe-specific APT state and exclude build-only materials.

**Disposition: B-03 CLOSED — STATIC SPECIFICATION COMPLETE.** No Dockerfile was created and no image layer was built or inspected. B-04 and B-05 remain OPEN; runtime recipe remains **NOT BUILD-READY**. No package archive or repository index was downloaded, and no package was installed in this task.

## 6. Explicit non-actions and authorization gates

During preparation of this document:

- no base image was pulled;
- no image layers were downloaded or inspected;
- no Debian package archive was downloaded;
- no package was installed;
- no Docker/OCI image was built;
- no container or engine was created or started;
- no provisioning, endpoint test, candidate load or benchmark was performed.

RT07-C image build and RT07-D runtime verification each require separate explicit owner authorization. This document is not such authorization. No future action may infer permission from this evidence package or from the prior approval of base/dependency pins.

Revision-007 remains **FROZEN / UNCHANGED**. Global Stage 3 remains In Progress. R-10 remains OPEN, R-16 PARTIAL, R-17 OPEN; P07-G04 OPEN and P07-G10 NOT PASSED unless a later canonical evidence update explicitly changes those statuses.


### 5.5 B-04 executable recipe static implementation — 2026-12-22

B-04 static design review is recorded in `WS_C_B04_EXECUTABLE_RECIPE_STATIC_SPEC_V1.md` v0.1.0.

The implementation decisions now bind the future two-stage ARM64 recipe to the exact B-01 base digest, B-02 uv 0.10.0 archive/sidecar hashes and locked wheel-only command, and B-03's two ephemeral Debian key inputs, signed historical snapshot, ten-package manifest and same-layer cleanup. The exact key identities are:
- archive key fingerprint `04B54C3CDCA79751B16BC6B5225629DF75B188BD`, SHA-256 `6f1d277429dd7ffedcc6f8688a7ad9a458859b1139ffa026d1eeaadcbffb0da7`;
- security key fingerprint `5E04A1E3223A19A20706E20F9904613D4CCE68C6`, SHA-256 `844c07d242db37f283afab9d5531270a0550841e90f9f1a9c3bd599722b808b7`.

B-04 remains **PARTIAL**. No executable Dockerfile has been accepted. Remaining static blockers are an immutable BuildKit frontend digest, explicit solver-plan drift assertion, the final allow-listed context, candidate-specific exec-form application arguments, and build-secret source custody. This is a technical readiness boundary, not a second-reviewer requirement. No Dockerfile parser, BuildKit or image operation was invoked.

### 5.6 B-05 build-context manifest and receipt schemas — 2026-12-22

B-05 contract v1.0.0 is recorded in `WS_C_B05_BUILD_CONTEXT_AND_RECEIPT_SCHEMA_V1.md`. Two Draft 2020-12 JSON Schema documents are committed:
- `schemas/p07-wsc-build-context-manifest.schema.json`;
- `schemas/p07-wsc-build-receipt.schema.json`.

The manifest contract binds clean source commit, platform/base digests, Dockerfile/frontend and ignore-file hashes, all admitted file SHA-256 + Git blob identities, immutable external installer inputs, and non-secret identities/digests for ephemeral key mounts. The receipt contract binds the manifest, builder/frontend, exact base and target, actual Debian/Python inventories, OCI digests, SBOM/provenance and evidence hashes. Secret bytes are explicitly excluded.

A dedicated CI workflow `.github/workflows/p07-b04-b05-static.yml` parses both schemas and checks their core contract invariants. This validation is a JSON parse and schema-contract sanity check, not full JSON Schema meta-schema validation or validation of a future manifest/receipt instance.

**Disposition:** B-05 CLOSED at schema/policy level only, pending exact-head CI success. No manifest instance, image, or build receipt exists. B-04 remains PARTIAL; runtime recipe remains **NOT BUILD-READY**. No download, installation, build, provisioning or runtime operation was performed.


### 5.7 B-04 static implementation — 2026-12-22

B-04 v0.2.0 is CLOSED at static implementation level. The repository now contains:
- `Dockerfile` with pinned ARM64 base digest, immutable Dockerfile frontend index digest `sha256:a57df69d0ea827fb7266491f2813635de6f17269be881f696fbfdf2d83dda33e`, uv 0.10.0 archive/sidecar checksum inputs, locked wheel-only sync, and a single final-stage APT transaction.
- `Dockerfile.dockerignore` default-deny context allow-list.
- `scripts/p07/assert_rt02_apt_plan.py` fail-closed guard for source/manifest/key hashes and exact ten-package APT simulation result.
- `tests/p07/test_assert_rt02_apt_plan.py` synthetic APT output tests.
- `scripts/p07/generate_wsc_build_context_manifest.py` deterministic exact-commit B-05 manifest generator.

The common image is a dependency runtime, not a candidate service. It uses the Python interpreter entrypoint without a baked CMD; candidate module arguments remain in candidate launch profiles. Debian signing keys are supplied only as external ephemeral read-only BuildKit secrets. Their machine-specific source paths and bytes are not committed.

### 5.8 Repeat build-readiness review

Static gates B-01 through B-04: PASS. B-05 schema/policy: PASS. The static CI workflow generates a build-context manifest JSON artifact and checksum sidecar bound to the exact clean source commit and allow-listed file bytes.

Overall status remains **NOT BUILD-READY / BUILD NOT AUTHORIZED** pending external Debian key files and builder identity/version; Dockerfile frontend/parser validation has not been run. No image/frontend pull, package-index/archive download, installer download, APT/uv execution, package installation, image build, provisioning, container startup, endpoint test, candidate load or benchmark has occurred. CI is static only and does not expand the authorization boundary. Revision-007 remains FROZEN / UNCHANGED.
