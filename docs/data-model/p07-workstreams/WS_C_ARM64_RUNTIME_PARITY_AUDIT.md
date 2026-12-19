# WS-C ARM64 Runtime Parity Audit

**Document ID:** P07-WS-C-ARM64-RUNTIME-PARITY  
**Version:** 1.0.0  
**Status:** BASE IMAGE AND SYSTEM PACKAGE TECHNICALLY VERIFIED — OWNER RATIFICATION REQUIRED — DERIVED IMAGE NOT BUILT  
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

The package's transitive OS dependencies must be resolved from a fixed Debian snapshot and captured as a package closure before producing the derived runtime image. The package pin and checksum alone do not pin that dependency closure.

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

The owner ratification supersedes the earlier “owner ratification required” status for these two inputs. It does not approve the Debian snapshot or transitive package closure, derived runtime recipe/digest, runner/container/network topology, or numeric resource/operational limits.

The metadata-only audit remains the evidence for the exact pins. No image layers were pulled, no package installed, no derived image built, no containers or engines started, and no candidate data or benchmark run. Any image pull/build, package installation, provisioning or engine-backed validation requires separate explicit authorization.

Next: pin the Debian snapshot and capture the complete transitive OS package closure; then submit topology and resource/operational limits for owner decisions. Revision-007 remains FROZEN / UNCHANGED.
