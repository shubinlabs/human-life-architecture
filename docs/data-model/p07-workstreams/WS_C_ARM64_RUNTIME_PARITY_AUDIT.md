# WS-C ARM64 Runtime Parity Audit

**Document ID:** P07-WS-C-ARM64-RUNTIME-PARITY  
**Version:** 1.0.0  
**Status:** BASE IMAGE AND LIBPQ PINS OWNER-RATIFIED — DEBIAN ARM64 DEPENDENCY CLOSURE METADATA VERIFIED — DERIVED IMAGE NOT BUILT  
**Date:** 2026-12-20  
**Scope:** Disposable synthetic validation only; common adapter runtime for PG-FTS, OS-AUTH and HYBRID.

## 1. Decision target

Use one common, immutable ARM64 Python runtime base for all three candidate adapters. Candidate-specific differences remain in their database/search services and adapter configuration, not in Python or the PostgreSQL client system library.

The selected base profile is:

| Layer | Selected value | State |
|---|---|---|
| OCI source | Docker Official Image `library/python` | Verified source |
| Base tag | `3.13.18-slim-trixie` | Exact version tag |
| Base OS | Debian 13 (Trixie) | Derived from official tag |
| Python | `3.13.18` | Matches owner-approved runtime |
| Target platform | `linux/arm64/v8` | Matches owner-approved runner architecture |
| OCI index digest | `sha256:608ead88b4be5e5f73e861b3fc7cc07076c9565a907051140a252e4d7be36534` | Metadata verified |
| ARM64 child manifest digest | `sha256:fef1bf0551bb3484ded65b80d46c43ac63aad610c92c162baccf0350554ece72` | Metadata verified |
| Immutable base reference | `docker.io/library/python:3.13.18-slim-trixie@sha256:fef1bf0551bb3484ded65b80d46c43ac63aad610c92c162baccf0350554ece72` | Exact ARM64 child pin |

## 2. PostgreSQL client system library

| Field | Selected value |
|---|---|
| Debian package | `libpq5` |
| Version | `17.12-0+deb13u1` |
| Architecture | `arm64` |
| Package file | `libpq5_17.12-0+deb13u1_arm64.deb` |
| SHA-256 | `bd9032e803a1513fa85aea93e9b239cf4ecbebf9ec0f87b5ecd70448f9c1c3bb` |
| Package size | 228,808 bytes |
| Debian suite | Trixie |

This selects the PostgreSQL 17 client-library major line for the owner-approved PostgreSQL 17 disposable baseline. It replaces the earlier incidental runner observation of libpq 19.0; that runner value is not carried into the candidate runtime.

The complete mandatory ARM64 binary dependency closure is recorded in `WS_C_DEBIAN_ARM64_LIBPQ5_DEPENDENCY_CLOSURE_V1.md`, resolved from the signed Debian snapshot `20261219T084158Z`. The package pin, exact dependency versions, package sizes and SHA-256 values are now pinned together as metadata; no package archive was downloaded.

## 3. Shared Python dependency profile

The already owner-approved direct dependencies remain unchanged:

- `psycopg==3.3.10`
- `psycopg_pool==3.3.4`
- `opensearch-py==3.2.0`

The existing universal `uv.lock` remains authoritative for their resolved Python dependency graph. No additional Python direct dependency is introduced by this decision.

## 4. Verification evidence

Metadata-only audit workflow:

- Workflow: `.github/workflows/p07-wsc-arm64-runtime-manifest-audit.yml`
- Run: [50540014455](https://github.com/shubinlabs/human-life-architecture/actions/runs/50540014455)
- Source commit: `989334aca37c3ecc731e96627faa441f4cce982a`
- Job: `155945494207`
- Runner: `ubuntu-24.04-arm`, GitHub-hosted ARM64.

The final pinned workflow run completed SUCCESS with the expected index/child digest assertions and explicit Python config-version check enabled. Checks completed successfully:

1. Retrieved the official Python OCI index metadata and verified the index digest against the raw manifest bytes.
2. Resolved exactly one `linux/arm64/v8` child manifest.
3. Retrieved the child manifest by digest; both the registry `Docker-Content-Digest` header and local SHA-256 matched the selected child digest.
4. Retrieved only the small OCI config blob and verified `os=linux`, `architecture=arm64`.
5. Downloaded the Debian ARM64 `libpq5` package without installing it; SHA-256 matched the Debian package download page checksum.
6. Inspected package metadata without installing it; Package, Version and Architecture matched the declared values.

Sources:
- [Docker Official Python image tags](https://hub.docker.com/_/python/tags?name=3.13)
- [Docker Hub ARM64 child image metadata](https://hub.docker.com/layers/library/python/3.13.18-slim-trixie/images/sha256-fef1bf0551bb3484ded65b80d46c43ac63aad610c92c162baccf0350554ece72)
- [Debian Trixie ARM64 libpq5 package](https://packages.debian.org/trixie/arm64/libpq5)
- [Debian package download and SHA-256](https://packages.debian.org/trixie/arm64/libpq5/download)

## 5. Verification boundary and remaining work

This was a registry/package metadata audit only. It did **not** pull image layers, build or publish a runtime image, install the Debian package, create containers, start PostgreSQL/OpenSearch, contact candidate endpoints, load synthetic data or run a benchmark.

The final derived runtime image digest remains **UNKNOWN** until a separately authorized build is performed. Before that build, the following must be completed:

- Pin a Debian Trixie snapshot timestamp and capture the complete `libpq5` transitive package closure with exact versions and hashes.
- Define the final runtime image recipe, including non-root execution, CA certificates, timezone/locale policy, package cleanup and runtime health/import checks.
- Obtain owner ratification of the base image child digest and `libpq5` package pin.
- Only after separate authorization, build the common ARM64 runtime image and record its resulting immutable digest; no candidate engine needs to be started for this build.

No final candidate architecture is selected. No provisioning, image-layer pull, container creation, candidate loading, engine-backed validation or campaign start is authorized by this audit. Revision-007 remains FROZEN / UNCHANGED.


## 6. Owner ratification — common ARM64 runtime pins — 2026-12-20

The owner explicitly ratified both exact technical pins below for **disposable synthetic validation only**:

- Python base: `docker.io/library/python:3.13.18-slim-trixie@sha256:fef1bf0551bb3484ded65b80d46c43ac63aad610c92c162baccf0350554ece72`, platform `linux/arm64/v8`.
- PostgreSQL client library: Debian `libpq5=17.12-0+deb13u1`, architecture `arm64`, SHA-256 `bd9032e803a1513fa85aea93e9b239cf4ecbebf9ec0f87b5ecd70448f9c1c3bb`.

The owner ratification supersedes the earlier “owner ratification required” status for these two inputs. The Debian snapshot and mandatory transitive ARM64 package closure are separately metadata-verified in §7 and the closure record. This ratification does not approve the derived runtime recipe/digest, runner/container/network topology, or numeric resource/operational limits.

The metadata-only audit remains the evidence for the exact pins. No image layers were pulled, no package installed, no derived image built, no containers or engines started, and no candidate data or benchmark run. Any image pull/build, package installation, provisioning or engine-backed validation requires separate explicit authorization.

Next: pin the Debian snapshot and capture the complete transitive OS package closure; then submit topology and resource/operational limits for owner decisions. Revision-007 remains FROZEN / UNCHANGED.


## 7. Debian ARM64 dependency closure — verified — 2026-12-20

The owner-ratified `libpq5=17.12-0+deb13u1` package now has a complete mandatory binary dependency closure resolved from Debian snapshot `20261219T084158Z` across `trixie` and `trixie-security`, component `main`.

- 18 ARM64 packages including `libpq5`.
- Aggregate package archive size from signed index metadata: 7,740,800 bytes.
- Each package's exact version, architecture, filename, size and SHA-256 is recorded in `WS_C_DEBIAN_ARM64_LIBPQ5_DEPENDENCY_CLOSURE_V1.md`.
- APT used an empty installed-package status and `--no-install-recommends`; this is a conservative closure, not a claim that all 18 packages must be newly added to the Python base.
- Debian archive and security signing keys were verified by pinned SHA-256 and primary fingerprint. APT signature verification succeeded.
- Recommendations such as `ca-certificates` are explicitly excluded and listed separately.

Evidence workflow run [50574899857](https://github.com/shubinlabs/human-life-architecture/actions/runs/50574899857), source commit `5963846a94c2582c0d029123b5b4863cf60d3989`, job `156054968531`. Machine-readable artifact [17345306228](https://github.com/shubinlabs/human-life-architecture/actions/runs/50574899857/artifacts/17345306228), SHA-256 `a3ce06514483b6269ff0bbc7d5d2220a7753ee86c02c36d50302dcca89e5ac67`.

The metadata audit downloaded repository indexes and signing-key metadata only. No `.deb` payload was downloaded or installed. No image was pulled or built, no container or engine was started, and no candidate data or benchmark was run. The derived image recipe and final digest remain open; a build still requires separate authorization.


## 14. Common runtime recipe and hardening — documented design — 2026-12-20

The minimal runtime recipe, non-root/read-only hardening profile, smoke-check contract and CA trust-store comparison are documented in `WS_C_ARM64_RUNTIME_RECIPE_AND_HARDENING_V1.md`.

The existing 18-package `libpq5` closure remains unchanged and metadata-verified against snapshot `20261219T084158Z`. It was resolved with an empty installed-package status and `--no-install-recommends`; it must not be treated as an exact incremental install list for the pinned Python base. The base image's installed package inventory remains unknown because no image layers were pulled.

The Python lock already includes `certifi` transitively through the approved `opensearch-py==3.2.0` dependency graph. This is separate from Debian's system CA store. A separate signed-snapshot APT simulation has now metadata-verified the CA-enabled empty-status profile: 21 packages / 9,511,444 bytes versus 18 / 7,740,800 bytes without the OS CA package. The exact three-package delta is `ca-certificates=20250419+deb13u1`, `debconf=1.5.91`, and `openssl=3.5.10-1~deb13u1`; sizes, hashes and evidence are in `WS_C_DEBIAN_ARM64_CA_CERTIFICATES_OPTIONAL_CLOSURE_V1.md`. The Python base's installed package inventory remains unknown, so this is not yet the actual incremental install delta.

**Owner decision: APPROVED — Variant B.** The common ARM64 Python runtime includes metadata-pinned Debian `ca-certificates=20250419+deb13u1` from snapshot `20261219T084158Z`. The empty-status reference closure is 21 packages / 9,511,444 bytes, with a three-package delta of 1,770,644 bytes. Exact metadata is in `WS_C_DEBIAN_ARM64_CA_CERTIFICATES_OPTIONAL_CLOSURE_V1.md`. The base-aware incremental package delta remains UNKNOWN. The runtime hardening values in the recipe document are proposals and do not amend the approved client pool caps or resource ceilings.

The document deliberately marks the Dockerfile as a non-executable skeleton: exact base-aware APT delta and hash-verified Python installer/export remain unresolved. The optional CA package's empty-status snapshot closure is metadata-verified and Variant B is owner-approved; the base-aware delta remains unknown. No image pull/build, package download/install, provisioning, container or engine startup, candidate load, TLS endpoint test or benchmark was performed or authorized. The derived image digest remains UNKNOWN. Revision-007 remains FROZEN / UNCHANGED.


## 15. Owner decision — CA variant — 2026-12-20

Owner explicitly approved Variant B: include Debian `ca-certificates` in the common ARM64 Python runtime. This is a design/package-pin decision only; it does not authorize image pull/build, package download/install, provisioning, container/engine startup, candidate loading, endpoint tests or benchmarks. The base-aware incremental package delta remains UNKNOWN.


## Owner decision — common ARM64 runtime UID/GID — 2026-12-20

**APPROVED:** UID `10001`, GID `10001` (`10001:10001`) for the common ARM64 Python runtime shared by PG-FTS, OS-AUTH and HYBRID. This is a runtime identity decision only; it does not approve other proposed hardening settings or authorize image pull/build, package download/install, provisioning, container/engine startup, candidate loading, endpoint tests or benchmarks. Image build/install is explicitly NOT AUTHORIZED. Revision-007 remains FROZEN / UNCHANGED.


## Owner decision — common ARM64 container hardening baseline — 2026-12-20

**OWNER-APPROVED:** read-only root filesystem; drop all Linux capabilities; `no-new-privileges`; read-only secret mounts; private candidate network with no publicly exposed DB/search ports; and no general internet egress during measurement windows. This baseline applies to the common ARM64 Python runtime and its PG-FTS, OS-AUTH and HYBRID disposable synthetic-validation candidates.

The decision approves these configuration requirements only. It does not authorize provisioning, image pull/build, package download/install, container creation/startup, engine startup, candidate loading, endpoint tests or benchmarks. Image build/install remains explicitly NOT AUTHORIZED; provisioning and container launch are not authorized. Revision-007 remains FROZEN / UNCHANGED.
