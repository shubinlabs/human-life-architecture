# P-07 RT-07 — External Build Inputs and Builder Identity Register

**Document ID:** P07-RT07-EXTERNAL-INPUTS-BUILDER-IDENTITY  
**Version:** 1.1.0  
**Date:** 2026-12-22  
**Status:** PACKAGE 1 CLOSED — PACKAGE 2 CLOSED (OWNER ACCEPTED) — PACKAGE 3 REVIEW COMPLETE — NOT READY  
**Branch:** `docs/p07-rt07-secrets-builder-static-spec-2026-12-22`  
**Scope:** Documentary/static preparation only. No downloads, package installation, builder bootstrap, parser/frontend invocation, image build, provisioning or runtime operation.

## 1. Decision and boundary

This register consolidates RT-07 pre-build package 1 (external Debian signing inputs) and package 2 (builder identity).

The repository fixes the two Debian key digests/fingerprints and BuildKit secret IDs/mount targets. The owner retrieved both official Debian key files locally and verified their byte lengths, SHA-256 values and primary OpenPGP fingerprints against these pins. The owner-authorized read-only GitHub Actions capture also identified the existing ARM64 runner and Docker-driver builder; the owner explicitly accepted that captured profile for Package 2. The captured GitHub-hosted runner is ephemeral, so any future separately authorized build must recapture identity in-job.

**Current disposition:**
- Package 1: CLOSED — both official key files passed byte-length, SHA-256 and primary-fingerprint checks.
- Package 2: CLOSED — actual ARM64 GitHub Actions builder identity captured and explicitly accepted by owner.
- Package 3: REVIEW COMPLETE — NOT READY. The static pre-build review is recorded in `WS_C_RT07_PACKAGE_3_PRE_BUILD_READINESS_REVIEW_V1.md`; operational and parser-validation gates remain open.
- Overall: NOT BUILD-READY / BUILD NOT AUTHORIZED.

The two public signing-key files were retrieved solely for the authorized byte/hash/fingerprint verification. This does not authorize further image/frontend or package downloads, package installation, starting or bootstrapping a builder, Dockerfile parsing, or image building. Revision-007 remains FROZEN / UNCHANGED.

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

These source paths are the preferred provenance candidate, not yet a verified byte-for-byte acceptance. Both official source objects have now been checked locally by the owner. Their exact byte lengths, SHA-256 values and primary fingerprints match §2.1; see §2.5 for the recorded results. No key pin, Dockerfile value or manifest digest was changed.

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

Package 1 is CLOSED for external-input identity verification. The owner retrieved both exact files from the official Debian `debian-archive-keyring` 2025.1 source objects and supplied local verification output. Both byte lengths and SHA-256 values match the pre-existing pins. Both primary OpenPGP fingerprints match the pre-existing pins. The key bytes remain outside Git, PCS, PR attachments, CI artifacts and the Docker build context. Their later delivery to BuildKit must use the separately specified external read-only secret channel; this closure does not assert that a build secret has been provisioned.

### 2.5 Verified key evidence (2026-12-22)

| Official source object | Bytes | SHA-256 | Primary OpenPGP fingerprint | Result |
|---|---:|---|---|---|
| `apt-trusted-asc/debian-archive-trixie-automatic.asc` | 11,861 | `6f1d277429dd7ffedcc6f8688a7ad9a458859b1139ffa026d1eeaadcbffb0da7` | `04B54C3CDCA79751B16BC6B5225629DF75B188BD` | PASS |
| `apt-trusted-asc/debian-archive-trixie-security-automatic.asc` | 11,873 | `844c07d242db37f283afab9d5531270a0550841e90f9f1a9c3bd599722b808b7` | `5E04A1E3223A19A20706E20F9904613D4CCE68C6` | PASS |

The security key fingerprint was inspected with the pre-installed GPG tool during the earlier local check. The automatic key was OpenPGP version 4; its primary fingerprint was calculated from the primary public-key packet using Python standard-library Base64 decoding and SHA-1, because GPG and third-party Python OpenPGP libraries were unavailable on the owner's Mac. No software was installed. This is owner-supplied local verification evidence; the key bytes themselves are intentionally not stored in this repository.

