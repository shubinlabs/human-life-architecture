# WS-C — B-03 APT Layer Cleanup and Build/Runtime Stage Exclusions Static Specification

**Document ID:** P07-WS-C-B03-APT-CLEANUP-STAGE-EXCLUSIONS  
**Version:** 1.0.1  
**Status:** STATIC SPECIFICATION COMPLETE — SOURCE IMPLEMENTATION IN B-04 — NOT BUILT  
**Date:** 2026-12-22  
**Scope:** Debian 13 (Trixie) APT package installation and build/runtime separation for the common `linux/arm64/v8`, Python 3.13.18 runtime used by PG-FTS, OS-AUTH and HYBRID disposable synthetic-validation candidates.

## 1. Purpose and authorization boundary

This document closes B-03 at the **static-specification level**. It defines:
- same-layer APT index/package-cache cleanup;
- the exact base-aware runtime package set and version pins;
- treatment of temporary snapshot repository configuration and signing material;
- the separation of runtime OS libraries from builder-only tools, installers and caches;
- static acceptance checks for a future Dockerfile review.

It is not an executable Dockerfile or build script. It does not execute APT, download repository indexes or package archives, install or remove packages, pull image layers, build an image, provision infrastructure, start a container/engine, run endpoint tests, load candidate data or benchmark. It does not authorize any of those actions.

## 2. Immutable APT inputs and exact runtime package plan

The runtime package plan is bound to the existing RT-02 base-aware APT simulation and deterministic package manifest:

| Input | Required value |
|---|---|
| Platform | `linux/arm64/v8` |
| Python base | Exact pinned Python 3.13.18 slim Trixie child digest in canonical recipe §1 |
| Debian snapshot | `20261219T084158Z` |
| Suites/components | `trixie/main` and `trixie-security/main` |
| APT resolver policy | `--no-install-recommends`; no upgrades/removals |
| Package manifest | `evidence/P07_RT02_BASE_AWARE_PACKAGE_MANIFEST_V1.json` |
| RT-02 source evidence SHA-256 | `6eb8be254dd72b1125a80be41769684054f3a5e1dc79323cccac70bc36320132` |
| Manifest exact-byte SHA-256 | `968bd95d00cde88285f387574d24f83fddf6b9424413160397467e3ca74d1c09` |
| Expected incremental plan | 10 ARM64 packages; 1,070,980 bytes archive metadata; zero upgrades, removals and not-upgraded packages |

The only approved incremental runtime package targets are these ten exact ARM64 package/version pairs, in stable lexical order:

| Package target | Version |
|---|---|
| `libcom-err2:arm64` | `1.47.2-3+b12` |
| `libgssapi-krb5-2:arm64` | `1.21.3-5+deb13u2` |
| `libk5crypto3:arm64` | `1.21.3-5+deb13u2` |
| `libkeyutils1:arm64` | `1.6.3-6` |
| `libkrb5-3:arm64` | `1.21.3-5+deb13u2` |
| `libkrb5support0:arm64` | `1.21.3-5+deb13u2` |
| `libldap2:arm64` | `2.6.10+dfsg-1` |
| `libpq5:arm64` | `17.12-0+deb13u1` |
| `libsasl2-2:arm64` | `2.1.28+dfsg1-9` |
| `libsasl2-modules-db:arm64` | `2.1.28+dfsg1-9` |

The approved `ca-certificates=20250419+deb13u1` package is already present in the pinned base (RT-03: zero incremental CA package actions); it MUST NOT be added to the install list. Do not install the conservative 18-package empty-status closure or the 21-package optional-CA empty-status closure. Do not add APT recommendations, suggestions, upgrades, or unrelated utilities.

Before any future package installation, the solver result MUST match the ten-package RT-02 manifest exactly and retain zero upgrades, zero removals and zero not-upgraded packages. Any drift is a hard failure requiring a new metadata audit and owner decision; do not silently adapt the list.

## 3. Same-layer APT transaction and cleanup contract

For the future final runtime stage, all APT operations that create transient state MUST occur in one Dockerfile `RUN` instruction / one committed image layer, in this order:

1. Make only the two approved signed snapshot suites available: Debian `trixie` and `trixie-security`, both at `20261219T084158Z`, component `main`.
2. Ensure inherited live/mutable Debian mirror entries are disabled for this transaction. No live mirror may be consulted.
3. Supply the previously audited Debian archive and security signing-key material through an ephemeral, read-only build mount or an equivalent non-persisting mechanism. Validate the exact approved key SHA-256 values and primary fingerprints before APT trusts Release/InRelease metadata. Do not disable signature verification. Only the historical snapshot `Valid-Until` freshness check may be disabled.
4. Run `apt-get update` and the exact version-pinned ten-package install in the same `RUN` instruction. Use `--no-install-recommends`. Do not run `apt-get upgrade`, `full-upgrade`, `dist-upgrade`, `autoremove`, or any unpinned install.
5. After installation, in that same `RUN` instruction, execute `apt-get clean` and remove all downloaded APT index/list and package-archive cache contents, including:
   - `/var/lib/apt/lists/*` (including partial index downloads);
   - `/var/cache/apt/archives/*` (including `partial/` and downloaded `.deb` archives).
6. Remove every temporary snapshot source file and any temporary APT configuration created for this transaction before the `RUN` instruction ends. Signing material supplied by an ephemeral mount MUST NOT be copied into the image. If any temporary key file is materialized in the layer filesystem, remove it in the same `RUN` instruction.
7. Ensure the resulting final filesystem has no enabled mutable/live APT source entry and no snapshot-only temporary source or key material. Runtime package database state under `/var/lib/dpkg` and installed runtime libraries MUST be preserved.

The APT update, install and cleanup MUST NOT be split across Dockerfile `RUN` instructions. A later cleanup layer is unacceptable: deleting files in a later layer does not remove their bytes from the earlier committed layer. Docker's documented Debian/Ubuntu pattern combines update and install and removes `/var/lib/apt/lists/*` in the same `RUN`; this specification additionally requires explicit `apt-get clean` and package-archive cleanup for the pinned recipe.

The exact Dockerfile syntax, source-file names, mount wiring and APT command implementation are deferred to B-04. This document fixes the required behavior, not an executable recipe.

## 4. Builder/final-stage separation

The B-01 same-base/same-digest two-stage contract remains unchanged.

### 4.1 Builder stage — permitted build-only material

The builder stage may contain only the exact pinned inputs and temporary tools needed to create the locked `/opt/venv` and validate its inputs. The current B-02 wheel-only policy does not require source compilation.

Build-only items, if needed and explicitly declared in the later B-05 context manifest, MUST remain in the builder stage and MUST NOT be copied or mounted persistently into the final stage:

- pinned `uv==0.10.0` executable and its installer/archive/checksum sidecar;
- temporary download/verification utilities, if B-04 proves they are required;
- compiler/linker toolchains, C/C++ headers, build backends, `make`, `pkg-config`, `cmake`, Rust/Cargo or equivalent source-build tools (none is currently approved or required by the wheel-only dependency contract);
- temporary wheel downloads, uv cache, APT lists/archives, build logs, temporary lock exports and scratch directories;
- build-stage home directories, credentials, tokens, SSH material, repository metadata and audit artifacts.

No compiler toolchain or source-build fallback may be added to compensate for a missing wheel. A missing wheel remains a B-02 hard failure.

### 4.2 Final runtime stage — permitted contents

The final runtime stage starts from the exact B-01 pinned Python base digest and contains only:

- the base image's existing runtime OS files;
- the ten exact RT-02 runtime package additions, if and only if the future base-aware APT plan still matches the pinned manifest;
- the transferred `/opt/venv` from the builder, at the same absolute path and with B-01 ownership/permission rules;
- explicitly approved application source and runtime configuration;
- explicitly declared writable runtime paths and runtime data, if separately approved by the owning candidate profile.

The final stage MUST NOT contain builder-only tools or residues, including `uv`, its installer archive/checksum sidecar, package/wheel caches, downloaded `.deb` archives, APT index lists, temporary snapshot source files, temporary snapshot signing material, compilers, linkers, headers, build backends, source trees, temporary lock exports, build logs, credentials, or builder home directories.

