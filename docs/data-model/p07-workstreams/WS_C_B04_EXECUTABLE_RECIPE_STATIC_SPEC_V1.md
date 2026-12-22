# WS-C — B-04 Executable Recipe Static Implementation

**Document ID:** P07-WS-C-B04-RECIPE-STATIC-IMPLEMENTATION  
**Version:** 0.3.0  
**Status:** STATIC IMPLEMENTATION COMPLETE — BUILD NOT AUTHORIZED  
**Date:** 2026-12-22

## 1. Boundary

B-04 supplies a static Dockerfile implementation for the common ARM64 Python dependency runtime, its Dockerfile-specific context allow-list, and a fail-closed APT plan assertion. These are source artifacts only. No Dockerfile parser, frontend, image, package index, package archive, installer download, package installation, image build, provisioning, container, endpoint or benchmark operation was run.

The Dockerfile is not a service image for PG-FTS, OS-AUTH or HYBRID. It is the shared Python runtime layer. Candidate-specific application code and commands belong to the owning candidate launch/deployment profile, not this dependency image.

## 2. Immutable stage and frontend contract

| Item | Required implementation |
|---|---|
| Target | `linux/arm64/v8` |
| Builder base | `docker.io/library/python:3.13.18-slim-trixie@sha256:fef1bf0551bb3484ded65b80d46c43ac63aad610c92c162baccf0350554ece72` |
| Runtime base | Same exact ARM64 child digest as builder |
| Dockerfile frontend | `docker/dockerfile:1.7.1@sha256:a57df69d0ea827fb7266491f2813635de6f17269be881f696fbfdf2d83dda33e` |
| Builder output | `/opt/venv` only |
| Runtime interpreter | `/opt/venv/bin/python` |
| Runtime PATH | `/opt/venv/bin:/usr/local/bin:/usr/bin:/bin` |
| Runtime identity | `10001:10001` |
| Entrypoint | `["/opt/venv/bin/python"]`; no CMD is baked into the shared dependency image |

The frontend reference uses the immutable multi-platform index digest published for Dockerfile frontend 1.7.1. Docker documents digest-qualified frontend references; Docker Hub identifies the selected frontend as multi-platform and reports this index digest. Sources: https://docs.docker.com/build/buildkit/frontend/ and https://hub.docker.com/layers/docker/dockerfile/1.7.1/images/sha256%3Ac689404e3107d179de0d8bd876966c9b90e6e954761d064d69d6b48aa1e2c60a.

## 3. Python installer and environment

The static Dockerfile pins both uv release inputs with Dockerfile `ADD --checksum`:

- ARM64 asset: `https://github.com/astral-sh/uv/releases/download/0.10.0/uv-aarch64-unknown-linux-gnu.tar.gz`
- Archive SHA-256: `c300afd5f2d31df039fe6a26a2d68a76b62832098c272a43e1e74ab9efd4fbd7`
- Sidecar SHA-256: `e3aa959ca48bcc3da3ee44646f73dc10cb30558d266e55e302f88f742ac43072`

The builder uses Python standard-library `tarfile` and `hashlib` to verify the sidecar, verify the sidecar-declared archive digest, extract exactly one executable `uv` member, and assert `uv 0.10.0`. It then executes the exact B-02 locked, wheel-only invocation:

```sh
UV_PROJECT_ENVIRONMENT=/opt/venv uv sync --locked --no-install-project --no-build --no-cache --python /usr/local/bin/python3.13
```

No pip fallback, source build, cache, resolver update or compiler workaround is introduced. Only `/opt/venv` crosses the builder/runtime boundary.

## 4. APT solver drift guard and same-layer transaction

The Dockerfile consumes the exact RT-02 source evidence, deterministic package manifest and checksum sidecar through read-only BuildKit bind mounts. Debian archive/security keys are separate required BuildKit secrets. Secret mounts are mode 0444, read-only and ephemeral. The final-stage APT transaction is one `RUN` instruction and:

