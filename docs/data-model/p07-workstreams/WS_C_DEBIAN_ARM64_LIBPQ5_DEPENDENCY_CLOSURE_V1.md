# WS-C — Debian ARM64 libpq5 Dependency Closure

**Document ID:** P07-WS-C-DEBIAN-ARM64-LIBPQ5-CLOSURE  
**Version:** 1.1.0  
**Status:** BASE-AWARE APT SIMULATION VERIFIED — OWNER-RATIFIED TARGET PIN — NO PACKAGE INSTALLATION  
**Date:** 2026-12-22  
**Scope:** Complete binary dependency closure for the owner-ratified `libpq5=17.12-0+deb13u1` target on ARM64, for disposable synthetic validation only.

## 1. Result

| Field | Verified value |
|---|---|
| Target package | `libpq5=17.12-0+deb13u1` |
| Architecture | `arm64` |
| Target package SHA-256 | `bd9032e803a1513fa85aea93e9b239cf4ecbebf9ec0f87b5ecd70448f9c1c3bb` |
| Debian snapshot timestamp | `20261219T084158Z` |
| Snapshot suites | `trixie` + `trixie-security` |
| Components | `main` |
| Required closure | 18 packages, including target |
| Aggregate .deb archive size | 7,740,800 bytes |
| Resolver | APT simulation, ARM64, empty installed-package status |
| Recommends | Excluded from required closure; recorded separately |
| Binary package downloads | None |
| Package installation | None |

The selected timestamp is the latest `last_seen` snapshot in the Debian metasnap range for the exact target package/version/architecture in Trixie main. At that same timestamp, APT successfully refreshed both signed repository indexes and resolved the full required closure from the Debian and Debian Security archives.

Pinned metadata sources:

- `https://snapshot.debian.org/archive/debian/20261219T084158Z/` — suite `trixie`, component `main`.
- `https://snapshot.debian.org/archive/debian-security/20261219T084158Z/` — suite `trixie-security`, component `main`.

## 2. Archive trust and verification

The audit downloads only the two Debian 13 archive public-key files, verifies their SHA-256 values, verifies their primary fingerprints, and uses the resulting keyring for APT's signed Release/InRelease validation.

| Key | Primary fingerprint | Download SHA-256 |
|---|---|---|
| Debian 13 archive | `04B54C3CDCA79751B16BC6B5225629DF75B188BD` | `6f1d277429dd7ffedcc6f8688a7ad9a458859b1139ffa026d1eeaadcbffb0da7` |
| Debian 13 security archive | `5E04A1E3223A19A20706E20F9904613D4CCE68C6` | `844c07d242db37f283afab9d5531270a0550841e90f9f1a9c3bd599722b808b7` |

Both key fingerprints and file hashes are checked in the audit workflow. `apt-get update` completed successfully against the historical snapshot with signature verification enabled. Only the historical `Valid-Until` freshness check is disabled; archive signature validation is not disabled.

## 3. Complete required package closure

Every row is an ARM64 binary package selected by APT from the same pinned snapshot. SHA-256 and size are read from the signed Packages indexes; package archives themselves were not downloaded.

