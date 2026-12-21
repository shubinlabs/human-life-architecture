# WS-C — Debian ARM64 Optional CA Certificates Closure

**Document ID:** P07-WS-C-DEBIAN-ARM64-CA-CLOSURE  
**Version:** 1.0.1  
**Status:** METADATA VERIFIED — VARIANT B APPROVED — RT-03 CLOSED; NO PACKAGE INSTALLATION  
**Date:** 2026-12-22  
**Scope:** Optional system CA trust-store package for the common ARM64 Python runtime; disposable synthetic validation only.

## 1. Result

The optional CA profile was resolved against the same signed Debian snapshot as the mandatory `libpq5` closure:

| Field | Without OS CA package | With OS CA package |
|---|---:|---:|
| Explicit APT targets | `libpq5=17.12-0+deb13u1` | Same + `ca-certificates` |
| Packages selected from empty status | 18 | 21 |
| Aggregate package archive bytes (metadata) | 7,740,800 | 9,511,444 |
| Delta packages | — | 3 |
| Delta archive bytes (metadata) | — | 1,770,644 |

Snapshot: `20261219T084158Z`; Debian `trixie` + `trixie-security`, component `main`; target architecture `arm64`. Debian archive signing-key SHA-256 values and primary fingerprints match the prior verified audit. APT `update` succeeded with signature verification required; only historical `Valid-Until` checking was disabled.

## 2. Exact delta introduced by the CA variant

The 18-package mandatory closure is unchanged. The CA-enabled profile adds these three packages:

| Package | Version | Architecture | Archive size (bytes) | SHA-256 |
|---|---|---|---:|---|
| `ca-certificates` | `20250419+deb13u1` | `all` | 160,720 | `c10585ac22c7f617a73d394eea29ba71d0356f350ae973b19043d1b017f80f54` |
| `debconf` | `1.5.91` | `all` | 121,088 | `1ddc7e6c5925f748eefb7ca811d98e049f18c158bb21fbc7e122262ce6011e49` |
| `openssl` | `3.5.10-1~deb13u1` | `arm64` | 1,488,836 | `d7ea0b39752015615fe84e30db6dd724da8d0a27a506b75f3aa83814d84cf6d4` |

The `ca-certificates` package's signed-index dependency field is:

```text
openssl (>= 1.1.1), debconf (>= 0.5) | debconf-2.0
```

APT selected `debconf` to satisfy the alternative and `openssl` for the TLS utility dependency. `openssl` reuses the baseline's `libssl3t64`; the resolver therefore reports only three additional package records. Recommendations remained excluded.

The CA package archive itself is 160,720 bytes; the full optional delta is 1,770,644 bytes. These are archive sizes from signed metadata, not installed filesystem size and not a measurement of the final image-size delta.

## 3. Interpretation and limits

- The 21-package result is a conservative closure resolved from an empty installed-package status. It is not the actual incremental package list for the pinned Python image.
- The 21-package result is not the incremental plan for the pinned Python base. RT-01 subsequently established the exact pinned-base package inventory; RT-03 confirmed `ca-certificates=20250419+deb13u1:all` is already installed and the base-aware incremental CA package delta is zero.
- RT-03's signed-snapshot base-aware APT simulation verified zero upgrades, zero installs, zero removals and zero not-upgraded packages for the approved CA package. This is a metadata/simulation result, not an installation or runtime test.
- The CA-enabled profile provides a Debian system CA trust bundle. It does not replace private/internal CA roots, which should be separately versioned and mounted read-only.
- The existing Python `certifi` package in the locked OpenSearch client dependency graph remains distinct from the Debian system trust store.
- Neither profile has been installed or tested in a container.

## 4. Machine evidence

