# WS-C — B-04 Executable Recipe Static Implementation

**Document ID:** P07-WS-C-B04-RECIPE-STATIC-IMPLEMENTATION  
**Version:** 0.1.0  
**Status:** STATIC DESIGN REVIEW COMPLETE — EXECUTABLE DOCKERFILE NOT ACCEPTED — BUILD NOT AUTHORIZED  
**Date:** 2026-12-22

## 1. Boundary

B-04 is the implementation handoff between the closed B-01/B-02/B-03 contracts and a future authorized image build. This document fixes the source-level implementation decisions and records the remaining hard stops. It does not create or execute a Dockerfile, invoke a Dockerfile frontend, pull an image, download installer/index/archive bytes, install packages, build an image, provision infrastructure, start a container, or run runtime tests.

## 2. Immutable stage contract

| Item | Required implementation |
|---|---|
| Target | `linux/arm64/v8` |
| Builder base | `docker.io/library/python:3.13.18-slim-trixie@sha256:fef1bf0551bb3484ded65b80d46c43ac63aad610c92c162baccf0350554ece72` |
| Runtime base | Same exact child digest as builder |
| Builder output | `/opt/venv` only |
| Runtime interpreter | `/opt/venv/bin/python` |
| Runtime PATH | `/opt/venv/bin:/usr/local/bin:/usr/bin:/bin` |
| Runtime identity | `10001:10001` |
| Entrypoint baseline | `["/opt/venv/bin/python"]`; candidate profile supplies exec-form arguments |

The builder stage owns the pinned uv installer and all temporary installation material. The final stage must not receive uv, installer bytes, wheel caches, APT caches, temporary exports, toolchains, credentials, build logs, or builder home directories.

## 3. Installer and Python dependency implementation

The future builder must retrieve only the RT-04-pinned ARM64 uv 0.10.0 asset:

- Asset URL: `https://github.com/astral-sh/uv/releases/download/0.10.0/uv-aarch64-unknown-linux-gnu.tar.gz`
- Archive SHA-256: `c300afd5f2d31df039fe6a26a2d68a76b62832098c272a43e1e74ab9efd4fbd7`
- Sidecar URL: the same URL with `.sha256` appended.
- Sidecar SHA-256: `e3aa959ca48bcc3da3ee44646f73dc10cb30558d266e55e302f88f742ac43072`

Verification order is mandatory: sidecar digest, sidecar-declared archive digest, archive digest, then executable version assertion. The archive is not trusted merely because the URL is versioned.

The install command is exactly:

```sh
UV_PROJECT_ENVIRONMENT=/opt/venv uv sync --locked --no-install-project --no-build --no-cache --python /usr/local/bin/python3.13
```

It runs from the directory containing the committed `pyproject.toml` and `uv.lock`. No pip fallback, lock refresh, source build, editable dependency, or compiler workaround is permitted.

## 4. APT implementation decisions

The final stage must receive the two audited Debian archive public-key files as ephemeral, read-only build secrets, not as COPY inputs. The secret IDs and required SHA-256 values are:

| Secret ID | Primary fingerprint | SHA-256 |
|---|---|---|
| `debian_archive_key` | `04B54C3CDCA79751B16BC6B5225629DF75B188BD` | `6f1d277429dd7ffedcc6f8688a7ad9a458859b1139ffa026d1eeaadcbffb0da7` |
| `debian_security_key` | `5E04A1E3223A19A20706E20F9904613D4CCE68C6` | `844c07d242db37f283afab9d5531270a0550841e90f9f1a9c3bd599722b808b7` |

The exact file hashes bind the approved key bytes/fingerprints; APT must still verify signed Release/InRelease metadata. Only the historical snapshot freshness check may be disabled. Configure only:

- `https://snapshot.debian.org/archive/debian/20261219T084158Z/` — `trixie main`
- `https://snapshot.debian.org/archive/debian-security/20261219T084158Z/` — `trixie-security main`

The final-stage APT operation must be one RUN/layer: validate keys and RT-02 source/manifest hashes; configure only those sources; update; install the exact ten version-pinned ARM64 packages with `--no-install-recommends`; clean; remove APT lists, archive cache and temporary source/configuration. Preserve dpkg state, runtime libraries, CA trust and base-managed keyrings.

The package list is bound to RT-02 source SHA-256 `6eb8be254dd72b1125a80be41769684054f3a5e1dc79323cccac70bc36320132` and package-manifest SHA-256 `968bd95d00cde88285f387574d24f83fddf6b9424413160397467e3ca74d1c09`. The approved CA package is already present in the base and is not reinstalled.

## 5. Static blockers preventing an executable Dockerfile from being accepted

1. **Dockerfile frontend digest:** a BuildKit frontend is required for ephemeral secret mounts. No immutable frontend digest has yet been accepted and recorded. A mutable syntax tag is not an acceptable substitute.
2. **Solver-plan assertion:** the eventual implementation must capture a simulation and fail unless it resolves exactly the ten manifest packages, with zero upgrades, removals and not-upgraded packages. A version-pinned install line alone does not prove the solver plan.
3. **Build-context allow-list:** the final allow-list and deterministic file-hash manifest must be produced and reviewed under B-05 before the recipe is accepted.
4. **Candidate command:** the common dependency project has no service module/console entrypoint. The owning PG-FTS, OS-AUTH or HYBRID profile must supply its application arguments in exec form; none is inferred here.
5. **Secret custody:** the separately authorized build operator must identify the exact read-only secret file sources and record their digests without serializing secret bytes.

These are real readiness gates, not independent-reviewer requirements. They can be closed by documentary evidence and owner decisions; none requires a second reviewer.

## 6. Static disposition

B-04 is **PARTIAL**: stage topology, installer provenance, locked install invocation, APT trust inputs, package pins, cleanup location and final-stage boundary are fixed. An executable Dockerfile is intentionally not accepted while the frontend digest, solver assertion and B-05 context allow-list remain unresolved.

This is not Dockerfile parser validation, a build, image-layer inspection, or runtime evidence. Runtime recipe remains **NOT BUILD-READY**.

## 7. Authorization

No image pull, image-layer download, package-index/archive download, package installation, image build, provisioning, container/engine startup, endpoint test, candidate load or benchmark is performed or authorized. Revision-007 remains FROZEN / UNCHANGED.