## 3. Package 2 — builder identity

### 3.1 Current evidence boundary

The existing static-contract workflow `.github/workflows/p07-b04-b05-static.yml` runs on GitHub-hosted `ubuntu-latest` to execute Python static checks and generate a metadata-only manifest. It is distinct from the owner-authorized read-only capture on `ubuntu-24.04-arm` recorded in §7. The capture inspected the already selected `default` Docker-driver builder and its Engine-integrated BuildKit without creating, switching, bootstrapping or changing builder state.

No local Mac/desktop builder is connected to this work session. The captured identity is the GitHub-hosted ARM64 runner and its existing Docker-driver builder, not a local Mac builder.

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

The command list is the read-only capture specification. The owner-authorized workflow executed the bounded identity capture and recorded its redacted result in §7; it did not bootstrap or mutate the builder.

### 3.4 Package 2 acceptance

Package 2 is CLOSED following the successful read-only capture in §7 and explicit owner acceptance recorded in the HLA PR #86 discussion. The acceptance is limited to Package 2 identity evidence. The ephemeral runner identity must be recaptured and compared in any future separately authorized build job.

## 4. Combined package status and next inputs

| Package | Required evidence | Current state | What is missing |
|---|---|---|---|
| 1 — External keys | Official source provenance, matching byte lengths, SHA-256 and primary fingerprints | CLOSED | Future BuildKit secret delivery remains a separate operational prerequisite |
| 2 — Builder identity | Selected builder, Buildx/BuildKit versions, driver, node/platform and configuration record | CLOSED — OWNER ACCEPTED | Recapture/compare in any future separately authorized build job |
| 3 — Pre-Build Readiness Review | Static review after Packages 1 and 2 closure | REVIEW COMPLETE — NOT READY | Resolve secure BuildKit secret delivery, in-job builder recapture/configuration evidence and separately authorized parser validation |

Packages 1 and 2 have their required identity evidence and owner acceptance. Package 3 Pre-Build Readiness Review is complete with a NOT READY outcome, documented in §8. The review does not authorize any build-related operation.

## 5. Verification and downstream boundary

After the missing evidence is supplied, update this register with exact evidence references and hashes, then run the existing static-contract CI on the updated PR head. CI success validates repository-side static contracts only.

Package 3 (Pre-Build Readiness Review) is complete with unresolved operational/validation gates. Even a successful review does not authorize Dockerfile frontend pull/parser validation, image or package downloads, APT/uv execution, installation, image build, provisioning, container startup, endpoint tests, candidate load or benchmarks. Each such operation remains subject to separate explicit authorization.

HLA PR #86 remains Draft/Open/Unmerged. No merge, main-branch update or Revision-007 change is part of this work.


## 6. GitHub Actions ARM64 target selection (2026-12-22)

The owner selected GitHub Actions as the intended build environment. For the fixed `linux/arm64/v8` target, `ubuntu-24.04-arm` is documented as the proposed GitHub-hosted ARM64 runner label. This is a proposed execution profile, not evidence of an observed runner or builder instance.

A separate read-only capture procedure is defined in `WS_C_RT07_GITHUB_ACTIONS_ARM64_BUILDER_CAPTURE_PROCEDURE_V1.md` v1.0.0. It captures the actual runner image revision, Docker client/server, Buildx, selected default builder, driver, endpoint class, node/platform and BuildKit version without bootstrap or state changes. The profile expects the existing Docker driver; if another driver is selected or Docker is unavailable, capture must stop rather than create/start/repair a builder.

GitHub-hosted runners are ephemeral. A captured instance is evidence for that run only; any future separately authorized build must repeat the identity capture in the same job and compare against the owner-accepted profile before any build-related operation. The capture procedure was executed through the owner-authorized read-only workflow. The final capture is recorded in §7 and Package 2 is CLOSED following explicit owner acceptance. The runner is ephemeral; any future separately authorized build must recapture identity in-job.