1. verifies both mounted key-file SHA-256 values;
2. removes inherited mutable/live APT source entries;
3. configures only the signed Debian snapshot `20261219T084158Z` suites;
4. runs `apt-get update`;
5. validates the manifest and source-evidence exact-byte hashes;
6. derives the ten exact package/version/architecture targets from the approved manifest;
7. runs `apt-get -s --no-install-recommends install` and fails closed unless the simulated install set exactly matches all ten ARM64 manifest records and the summary is exactly zero upgrades, ten new installs, zero removals and zero not-upgraded;
8. installs those same target arguments with `--no-install-recommends`;
9. runs `apt-get clean` and removes APT lists, archive cache, temporary simulation output and the temporary snapshot source file before the layer ends.

The guard is `scripts/p07/assert_rt02_apt_plan.py`. It is standard-library-only and does not invoke APT or access the network. It pins:
- RT-02 source SHA-256: `6eb8be254dd72b1125a80be41769684054f3a5e1dc79323cccac70bc36320132`;
- package-manifest SHA-256: `968bd95d00cde88285f387574d24f83fddf6b9424413160397467e3ca74d1c09`;
- Debian archive/security key hashes and primary fingerprints from B-03.

The exact target package list remains the ten records in B-03. The base-provided `ca-certificates=20250419+deb13u1` is not reinstalled. Unit tests use synthetic APT simulation text only.

## 5. Build-context allow-list

The Dockerfile-specific ignore file is `Dockerfile.dockerignore`. It excludes everything by default and admits only:

| Path | Purpose |
|---|---|
| `Dockerfile` | Static runtime recipe |
| `pyproject.toml` | Exact direct dependency pins |
| `uv.lock` | Locked Python dependency graph |
| `scripts/p07/assert_rt02_apt_plan.py` | Solver/input guard, mounted read-only |
| `docs/data-model/p07-workstreams/evidence/P07_RT02_BASE_AWARE_PACKAGE_MANIFEST_V1.json` | Exact ten-package target manifest |
| `docs/data-model/p07-workstreams/evidence/P07_RT02_BASE_AWARE_PACKAGE_MANIFEST_V1.json.sha256` | Manifest exact-byte checksum |
| `docs/data-model/p07-workstreams/evidence/WS_C_RT02_BASE_AWARE_LIBPQ5_APT_SIMULATION_V1.json` | Bound source evidence |

The ignore file itself is bound as a recipe input in the B-05 manifest. No repository-wide context, Git history, application source, test suite, credentials, local environment, GitHub workflow content, caches, logs or unrelated evidence is admitted. The generated B-05 context manifest is an external pre-build attestation artifact, not a self-referential input to its own file list.

Any change to the admitted set requires a corresponding B-05 manifest regeneration and hash review.

## 6. Candidate command and runtime semantics

The repository's `pyproject.toml` explicitly sets `package = false` and defines no service module or console script. The shared image therefore deliberately has:

- `ENTRYPOINT ["/opt/venv/bin/python"]`;
- no `CMD`;
- no application source copied into the image.

This is a dependency runtime base, not a runnable candidate service. A future candidate launch definition supplies approved Python module/script arguments in exec form or mounts/copies its separately approved application artifact. Candidate command selection is not a blocker for building this common dependency base; it remains a blocker for candidate service launch and runtime verification. No candidate command is guessed.

## 7. Secret custody contract

The two Debian key files are never committed, copied, or included in the build context. The build caller must supply them from a controlled local secret store as external read-only BuildKit secret sources, using IDs `debian_archive_key` and `debian_security_key`. The Dockerfile mounts them at fixed `/run/secrets/*.asc` targets. The guard checks exact SHA-256 values before APT uses them; those byte hashes bind the approved primary fingerprints. BuildKit secret mounts are ephemeral and do not persist into image layers.

Machine-specific absolute source paths are deliberately not recorded in Git, PCS, the context manifest or receipt. A future authorized build operator must verify source-file existence and hashes before invoking the builder, and record only secret IDs, fingerprints, hashes and redacted invocation evidence. Secret bytes and secret-store paths must not enter logs or provenance.

## 8. Static implementation and review disposition

B-04's five previous design blockers are resolved at the static contract/source level:

- [x] Immutable Dockerfile frontend digest pinned.
- [x] Fail-closed APT solver-plan assertion implemented with standard-library unit tests.
- [x] Exact Dockerfile-specific build-context allow-list committed.
- [x] Shared image entrypoint defined as a Python dependency runtime; candidate commands deferred to candidate launch profiles.
- [x] External secret-source custody and ephemeral read-only delivery contract defined.

