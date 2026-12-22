# WS-C — B-02 Locked Wheel-Only Python Installation Static Specification

**Document ID:** P07-WS-C-B02-LOCKED-WHEEL-INSTALL  
**Version:** 1.0.0  
**Status:** STATIC SPECIFICATION COMPLETE — EXACT FINAL INVOCATION NOT EXECUTED  
**Date:** 2026-12-22  
**Scope:** Locked Python dependency installation for the common `linux/arm64/v8`, Python 3.13.18 environment used by PG-FTS, OS-AUTH and HYBRID disposable synthetic-validation candidates.

## 1. Purpose and authorization boundary

This document closes B-02 at the **static-specification level**. It defines the exact intended `uv sync` invocation, lockfile/hash policy, binary-only/fail-closed behavior, and the evidence required before a future authorized build.

It does not execute the command, download or install any Python package, fetch an installer archive, build a wheel, or create an image. It does not authorize package downloads, image builds, provisioning, container startup, endpoint tests, candidate loads or benchmarks. The exact command below is a future recipe input only.

## 2. Immutable inputs

| Input | Required value |
|---|---|
| Python | `3.13.18` |
| Target | `linux/arm64/v8` |
| Interpreter | `/usr/local/bin/python3.13` |
| Virtual environment | `/opt/venv` (B-01) |
| Installer | `uv==0.10.0` |
| Installer asset | `uv-aarch64-unknown-linux-gnu.tar.gz` |
| Installer SHA-256 | `c300afd5f2d31df039fe6a26a2d68a76b62832098c272a43e1e74ab9efd4fbd7` |
| Installer checksum-sidecar SHA-256 | `e3aa959ca48bcc3da3ee44646f73dc10cb30558d266e55e302f88f742ac43072` |
| Project metadata | `pyproject.toml` |
| Lockfile | `uv.lock` |
| Accepted lockfile SHA-256 | `78d6aba1753e0c98ed73c2b697579ae85571776adbb9ffdc5763f13951e713e4` |
| Current lockfile Git blob | `1b63a253ddbbc5ada48d243705252faf46bc22ab` |

The pinned `uv` archive and sidecar identity are recovered from immutable RT-04 workflow evidence. A future authorized build must verify the exact bytes it consumes against both pinned digests before executing the tool. This specification does not initiate a download.

## 3. Exact intended installation invocation

The builder stage MUST set `UV_PROJECT_ENVIRONMENT=/opt/venv` and invoke:

```sh
UV_PROJECT_ENVIRONMENT=/opt/venv \
uv sync \
  --locked \
  --no-install-project \
  --no-build \
  --no-cache \
  --python /usr/local/bin/python3.13
```

The flags have distinct mandatory roles:

| Flag / setting | Contract |
|---|---|
| `UV_PROJECT_ENVIRONMENT=/opt/venv` | Creates/updates the B-01 environment at the one approved absolute path |
| `--python /usr/local/bin/python3.13` | Selects the exact Python interpreter from the pinned base |
| `--locked` | Fails if the project/lock relationship requires a lockfile update; does not re-resolve or rewrite `uv.lock` |
| `--no-install-project` | Excludes the local virtual project from installation; the lock contains a virtual root record but the application dependency project is not installed as a wheel/editable package |
| `--no-build` | Alias for the wheel-only policy `--only-binary :all:`; operations requiring source-distribution builds fail |
| `--no-cache` | Prevents reading/reusing or writing the persistent uv cache, including cached wheels previously built from source |

The command MUST run from the repository root containing the exact `pyproject.toml` and `uv.lock`. No `uv lock`, `uv add`, `uv export`, `pip install`, unpinned resolver or alternative dependency installation path is permitted in the final recipe.

The exact `--no-build` behavior is documented by Astral as the alias for `--only-binary :all:`; source builds are disabled and an operation requiring an sdist build exits with an error. The option documentation notes an exception for first-party/editable requirements. The current project is configured with `package = false`, the invocation uses `--no-install-project`, and the lock contains 15 registry dependencies plus one virtual project record; no local/editable dependency is approved. Any future local/editable dependency invalidates this specification and requires re-audit.

## 4. Lockfile and hash-verification contract

