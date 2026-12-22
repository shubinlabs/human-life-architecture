# P-07 RT-07 — External Build Inputs and Builder Identity Register

**Document ID:** P07-RT07-EXTERNAL-INPUTS-BUILDER-IDENTITY  
**Version:** 1.0.0  
**Date:** 2026-12-22  
**Status:** INPUT CONTRACT DEFINED — EXTERNAL KEY BYTES NOT PRESENTED — ACTUAL BUILDER NOT IDENTIFIED  
**Branch:** `docs/p07-rt07-a-b-inputs-procedure-2026-12-22`  
**Scope:** Documentary/static preparation only. No downloads, package installation, builder bootstrap, parser/frontend invocation, image build, provisioning or runtime operation.

## 1. Decision and boundary

This register consolidates RT-07 pre-build package 1 (external Debian signing inputs) and package 2 (builder identity).

The repository already fixes the two Debian key digests/fingerprints and the BuildKit secret IDs/mount targets. The actual key bytes and the identity of the builder intended for a future build have not been supplied or captured. The GitHub Actions runner used for static CI is not evidence of the future build builder.

**Current disposition:**
- Package 1: INPUT SPECIFIED; exact external files remain NOT PRESENTED.
- Package 2: CAPTURE CONTRACT SPECIFIED; actual builder identity remains NOT RECORDED.
- Overall: NOT BUILD-READY / BUILD NOT AUTHORIZED.

This document does not authorize retrieving or downloading the keys, starting or bootstrapping a builder, pulling any image/frontend, invoking Dockerfile parsing, or building an image. Revision-007 remains FROZEN / UNCHANGED.

## 2. Package 1 — Debian signing-key inputs

### 2.1 Exact required inputs

The current Dockerfile requires two separate BuildKit secrets:

| Purpose | BuildKit secret ID | In-container target | Required SHA-256 | Required primary fingerprint |
|---|---|---|---|---|
| Debian archive | `debian_archive_key` | `/run/secrets/debian-archive.asc` | `6f1d277429dd7ffedcc6f8688a7ad9a458859b1139ffa026d1eeaadcbffb0da7` | `04B54C3CDCA79751B16BC6B5225629DF75B188BD` |
| Debian security archive | `debian_security_key` | `/run/secrets/debian-security.asc` | `844c07d242db37f283afab9d5531270a0550841e90f9f1a9c3bd599722b808b7` | `5E04A1E3223A19A20706E20F9904613D4CCE68C6` |

The existing Dockerfile secret IDs, targets and hashes are authoritative. The local source filenames are operator-defined and must not be committed or written into this register.

### 2.2 Official source candidate and exact source objects

Debian's official `debian-archive-keyring` source package is the authoritative source family for Debian archive signing certificates. The Debian Sources index lists version `2025.1` for Trixie and the source package's `apt-trusted-asc/` directory contains these Trixie-specific objects:

- `apt-trusted-asc/debian-archive-trixie-automatic.asc`
- `apt-trusted-asc/debian-archive-trixie-security-automatic.asc`

Official references:
- Debian Sources package index: https://sources.debian.org/src/debian-archive-keyring/
- Debian Sources 2025.1 tree: https://sources.debian.org/src/debian-archive-keyring/2025.1/
- Trixie key files directory: https://sources.debian.org/src/debian-archive-keyring/2025.1/apt-trusted-asc/
- Debian package metadata: https://packages.debian.org/trixie/debian-archive-keyring

These source paths are the preferred provenance candidate, not yet a verified byte-for-byte acceptance. Before either file is accepted, its bytes must independently match the SHA-256 and primary fingerprint in §2.1. If the official source object does not match either pin, STOP: do not substitute another key, update a digest, or change the Dockerfile/manifest without a new evidence review and owner decision.

### 2.3 Required external-input preflight

For each supplied file, the future authorized operator must record a redacted preflight result containing:

1. source package/version and exact source path or immutable source revision;
2. source retrieval/provenance reference;
3. file byte length;
4. computed SHA-256 equal to §2.1;
5. parsed primary OpenPGP fingerprint equal to §2.1;
6. confirmation that the file is readable by the BuildKit secret mount at mode 0444;
7. confirmation that the bytes remain outside Git, Docker context, logs, CI artifacts and image layers.