This selection does not close Package 1, authorize workflow execution, resolve the Mermaid tool-install caveat, or authorize frontend/image/package downloads, installation, build, provisioning or runtime operations. Overall remains NOT BUILD-READY / BUILD NOT AUTHORIZED.


## 7. GitHub Actions ARM64 builder identity capture — evidence (2026-12-22)

**Status: CAPTURED — OWNER ACCEPTED.** The read-only workflow completed successfully:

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

Two initial capture attempts failed closed due to parser assumptions about where BuildKit version appears in Buildx inspection output. The parser was corrected; the final run above passed. The owner explicitly accepted the captured profile for Package 2; Package 2 is CLOSED. Package 1 is CLOSED after both key files passed local byte-length, SHA-256 and primary-fingerprint checks (§2.5). Package 3 review is complete with a NOT READY outcome; see §8. Overall remains NOT BUILD-READY / BUILD NOT AUTHORIZED.


## 8. Package 3 — Pre-Build Readiness Review (2026-12-22)

**Review outcome: COMPLETE — NOT READY.** The review is static/read-only and is bound to pre-review HLA HEAD `2b56b38dbdbc4b5fa1d380e17ea3a3e12cc2c508`, PR #86. It does not authorize or perform Dockerfile frontend/parser validation, image or package downloads, installation, build, provisioning, container startup, endpoint/runtime tests, candidate loads or benchmarks.

- B-01 through B-04: PASS at static specification/source level only; no runtime or Dockerfile parser validation is implied.
- B-05: PASS — STATIC MANIFEST VALIDATION. The standard-library verifier applies every keyword used by the committed manifest schema, checks project cross-field bindings, and in CI binds exact HEAD, generator bytes, input bytes/sizes and Git blob IDs. The build receipt remains uncreated.
- Package 1: PASS — key bytes were owner-verified locally against the pinned sizes, SHA-256 values and primary fingerprints. BuildKit secret delivery is not provisioned or demonstrated.
- Package 2: PASS — the actual GitHub-hosted ARM64 Docker-driver builder profile was captured and owner-accepted. The runner is ephemeral; identity must be recaptured and compared inside any future separately authorized build job. The capture does not fully record all BuildKit configuration/entitlement details listed in the broader identity requirements.
- Build-context manifest: generated for the exact reviewed commit by static CI. Artifact ZIP SHA-256: `8f546779d5ad71e671ca6fb0a5d107233710aae9f875f2e7eb856a34db041d1e`; artifact ID `17498857242`. The artifact itself was not downloaded or inspected during this review.
- Dockerfile frontend/parser: NOT VERIFIED. Validation would require obtaining/invoking the pinned frontend, which remains outside the current authorization boundary.
- Runtime security: image declares non-root UID/GID `10001:10001`; read-only root filesystem, capability drop, no-new-privileges, private network, egress restriction and read-only runtime secret mounts remain deployment/runtime configuration controls requiring a future launch profile and verification.

**Blocking items before any build-readiness claim:**
1. Establish a secure, ephemeral BuildKit secret-delivery mechanism for both verified Debian keys and prove the preflight without exposing bytes or source paths.
2. In the actual future build job, recapture and compare the selected runner/builder identity; record relevant BuildKit configuration and entitlements.
3. Validate the generated context-manifest instance against the complete B-05 schema (or add an equivalent fail-closed structural/semantic verifier).
4. Obtain separate explicit authorization for Dockerfile frontend/parser validation; do not fetch or invoke it before that authorization.
5. Keep runtime deployment controls and candidate launch arguments in a separately reviewed launch profile; do not infer them from the shared dependency image.