- Workflow: `.github/workflows/p07-wsc-debian-ca-closure-audit.yml`.
- Resolver: `scripts/p07_wsc_debian_ca_certificates_closure_audit.py`.
- Workflow run: [50654670739](https://github.com/shubinlabs/human-life-architecture/actions/runs/50654670739), conclusion SUCCESS.
- Source commit: `2e2571b02242a9caeb0e331b0d01c21ecf55af88`.
- Job: `156303762409`, all steps completed successfully.
- Machine artifact: [17377835831](https://github.com/shubinlabs/human-life-architecture/actions/runs/50654670739/artifacts/17377835831).
- Artifact SHA-256: `90d7e51b7d22bc36148c197e8dc3f115c733e66c000dc56e61c1e6ac03517182`.
- Artifact includes the full package records and APT simulation logs for both profiles.

The workflow fetched signed repository indexes and pinned public-key metadata only. No `.deb` package archive was downloaded; no package was installed; no image was pulled or built; no container/engine was started; no candidate data was loaded; no benchmark was run.

## 5. Decision status

**Metadata comparison: PASS.**  
**Owner selection of CA variant: APPROVED — Variant B.**  
**Base-aware incremental package delta: CLOSED — ZERO INCREMENTAL CA PACKAGE ACTIONS (RT-03).**

Variant B (include the system CA bundle) adds three packages / 1,770,644 bytes in the conservative empty-status metadata closure and is the more operationally forgiving default. Variant A (omit system CA certificates) remains viable only with explicit CA-file configuration for libpq and an audited trust bundle for each TLS client.

Owner approved Variant B on 2026-12-20: include Debian `ca-certificates=20250419+deb13u1` in the common ARM64 runtime. RT-03 later confirmed that exact package/version is already present in the pinned base, so no incremental CA package installation is required. This approval is limited to the design and metadata pin. Any image pull/build, package installation, provisioning or engine-backed validation requires separate explicit authorization. Revision-007 remains FROZEN / UNCHANGED.


## 6. Owner approval and authorization boundary

On 2026-12-20 the owner explicitly selected Variant B. The system CA bundle is approved for inclusion in the common ARM64 runtime. The 21-package / 9,511,444-byte figure remains an empty-status reference closure, not the base-aware incremental package delta. RT-03 closed that delta at zero after confirming the exact approved CA package is already installed in the pinned base.

This approval does NOT authorize image pull/build, package archive download, package installation, provisioning, container/engine startup, candidate loading, endpoint tests or benchmark execution. Those require separate explicit authorization. Revision-007 remains FROZEN / UNCHANGED.


## 7. Base-aware CA package delta — verified — 2026-12-22

The exact pinned ARM64 base inventory contains `ca-certificates=20250419+deb13u1:all` as installed. A separate APT simulation against the exact RT-01 dpkg status and APT extended_states, using the same signed snapshot `20261219T084158Z`, confirms that the approved package is already present and requires no incremental installation.

- Workflow run [50923438162](https://github.com/shubinlabs/human-life-architecture/actions/runs/50923438162), SUCCESS; base-aware job 157197582817 SUCCESS.
- Initial evidence artifact #17489883794; ZIP SHA-256 `74f196bfb33e6a2abd287883c75d2e26fea92beeea46ac0f1255e7d535d1ea14`.
- Consolidated PR exact-head verification: run #50924070603, job `Verify CA package is already present in the pinned ARM64 base`; artifact #17491121346; ZIP SHA-256 `5cc3cb3bf37054953971b4da4dddd138b73c090b936e0c20cfc3604018e9dd17`.
- Signed metadata: size 160,720 bytes; SHA-256 `c10585ac22c7f617a73d394eea29ba71d0356f350ae973b19043d1b017f80f54`.
- APT summary: `0 upgraded, 0 newly installed, 0 to remove and 0 not upgraded`.
- No .deb payload downloaded, no package installed, and the exact base package-state hashes remained unchanged.

**RT-03 is CLOSED — zero base-aware incremental CA package delta.** The 21-package empty-status closure remains a reference profile, not a base installation plan. RT-07 remains UNKNOWN; runtime recipe NOT BUILD-READY. Revision-007 remains FROZEN / UNCHANGED.