| Package | Version | Size (bytes) | SHA-256 |
|---|---|---:|---|
| `gcc-14-base` | `14.2.0-19` | 49,444 | `34ee90679b018c0e64234747a4c4c0ae6b7f63541115037465a8627c2dfbc594` |
| `libc6` | `2.41-12+deb13u6` | 2,480,848 | `ebcfd639bfc151e63d4826ea573aebc2a1cda2e0558b544fe712ea0fbd58ac30` |
| `libcom-err2` | `1.47.2-3+b12` | 24,932 | `1acba7e14a17a3f4b8008454e1a75840a5cdff4259d3c1d369092d82089ea0d8` |
| `libdb5.3t64` | `5.3.28+dfsg2-9` | 629,132 | `bfef56508d69fd3f940668f6abd0a466a362cabf63c4cc1c787cc58d28f6e92f` |
| `libgcc-s1` | `14.2.0-19` | 54,104 | `1108bc87879833d6d9a145f22a4a15cddb34e065b4b5f4b97bee586adbac2851` |
| `libgssapi-krb5-2` | `1.21.3-5+deb13u2` | 127,872 | `10eed2ae453ec56135bf23fbf8b2b19cc6536017a3fe7702814c2bc6e185bf8c` |
| `libk5crypto3` | `1.21.3-5+deb13u2` | 82,180 | `1982449c930a9b52de8f976cb53af9e8aafb4382e63d7f619659a1e408a2cc5c` |
| `libkeyutils1` | `1.6.3-6` | 9,716 | `5e680f317a6613161986417fb3ed63007c9228343f5ac2348551b103cc7fd7b4` |
| `libkrb5-3` | `1.21.3-5+deb13u2` | 309,152 | `613608b23bf38abc0ddbf167e6498e443e3cfb3d48e397f01a1af4d3497779f7` |
| `libkrb5support0` | `1.21.3-5+deb13u2` | 33,236 | `637bc4633e83c7d46c08aa00e1680440bd63a1329e5e552955dab59579ddf1d4` |
| `libldap2` | `2.6.10+dfsg-1` | 179,312 | `38fae6af20d41e4b0a8ea1b96d0b81a7a5551a61595bc866c9af870eadfdf1bd` |
| `libpq5` | `17.12-0+deb13u1` | 228,808 | `bd9032e803a1513fa85aea93e9b239cf4ecbebf9ec0f87b5ecd70448f9c1c3bb` |
| `libsasl2-2` | `2.1.28+dfsg1-9` | 55,628 | `6431628c62524c8397255c1c4a7c7ef63661b801f3be9a59ad41e7a2e46e6210` |
| `libsasl2-modules-db` | `2.1.28+dfsg1-9` | 20,144 | `ed6eb05f8ded71ab16a0369845805b373fc8a71c0e7d33f73fa2fb11e83a1977` |
| `libssl3t64` | `3.5.10-1~deb13u1` | 2,781,672 | `4b4eaf64e5c5eccbbd561f30620f4e37e66b32de0cde5f90c7c44f5c2a42fc56` |
| `libzstd1` | `1.5.7+dfsg-1+deb13u1` | 266,336 | `ab5ad90f986b315bfa12be50f438aa3453e32da3b29540844d2d847800d2ce08` |
| `openssl-provider-legacy` | `3.5.10-1~deb13u1` | 323,256 | `2ed2256deb20080a662c1e503c2b6000f21b11d9930c59dc93ce9b379fc76e2f` |
| `zlib1g` | `1:1.3.dfsg+really1.3.1-1+deb13u1` | 85,028 | `0e41b3d7ad8ad7fcd36dd4d61ca91a70018478fc4af652e044f4be770784ddff` |

### Dependency graph summary

- `libpq5` → `libc6`, `libgssapi-krb5-2`, `libldap2`, `libssl3t64`.
- Kerberos branch → `libkrb5-3`, `libk5crypto3`, `libkrb5support0`, `libcom-err2`, `libkeyutils1`.
- LDAP/SASL branch → `libsasl2-2`, `libsasl2-modules-db`, `libdb5.3t64`.
- OpenSSL/compression branch → `openssl-provider-legacy`, `libzstd1`, `zlib1g`.
- libc/compiler runtime branch → `libgcc-s1`, `gcc-14-base`.

The full versioned `Depends` and `Pre-Depends` fields, package filenames and machine-readable APT logs are preserved in the workflow artifact.

## 4. Excluded optional recommendations

The resolver used `--no-install-recommends`. These packages are not part of the 18-package mandatory closure and must not be silently treated as approved runtime contents:

- `ca-certificates` — recommended by `libpq5`; Debian notes that system CA validation for `sslrootcert=system` requires this package.
- `libidn2-0`, `krb5-locales`, `libldap-common`, `libsasl2-modules` — additional recommendations reported by APT for packages in this closure.

If the runtime recipe explicitly includes CA certificates or any other recommendation, its own dependency closure must be resolved and pinned in a separate, explicit recipe revision. Suggested packages are also excluded.

## 5. Resolver method and verification boundary