The preflight must fail closed on missing files, digest mismatch, fingerprint mismatch, ambiguous/multiple primary keys or unverifiable provenance. Do not place secret bytes or machine-specific secret-store paths in Git, PCS, the manifest, receipt, logs or PR comments.

### 2.4 Package 1 acceptance

Package 1 can be marked CLOSED only when both exact files have been presented through an approved external secret channel and the two independent digest/fingerprint checks have passed. Merely identifying the official Debian source tree does not close the package.

## 3. Package 2 — builder identity

### 3.1 Current evidence boundary

The existing static-contract workflow `.github/workflows/p07-b04-b05-static.yml` runs on GitHub-hosted `ubuntu-latest` to execute Python static checks and generate a metadata-only manifest. It does not select or inspect the future Buildx builder and does not establish BuildKit identity/version. Its runner identity must not be substituted for the actual future build builder.

No local Mac/desktop builder is connected to this work session. No Docker daemon, Buildx builder or BuildKit instance has been inspected or started for this task.

### 3.2 Required builder identity record

Before any separately authorized parser/build step, record the following from the actual builder intended for that operation:

| Field | Required evidence |
|---|---|
| Capture timestamp | UTC timestamp |
| Operator/source | Which host or CI runner supplied the record; do not infer |
| Host/runner identity | Stable host or runner class and OS/architecture |
| Docker CLI | Exact `docker version --format '{{.Client.Version}}'` output |
| Docker Engine | Exact server version, or explicit N/A if the selected driver does not use a Docker Engine endpoint |
| Buildx | Exact `docker buildx version` output |
| Selected builder | Exact builder name from `docker buildx ls` |
| Driver and endpoint | Exact driver; redact credentials and sensitive endpoint components |
| Builder node(s) | Node name, status, endpoint class and supported platforms |
| BuildKit | Exact BuildKit version reported by inspection, plus immutable BuildKit image digest where applicable |
| Target platform | Explicit support for `linux/arm64/v8` |
| Configuration | Relevant non-secret BuildKit configuration and entitlements; record disabled/unavailable fields explicitly |
| Provenance | Raw-output artifact hash and redaction method; no credentials or secret environment values |

The record must describe the builder actually selected for the future build, not merely an installed CLI, a default builder that is not selected, or a generic GitHub runner image.

### 3.3 Safe capture contract

Once the actual host is available and capture is separately authorized, collect read-only identity information without bootstrapping or changing the builder. The intended commands are:

```sh
docker context show
docker version
docker buildx version
docker buildx ls
docker buildx inspect <existing-builder-name>
```

Do not add `--bootstrap`. Do not create, switch, start, restart, update or remove a builder. Do not run `docker build`, `buildx build`, `buildctl build`, image pulls, container commands or provisioning commands as part of identity capture. If inspection would require starting/bootstrapping a BuildKit instance or changing builder state, stop and request separate authorization.

The command list is a future capture specification only; none of these commands was run in this task.

### 3.4 Package 2 acceptance

Package 2 can be marked CLOSED only when a real selected builder has been inspected without bootstrap/state changes and all mandatory fields in §3.2 are recorded and read back. A GitHub Actions static CI run or a version string from an unrelated host is insufficient.

## 4. Combined package status and next inputs

| Package | Required evidence | Current state | What is missing |
|---|---|---|---|
| 1 — External keys | Two exact key files, official provenance, matching SHA-256 and primary fingerprints | INPUT SPECIFIED / NOT CLOSED | Both external file bytes and independent preflight |
| 2 — Builder identity | Selected builder, Buildx/BuildKit versions, driver, node/platform and configuration record | CAPTURE CONTRACT / NOT CLOSED | Access to the actual intended builder and authorized read-only inspection |

The next handoff should provide:
- the two external key files through an approved secret channel, without uploading them to GitHub or this repository; and
- access to the actual intended builder, or a redacted read-only identity capture from that host.

If either input is unavailable, retain the corresponding package as OPEN. Do not fabricate values or treat a template as evidence.

## 5. Verification and downstream boundary

