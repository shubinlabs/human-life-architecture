# WS-C — B-01 Python Environment Static Specification

**Document ID:** P07-WS-C-B01-PYTHON-ENVIRONMENT  
**Version:** 1.0.0  
**Status:** STATIC SPECIFICATION COMPLETE — IMPLEMENTATION AND RUNTIME VERIFICATION NOT PERFORMED  
**Date:** 2026-12-22  
**Scope:** Common `linux/arm64/v8` Python 3.13.18 environment for PG-FTS, OS-AUTH and HYBRID disposable synthetic-validation candidates.

## 1. Purpose and boundary

This document closes B-01 at the **static specification** level. It fixes the virtual-environment location, interpreter identity, build/final-stage transfer contract, runtime `PATH`, and interpreter entrypoint.

It is not a Dockerfile, build script, implementation, or runtime test. It does not close B-02 through B-05 and does not make the runtime recipe build-ready. It does not authorize or perform image pulls, image-layer downloads, package downloads or installation, image builds, provisioning, container creation/startup, endpoint tests, candidate loads, or benchmarks.

## 2. Immutable Python runtime identity

| Property | Required value |
|---|---|
| Target platform | `linux/arm64/v8` |
| Base image in both stages | `docker.io/library/python:3.13.18-slim-trixie@sha256:fef1bf0551bb3484ded65b80d46c43ac63aad610c92c162baccf0350554ece72` |
| Python executable in base | `/usr/local/bin/python3.13` |
| Python version | `3.13.18` |
| Virtual environment | `/opt/venv` |
| Virtual-environment interpreter | `/opt/venv/bin/python` |
| Runtime identity | UID/GID `10001:10001` |

The builder and final runtime stages MUST use the same exact base-image child digest and target platform. A floating tag, a different Python patch release, a different architecture, or a different base digest is not an equivalent transfer target.

## 3. Virtual-environment contract

1. The sole application environment is the absolute path `/opt/venv`.
2. The build stage MUST direct the environment manager to create the environment at that exact path; the later B-02 specification owns the exact locked, wheel-only install invocation.
3. The environment MUST NOT be created under `/app`, inside a source checkout, in a user home directory, or at a stage-specific path.
4. The environment MUST be transferred from builder to final stage without relocation: source and destination are both `/opt/venv`.
5. The final stage MUST NOT recreate, re-resolve, repair, or mutate the environment. It receives the already specified environment as an immutable build output.
6. Runtime application code belongs under `/app`; it is not part of the virtual-environment transfer.
7. The environment must remain readable and executable by UID/GID `10001:10001`; runtime execution must not require write access to `/opt/venv`.
8. No shell activation script is required or relied upon. Runtime selection is explicit through `VIRTUAL_ENV`, `PATH`, and the absolute interpreter entrypoint below.

## 4. Multi-stage transfer contract

The future Dockerfile MUST use two stages with the same pinned Python base:

- **Builder stage:** owns the temporary pinned `uv` installer/tool and creates `/opt/venv`. Build-only tools, installer binaries, temporary export files and caches remain confined to this stage.
- **Final runtime stage:** starts again from the same exact pinned Python base digest and receives only `/opt/venv` from the builder, plus separately controlled application source/configuration inputs.

Transfer requirements:

1. Copy the complete `/opt/venv` directory to the identical absolute destination `/opt/venv`; do not flatten, rename, or relocate it.
2. Preserve executable bits, symlinks and internal directory structure.
3. Ensure the final-stage Python executable and standard library remain at the same absolute paths as in the builder stage. The same base digest is the compatibility anchor for the venv's interpreter references and ABI.
4. Make the transferred environment root-owned and non-writable by the runtime identity; UID/GID `10001:10001` needs read/execute access only.
5. Do not copy `uv`, its installer archive, build caches, package download caches, temporary lock exports, compiler toolchains, or build-stage home directories into the final stage.
6. Do not use a cross-stage copy from a different Python base, patch version, architecture, or child digest.

This is a design contract only. It does not prescribe or create executable Dockerfile instructions; B-04 owns the later implementation.

## 5. Runtime interpreter, PATH and entrypoint

The final runtime environment MUST expose:

| Setting | Exact value |
|---|---|
| `VIRTUAL_ENV` | `/opt/venv` |
| `PATH` | `/opt/venv/bin:/usr/local/bin:/usr/bin:/bin` |
| Entrypoint | `["/opt/venv/bin/python"]` |
| Python home | `PYTHONHOME` unset |
| Python path override | `PYTHONPATH` unset unless separately approved for a concrete application need |

The absolute entrypoint is intentional: it does not depend on shell activation, the current working directory, or implicit `python` resolution. The PATH begins with the same environment's `bin` directory so subprocesses and executable console scripts resolve to the locked environment first.

The common dependency project has `package = false` and does not define a service module or console-script entrypoint. Therefore:

- this B-01 contract fixes the **Python interpreter entrypoint**, not a candidate-specific application command;
- the eventual PG-FTS, OS-AUTH or HYBRID runtime profile MUST supply its approved application module/script arguments in exec form;
- no application module, command, or service topology is invented or ratified by this specification;
- a final runnable service definition remains subject to the application command being defined by its owning workstream.

## 6. Static acceptance checklist

B-01 is accepted only when every item below is represented consistently in the canonical recipe and future executable recipe review:

- [x] One absolute venv path: `/opt/venv`.
- [x] One base interpreter path/version: `/usr/local/bin/python3.13`, Python `3.13.18`.
- [x] Builder and runtime use the same exact pinned base digest and `linux/arm64/v8`.
- [x] Venv transfer is same-path `/opt/venv` → `/opt/venv`, with no relocation.
- [x] Final-stage interpreter path is `/opt/venv/bin/python`.
- [x] Runtime `VIRTUAL_ENV` and exact `PATH` are defined.
- [x] Interpreter entrypoint is defined in exec form.
- [x] Candidate-specific application command is explicitly left to the owning runtime profile, not guessed.
- [x] Build tools/caches are excluded from the final-stage transfer.
- [x] Runtime UID/GID can read/execute but does not need to write the environment.

Future static implementation review MUST also confirm the actual Dockerfile matches these values, that no stage changes the interpreter/base path, and that the copied venv retains the expected ownership and executable/symlink structure. Runtime verification is deferred until separately authorized.

## 7. Relationship to remaining blockers

- **B-01:** CLOSED — static environment specification complete. Dockerfile implementation and runtime verification are not claimed.
- **B-02:** OPEN — exact locked wheel-only invocation and fail-closed hash/binary policy remain to be specified and reviewed.
- **B-03:** OPEN — same-layer cleanup and final-stage exclusion implementation remain.
- **B-04:** OPEN — executable Dockerfile/build script remains prohibited until prerequisite contracts are stable and separate authorization is given.
- **B-05:** OPEN — complete build-context manifest and receipt schema remain.

**Build-readiness remains NOT BUILD-READY.** Closing B-01 does not authorize any download, installation, build, provisioning or runtime operation. Revision-007 remains FROZEN / UNCHANGED.