Exact-head CI on the reviewed commit:
- RT-02 package manifest run [#50942416235](https://github.com/shubinlabs/human-life-architecture/actions/runs/50942416235): SUCCESS.
- B-04/B-05 static contracts run [#50942416412](https://github.com/shubinlabs/human-life-architecture/actions/runs/50942416412): SUCCESS; all static-contract steps completed, including six synthetic APT tests, selected schema sanity checks, static Dockerfile/context checks, register invariants and manifest artifact generation/upload. No Dockerfile parser/build ran.
- Mermaid validation run [#50942416397](https://github.com/shubinlabs/human-life-architecture/actions/runs/50942416397): SUCCESS; detector passed and renderer/install job was skipped on the exact reviewed HEAD.

**Disposition:** Package 3 review is complete, but the result is **NOT BUILD-READY / BUILD NOT AUTHORIZED**. Package 3 review completion does not authorize any build-related operation. Revision-007 remains **FROZEN / UNCHANGED**.


### 8.1. B-05 manifest-instance validator — verified 2026-12-22

- Validator: `scripts/p07/validate_wsc_build_context_manifest.py` (Python Standard Library only).
- Tests: `tests/p07/test_validate_wsc_build_context_manifest.py`; all synthetic tests passed as part of the static CI unit-test suite.
- Exact-head static CI run [#50944399945](https://github.com/shubinlabs/human-life-architecture/actions/runs/50944399945) on `f312e83c26209dad27e8c170b4eb6205fa1d8983`: SUCCESS.
- The generated manifest passed schema-instance validation, exact allow-list and cross-field semantics, clean-checkout/HEAD binding, generator SHA-256, input byte size/SHA-256 and Git blob SHA checks.
- Manifest artifact ID: `17499431710`; artifact ZIP digest: `sha256:52e9403888c7fdb526c544787801f3cac60c179678097a0c26c21e3443c72f83`. Artifact was not downloaded or inspected.
- No downloads, installations, Dockerfile parser/frontend invocation, image build or runtime operations occurred.


## 9. Static continuation — secret delivery and builder evidence (2026-12-22)

Owner decision: **GitHub Actions Environment secrets accepted as the target static provider**. This decision authorizes documentation/specification only; it does not authorize creating an Environment, adding or changing secret values, executing a preflight, or exposing values to any workflow.

- Secret delivery contract: `WS_C_RT07_BUILDKIT_SECRET_DELIVERY_STATIC_SPEC_V1.md` v1.0.0.
- Builder configuration/entitlements evidence contract: `WS_C_RT07_BUILDER_CONFIGURATION_AND_ENTITLEMENTS_SPEC_V1.md` v1.0.0.
- Environment secret names, BuildKit IDs, mount targets, exact byte lengths, SHA-256 values and primary fingerprints are bound to the already accepted Package 1 pins.
- Future preflight is fail-closed: exact Base64 decode, byte length, SHA-256, primary fingerprint, file type/permissions and exclusion from checkout/context; no secret values, Base64, paths or environment dumps in evidence.
- Future in-job builder capture must occur on the same ephemeral runner/job as any separately authorized build, before Environment secrets are exposed. It must bind workflow provenance, runner image, Docker client/Engine, Buildx, selected builder/driver/nodes, BuildKit, platforms, safely observable configuration and entitlements.
- Docker-driver limitation is explicit: complete effective BuildKit configuration/daemon entitlement state may be `NOT_EXPOSED`. Unknown is not equivalent to disabled; required unknowns fail closed.
- No Environment or secrets were provisioned; no secret was accessed/transmitted; no builder recapture/configuration command was run.

**Current open gates:** operational secret delivery/preflight OPEN; same-job builder recapture/configuration comparison OPEN; Dockerfile frontend/parser validation NOT VERIFIED; runtime launch profile OPEN; build receipt NOT CREATED.

Package 1 remains CLOSED for key identity only. Package 2 remains CLOSED — OWNER ACCEPTED for the historical capture only. Package 3 remains REVIEW COMPLETE — NOT READY. Overall remains NOT BUILD-READY / BUILD NOT AUTHORIZED. No downloads, installations, parser invocation, builder bootstrap, build, provisioning, container startup or runtime tests. `main` unchanged; Revision-007 FROZEN / UNCHANGED.