After the missing evidence is supplied, update this register with exact evidence references and hashes, then run the existing static-contract CI on the updated PR head. CI success validates repository-side static contracts only.

Package 3 (Pre-Build Readiness Review) follows only after package 1 and package 2 are closed. Even a successful package 3 review does not authorize Dockerfile frontend pull/parser validation, image or package downloads, APT/uv execution, installation, image build, provisioning, container startup, endpoint tests, candidate load or benchmarks. Each such operation remains subject to separate explicit authorization.

HLA PR #86 remains Draft/Open/Unmerged. No merge, main-branch update or Revision-007 change is part of this work.


## 6. GitHub Actions ARM64 target selection (2026-12-22)

The owner selected GitHub Actions as the intended build environment. For the fixed `linux/arm64/v8` target, `ubuntu-24.04-arm` is documented as the proposed GitHub-hosted ARM64 runner label. This is a proposed execution profile, not evidence of an observed runner or builder instance.

A separate read-only capture procedure is defined in `WS_C_RT07_GITHUB_ACTIONS_ARM64_BUILDER_CAPTURE_PROCEDURE_V1.md` v1.0.0. It captures the actual runner image revision, Docker client/server, Buildx, selected default builder, driver, endpoint class, node/platform and BuildKit version without bootstrap or state changes. The profile expects the existing Docker driver; if another driver is selected or Docker is unavailable, capture must stop rather than create/start/repair a builder.

GitHub-hosted runners are ephemeral. A captured instance is evidence for that run only; any future separately authorized build must repeat the identity capture in the same job and compare against the owner-accepted profile before any build-related operation. The capture procedure has not been run, no capture workflow was added, and Package 2 remains OPEN / NOT RECORDED pending actual read-only evidence and owner review.

This selection does not close Package 1, authorize workflow execution, resolve the Mermaid tool-install caveat, or authorize frontend/image/package downloads, installation, build, provisioning or runtime operations. Overall remains NOT BUILD-READY / BUILD NOT AUTHORIZED.


## 7. GitHub Actions ARM64 builder identity capture — evidence (2026-12-22)

**Status: CAPTURED — PENDING OWNER ACCEPTANCE.** The read-only workflow completed successfully:

- Run: https://github.com/shubinlabs/human-life-architecture/actions/runs/50938910229
- Capture commit: `dde1bc11bf767da5167f798c206fa80d9585b44b`
- Redacted record SHA-256: `c2cbe5c1a8e10e74f76c74e3039aa567c1258c0fe4306b14c4b91c3da339e5a5`
- Runner: `ubuntu-24.04-arm`, GitHub-hosted, ARM64/aarch64, Ubuntu 24.04.5 LTS; image `ubuntu24-arm64` version `20261213.212.1`.
- Docker context: `default`; endpoint transport `unix` (host/path redacted).
- Docker CLI: `28.0.4`, API `1.48`, commit `b8034c0`.
- Docker Engine: `28.0.4`, API `1.48`, commit `6430e49`.
- Buildx: `v0.39.1`, commit `334b63fe2bb0f0e89a8fd067704a0d113f57ec25`.
- Existing selected builder: `default`; driver `docker`; node `default`, status running at capture.
- BuildKit: `v0.20.2`; separate BuildKit image digest is N/A for the Docker driver (Engine-integrated BuildKit).
- Advertised platform includes `linux/arm64`, which satisfies the ARM64 capability check for the fixed `linux/arm64/v8` target.

No builder bootstrap, create/switch/remove, daemon lifecycle operation, image pull, package download/install, build, provisioning or runtime test was performed. The endpoint host/path and raw context metadata were not recorded. The capture identifies one ephemeral runner instance; future separately authorized build jobs must recapture and compare identity in-job.

Two initial capture attempts failed closed due to parser assumptions about where BuildKit version appears in Buildx inspection output. The parser was corrected; the final run above passed. Package 2 evidence is submitted for owner acceptance and is not yet marked CLOSED. Package 1 remains OPEN pending exact Debian key bytes and verification. Package 3 remains NOT STARTED. Overall remains NOT BUILD-READY / BUILD NOT AUTHORIZED.