- Native GitHub-hosted runner: `ubuntu-24.04-arm`.
- Target APT architecture: `arm64`.
- APT status database: deliberately empty, so the result is a conservative closure and does not assume any packages are already present in the Python base image.
- Sources: the two Debian snapshot suites listed in §1, both at the same timestamp.
- Repository authentication: Debian archive and security keys pinned by SHA-256 and primary fingerprint; signed Release metadata accepted by APT.
- Resolver: `apt-get -s --no-install-recommends install libpq5:arm64=17.12-0+deb13u1`.
- Metadata extraction: `apt-cache show` for every exact package/version selected by the resolver.
- Integrity fields: package SHA-256, filename, architecture and byte size captured from signed repository indexes.

The audit downloaded repository indexes and key metadata only. It did not download any `.deb` payload, install a package, pull or build an OCI image, create a container, start an engine, load candidate data or run a benchmark.

Because the resolver started with an empty package status, this 18-package closure is intentionally conservative. The actual incremental package set for the derived Python image remains UNKNOWN until its existing package inventory is inspected as part of a separately authorized image build/inspection. This document does not authorize that build or inspection.

## 6. Evidence

- Workflow: `.github/workflows/p07-wsc-debian-snapshot-closure-audit.yml`.
- Resolver: `scripts/p07_wsc_debian_snapshot_closure_audit.py`.
- Successful final audit run: [50574899857](https://github.com/shubinlabs/human-life-architecture/actions/runs/50574899857).
- Source commit: `5963846a94c2582c0d029123b5b4863cf60d3989`.
- Job: `156054968531`.
- Machine-readable artifact: [p07-wsc-debian-arm64-libpq5-closure](https://github.com/shubinlabs/human-life-architecture/actions/runs/50574899857/artifacts/17345306228).
- Artifact SHA-256: `a3ce06514483b6269ff0bbc7d5d2220a7753ee86c02c36d50302dcca89e5ac67`.
- Debian Trixie archive-key announcement and fingerprints: https://lists.debian.org/debian-devel-announce/2025/04/msg00001.html
- Debian archive key index: https://ftp-master.debian.org/keys.html
- Debian metasnap API and timestamp-range semantics: https://metasnap.debian.net/

## 7. Disposition

**Debian snapshot selection and the complete mandatory ARM64 binary dependency closure for the pinned `libpq5` package are METADATA VERIFIED.**

The exact base image and `libpq5` inputs remain owner-ratified for disposable synthetic validation only. The derived runtime image recipe/hardening and final derived image digest remain open. No package installation, image pull/build, provisioning, container/engine startup or candidate validation is authorized by this evidence. Revision-007 remains FROZEN / UNCHANGED.


## 8. Base-aware incremental APT simulation — verified — 2026-12-22

The owner-approved read-only RT-01 inspection supplied the exact dpkg status and APT `extended_states` files from the pinned Python ARM64 child. The original 18-package empty-status closure in §§1–7 remains a conservative reference only. A second simulation used the actual installed package state and the same signed Debian snapshot.

### 8.1 Resolver evidence and constraints

- Workflow: [GitHub Actions run 50901007187](https://github.com/shubinlabs/human-life-architecture/actions/runs/50901007187), SUCCESS.
- Workflow commit: `9fa02b48482d72aa8fb3b6fb382c7bbbcf143831`.
- Pinned snapshot: `20261219T084158Z`, suites `trixie` and `trixie-security`, component `main`.
- Target: `libpq5=17.12-0+deb13u1:arm64`.
- Exact base dpkg status SHA-256: `fe4cce1f787a07f532c4eec2f1d22af33d52b8ed54495e48beb3c1875c3eb870`.
- Exact base APT `extended_states` SHA-256: `0b4e49a4a831504a83c4fb788151a7dde6d98b472211c3504d6e24e0d0200146`.
- Both Debian archive signing-key fingerprints and SHA-256 values from §2 were rechecked; signed `apt-get update` succeeded. Only repository indexes and signing-key metadata were downloaded.
- Resolver: `apt-get -s --no-install-recommends install libpq5:arm64=17.12-0+deb13u1`, with `Dir::State::status` and `Dir::State::extended_states` set to copies of the exact inspected base files.
- APT simulation reported: `0 upgraded, 10 newly installed, 0 to remove and 0 not upgraded`.
- The copied dpkg status and APT extended-state files retained their exact pre-simulation hashes. No `.deb` payload was downloaded and no package was installed.

### 8.2 Exact incremental ARM64 package delta

| Package | Version | Size (bytes) | SHA-256 |
|---|---|---:|---|
| `libcom-err2` | `1.47.2-3+b12` | 24,932 | `1acba7e14a17a3f4b8008454e1a75840a5cdff4259d3c1d369092d82089ea0d8` |
| `libgssapi-krb5-2` | `1.21.3-5+deb13u2` | 127,872 | `10eed2ae453ec56135bf23fbf8b2b19cc6536017a3fe7702814c2bc6e185bf8c` |
| `libk5crypto3` | `1.21.3-5+deb13u2` | 82,180 | `1982449c930a9b52de8f976cb53af9e8aafb4382e63d7f619659a1e408a2cc5c` |
| `libkeyutils1` | `1.6.3-6` | 9,716 | `5e680f317a6613161986417fb3ed63007c9228343f5ac2348551b103cc7fd7b4` |
| `libkrb5-3` | `1.21.3-5+deb13u2` | 309,152 | `613608b23bf38abc0ddbf167e6498e443e3cfb3d48e397f01a1af4d3497779f7` |
| `libkrb5support0` | `1.21.3-5+deb13u2` | 33,236 | `637bc4633e83c7d46c08aa00e1680440bd63a1329e5e552955dab59579ddf1d4` |
| `libldap2` | `2.6.10+dfsg-1` | 179,312 | `38fae6af20d41e4b0a8ea1b96d0b81a7a5551a61595bc866c9af870eadfdf1bd` |
| `libpq5` | `17.12-0+deb13u1` | 228,808 | `bd9032e803a1513fa85aea93e9b239cf4ecbebf9ec0f87b5ecd70448f9c1c3bb` |
| `libsasl2-2` | `2.1.28+dfsg1-9` | 55,628 | `6431628c62524c8397255c1c4a7c7ef63661b801f3be9a59ad41e7a2e46e6210` |
| `libsasl2-modules-db` | `2.1.28+dfsg1-9` | 20,144 | `ed6eb05f8ded71ab16a0369845805b373fc8a71c0e7d33f73fa2fb11e83a1977` |

**Incremental package count:** 10 ARM64 packages.  
**Aggregate archive size from signed Packages metadata:** 1,070,980 bytes (1,045.88 KiB).  
**Package archives downloaded:** none.

### 8.3 Difference from the empty-status closure

The original 18-package closure included eight packages already present in the pinned Python base:

- `gcc-14-base`
- `libc6`
- `libdb5.3t64`
- `libgcc-s1`
- `libssl3t64`
- `libzstd1`
- `openssl-provider-legacy`
- `zlib1g`

The base-aware solver therefore reduces the proposed incremental set from 18 to 10 packages. The metadata-only aggregate falls from 7,740,800 to 1,070,980 bytes (reduction 6,669,820 bytes / 86.16%). The base image already contains the owner-approved `ca-certificates=20250419+deb13u1`; APT recommendations remain excluded by `--no-install-recommends`.

### 8.4 Machine-readable evidence

- Workflow artifact: [p07-rt02-base-aware-arm64-apt-simulation](https://github.com/shubinlabs/human-life-architecture/actions/runs/50901007187/artifacts/17479054903).
- Artifact ID: `17479054903`; ZIP SHA-256: `b4543d745934d9ef5094dda6a2ce263cae301a289ba783f312a3b1d9eb8798f3`.
- Normalized package-plan JSON: `evidence/WS_C_RT02_BASE_AWARE_LIBPQ5_APT_SIMULATION_V1.json`; SHA-256 `6eb8be254dd72b1125a80be41769684054f3a5e1dc79323cccac70bc36320132`.

### 8.5 Disposition

**RT-02: BASE-AWARE APT SIMULATION VERIFIED.** The exact 10-package incremental ARM64 dependency plan is machine-readable, signed-metadata-backed and reconciled against the pinned base package database. This closes the simulation/planning evidence only. It does not authorize downloading any package archive, installing packages, building or publishing a derived image, provisioning infrastructure, starting containers/engines, or running candidate tests. Those actions remain separately gated. Revision-007 remains FROZEN / UNCHANGED.