**B-04: CLOSED at static implementation level.** The Dockerfile and guard are source artifacts only; no Dockerfile syntax/parser or frontend validation is claimed.

## 9. Package 3 — Pre-Build Readiness Review (2026-12-22)

| Gate | Result | Reason |
|---|---|---|
| B-01 Python environment | PASS — static | Exact base, Python, venv, path and identity fixed |
| B-02 locked wheel-only install | PASS — static | Exact uv 0.10.0 invocation and lock policy; exact final invocation not executed |
| B-03 APT cleanup/stage exclusion | PASS — static | Exact package delta and same-layer cleanup contract implemented in Dockerfile; no image-layer verification |
| B-04 recipe | PASS — static | Frontend pin, Dockerfile, solver guard, context allow-list and secret contract present; parser not run |
| B-05 manifest/receipt schema | PASS — STATIC VALIDATION | Exact generated manifest passes standard-library schema-instance and project cross-field validation, including clean-checkout/HEAD/input byte/Git blob binding. No build receipt exists. |
| External secret files | IDENTITY VERIFIED — DELIVERY NOT READY | Both keys passed local size/hash/fingerprint checks; bytes remain outside repository and are not provisioned to BuildKit |
| Build toolchain identity | CAPTURED — OWNER ACCEPTED | ARM64 GitHub-hosted Docker-driver profile accepted; ephemeral runner must be recaptured in any future build job; configuration/entitlements not fully recorded |
| Dockerfile parser/static frontend validation | NOT RUN | Requires frontend retrieval/invocation; outside current authorization |
| Image build/runtime verification | NOT AUTHORIZED | Requires separate explicit owner authorization |

**Review outcome: COMPLETE — NOT READY. Overall: NOT BUILD-READY / BUILD NOT AUTHORIZED.** The static source review and Packages 1–2 evidence are accepted, and B-05 manifest-instance validation now passes exact-head CI. Secure BuildKit secret delivery, in-job builder recapture/configuration evidence and Dockerfile parser acceptance remain unresolved. Runtime deployment controls and candidate launch arguments require a separate launch profile.

The exact reviewed HEAD `2b56b38dbdbc4b5fa1d380e17ea3a3e12cc2c508` passed RT-02 package-manifest run [#50942416235](https://github.com/shubinlabs/human-life-architecture/actions/runs/50942416235), B-04/B-05 static-contract run [#50942416412](https://github.com/shubinlabs/human-life-architecture/actions/runs/50942416412), and Mermaid validation [#50942416397](https://github.com/shubinlabs/human-life-architecture/actions/runs/50942416397). Static CI did not invoke a Dockerfile parser or build.

## 10. Authorization

No image pull/layer download, Dockerfile frontend pull, package-index/archive download, installer download, package installation, image build, provisioning, container/engine startup, endpoint test, candidate load or benchmark is performed or authorized. CI success does not authorize these operations. Revision-007 remains FROZEN / UNCHANGED.


## 10. B-05 manifest-instance validation remediation (2026-12-22)

The companion feature branch `fix/p07-b05-manifest-instance-validator-2026-12-22` adds a fail-closed Python Standard Library validator and synthetic tests. The static CI workflow invokes it on the exact generated manifest before artifact upload, including a clean-checkout/HEAD/input-byte/Git-blob binding pass.

This is metadata/schema validation only. It does not invoke the Dockerfile parser/frontend, download or install anything, build an image, provision secrets, start containers or run runtime tests. Exact-head CI run #50944399945 passed on commit `f312e83c26209dad27e8c170b4eb6205fa1d8983`; the generated manifest passed schema, semantic and clean-checkout bindings.


## 11. B-05 exact-head CI result

Run [#50944399945](https://github.com/shubinlabs/human-life-architecture/actions/runs/50944399945), commit `f312e83c26209dad27e8c170b4eb6205fa1d8983`: **SUCCESS**. All 19 synthetic tests passed; schema sanity checks, static Dockerfile/context checks, RT-07 register invariants, exact-commit manifest generation, full manifest-instance validation and artifact upload passed. No Dockerfile parser or build ran.