1. `uv.lock` is the sole dependency resolution authority. The build MUST consume the exact committed lock bytes identified in §2.
2. `--locked` is mandatory. Do not substitute `--frozen` or permit lockfile regeneration as part of installation.
3. The lockfile records wheel URLs and SHA-256 hashes. The static inventory at the current lock Git blob found 16 package records: 15 third-party registry packages and one virtual project record excluded by `--no-install-project`.
4. All 67 wheel artifact records across the 15 third-party packages carry SHA-256 hashes.
5. The static compatibility review found at least one Linux ARM64 / CPython 3.13-compatible wheel for every one of the 15 third-party locked packages. The selected artifacts include:
   - `charset-normalizer==3.5.3`: CPython 3.13 `manylinux2014_aarch64` wheel;
   - `grpcio==1.86.1`: CPython 3.13 `manylinux2014_aarch64` wheel;
   - `protobuf==7.37.1`: CPython 3.10 `abi3` `manylinux2014_aarch64` wheel;
   - the remaining 12 packages have compatible universal wheels.
6. The static lock inventory found no third-party package lacking a compatible wheel and no wheel record lacking a SHA-256 value. No wheel was downloaded to perform this inspection.
7. uv verifies available lockfile artifact hashes by default. The final command/configuration MUST NOT set `--no-verify-hashes`, `UV_NO_VERIFY_HASHES=1`, or equivalent hash-verification bypasses. Since every locked wheel record has a SHA-256 value, the selected wheel must match its lockfile hash or installation must fail.
8. The sdist URLs and hashes that remain in `uv.lock` are metadata/resolution records only. The wheel-only policy MUST prevent their build/install path from being selected.

The previous RT-04 metadata export independently checked 15 package/version pairs and 80 exported SHA-256 references against `uv.lock`. That export was metadata-only and is not an installation artifact. The separate ARM64 dependency audit previously ran `uv sync --locked --no-install-project --no-build` successfully with uv 0.10.0 and Python 3.13.18; this is command-level evidence, not proof of the exact B-01 path or the pinned final-image environment.

## 5. Fail-closed behavior

The future authorized build MUST fail, not fall back, in each of these cases:

- the lockfile is stale relative to project metadata (`--locked` failure);
- the pinned uv archive or checksum sidecar does not match its recorded digest;
- no compatible wheel exists for any locked third-party package on Linux ARM64 / CPython 3.13;
- uv would need to build an sdist (`--no-build` / `--only-binary :all:`);
- the selected wheel's SHA-256 does not match the lockfile;
- the interpreter or venv path differs from B-01;
- a local/editable/path dependency is introduced without a new owner-approved audit;
- any command/configuration attempts to disable hash checks or binary-only policy.

Do not add a compiler toolchain as a workaround for a missing wheel. A missing compatible wheel is a hard stop requiring a dependency/version decision and a new lock/evidence review.

## 6. Future implementation verification (not performed)

Only after separate authorization, the implementation review/runtime test may verify:

1. exact uv version and installer digest;
2. exact lockfile SHA-256 and clean source commit;
3. actual command line and effective uv configuration/environment;
4. installed distribution versions against all 15 locked third-party packages;
5. installed artifact selection is wheel-only and matches the lockfile hashes;
6. no source build, build backend, compiler or editable project installation was invoked;
7. `/opt/venv` and `/opt/venv/bin/python` match B-01 and survive same-path stage transfer;
8. uv binary, package cache and temporary installation artifacts are absent from the final runtime stage.

No such implementation or runtime verification is claimed here.

## 7. Relationship to remaining blockers

- **B-01:** CLOSED — static environment specification complete; implementation/runtime verification deferred.
- **B-02:** CLOSED — static locked wheel-only install specification complete; exact final invocation remains unexecuted.
- **B-03:** OPEN — same-layer OS package cleanup and final-stage exclusion implementation remain.
- **B-04:** OPEN — executable Dockerfile/build script remains outside this specification.
- **B-05:** OPEN — complete build-context manifest and receipt schema remain.

**Build-readiness remains NOT BUILD-READY.** Closing B-02 at the static-specification level does not authorize downloads, package installation, image build, provisioning or runtime operations. Revision-007 remains FROZEN / UNCHANGED.