The final image may retain the base image's ordinary `apt`/`dpkg` binaries and package database, the installed runtime libraries, and base-managed OS trust files. Do not delete `/var/lib/dpkg`, installed package metadata, system libraries, the approved system CA bundle, or base-managed archive keyring files as a substitute for cleanup. Only transient recipe-specific APT state and build-only materials are removed/excluded.

### 4.3 Copy boundary

The only currently approved cross-stage application environment transfer remains the B-01 `/opt/venv` directory. Do not use broad copies such as copying the entire builder root, `/usr/local`, `/root`, `/tmp`, or the build context wholesale into the final stage. Every additional cross-stage path must be enumerated and justified before B-04 implementation and B-05 manifest acceptance.

## 5. Prohibited cleanup and anti-patterns

The future implementation MUST NOT:

- put `apt-get update`, `apt-get install` and cleanup into separate `RUN` layers;
- install build tools in the final stage and attempt to remove them in a later layer;
- copy the builder filesystem wholesale and try to delete unwanted tools afterwards;
- use `apt-get upgrade`, `full-upgrade`, unpinned versions, live mirrors, or implicit recommendations;
- disable APT Release signature verification or weaken TLS/signature validation;
- retain downloaded `.deb` files, APT indexes/lists, uv/wheel caches, or temporary snapshot source/key files in the final image;
- delete `/var/lib/dpkg`, runtime shared libraries, the approved system CA bundle, or base-managed trust files;
- claim that cleanup is proven merely because a Dockerfile contains a later `rm` command; the relevant creation and cleanup operations must be in the same `RUN` instruction;
- introduce compilers or source-build tools as a workaround for the B-02 wheel-only contract.

## 6. Static acceptance checklist for future B-04 review

B-03's static contract is complete. A later Dockerfile static review must verify all of the following without building the image:

- [x] The exact RT-02 ten-package ARM64 plan and versions are enumerated.
- [x] The approved CA package is recognized as already present in the pinned base; no redundant CA install is specified.
- [x] Snapshot timestamp, suites, component and signed-repository policy are fixed.
- [x] APT update, exact install, `apt-get clean`, APT list deletion and archive cleanup are required in one `RUN` instruction.
- [x] Temporary source configuration and signing material are excluded from the final filesystem.
- [x] Build-only installer, caches, tools, credentials and temporary files are assigned to the builder stage or ephemeral mounts.
- [x] The final stage is restricted to runtime libraries, the B-01 venv, approved application/runtime files and explicitly declared runtime data.
- [x] Package database, runtime libraries and base-managed trust files are protected from destructive cleanup.
- [x] Broad builder-to-final copies and cleanup-in-later-layer anti-patterns are prohibited.
- [x] No build, download, package installation or provisioning is performed by this specification.

## 7. Relationship to remaining blockers

- **B-01:** CLOSED — static Python environment specification complete; implementation/runtime verification deferred.
- **B-02:** CLOSED — static locked wheel-only installation specification complete; exact final invocation remains unexecuted.
- **B-03:** CLOSED — static APT same-layer cleanup and builder/final-stage exclusion specification complete; Dockerfile implementation and image-layer verification remain unperformed.
- **B-04:** OPEN — executable Dockerfile/build script and static implementation review remain.
- **B-05:** OPEN — complete build-context manifest and build receipt schema remain.

**Build-readiness remains NOT BUILD-READY.** Closing B-03 at the static-specification level does not authorize repository-index or package-archive downloads, package installation, image pull/build, provisioning or runtime operations. Revision-007 remains FROZEN / UNCHANGED.


## 8. B-04 source implementation cross-reference — 2026-12-22

The B-03 behavior contract is now implemented as static source in the repository `Dockerfile` and detailed in `WS_C_B04_EXECUTABLE_RECIPE_STATIC_SPEC_V1.md` v0.2.0. The final-stage APT update, exact RT-02 simulation guard, package install and same-layer cleanup are in one RUN instruction. The package manifest, source evidence and solver guard are read-only bind mounts; the two signing keys are ephemeral read-only BuildKit secrets.

This is source-level implementation only. No Dockerfile parser, frontend pull, APT update/simulation/install, package-index/archive download, image build or runtime operation has been performed. The original B-03 exact ten-package and signed-snapshot constraints remain unchanged.
