# P-07 WS-C — RT-07 Package 3 Pre-Build Readiness Review

**Document ID:** P07-WS-C-RT07-PACKAGE-3-READINESS-REVIEW  
**Version:** 1.1.0  
**Date:** 2026-12-22  
**Status:** REVIEW COMPLETE — NOT READY  
**Reviewed repository:** `shubinlabs/human-life-architecture`  
**PR:** [#86](https://github.com/shubinlabs/human-life-architecture/pull/86)  
**Reviewed pre-review HEAD:** `2b56b38dbdbc4b5fa1d380e17ea3a3e12cc2c508`  
**Base:** `main` at `6c25a0bff2ecfbc62ed0dacaa25403614931fb29`

## 1. Purpose and authorization boundary

Package 3 was started under the owner's explicit instruction on 2026-12-22. This is a pre-build readiness review of existing source, specifications, external-input evidence, builder identity evidence, context policy and exact-HEAD static CI.

The review does **not** authorize or perform:
- Dockerfile frontend retrieval or parser invocation;
- base image, image-layer, package-index, package-archive or installer downloads;
- APT or uv execution, package installation or provisioning;
- image build, builder bootstrap/mutation, container/engine startup;
- endpoint/runtime tests, candidate loads or benchmarks;
- merge of PR #86, PR #79 or PCS PR #8; changes to `main`;
- changes to Revision-007.

Revision-007 remains **FROZEN / UNCHANGED**.

## 2. Review inputs and evidence

The review inspected:
- `Dockerfile` and `Dockerfile.dockerignore`;
- B-01, B-02, B-03 and B-04 static specifications;
- B-05 manifest and receipt schemas and specification;
- RT-07 external-input/builder register and ARM64 builder capture procedure;
- RT-07A/RT-07B evidence package and canonical runtime recipe;
- APT solver guard, synthetic unit tests and exact-commit manifest generator;
- exact-head GitHub Actions status and static-contract job steps.

### Exact-head CI

| Workflow | Run | Result | Review interpretation |
|---|---:|---|---|
| P-07 RT-02 package manifest | [50942416235](https://github.com/shubinlabs/human-life-architecture/actions/runs/50942416235) | SUCCESS | Deterministic package manifest check |
| P-07 B-04/B-05 static contracts | [50942416412](https://github.com/shubinlabs/human-life-architecture/actions/runs/50942416412) | SUCCESS | Synthetic APT tests, schema JSON parse/selected invariants, static Dockerfile/context checks, RT-07 register invariants and manifest generation |
| HLA Mermaid validation | [50942416397](https://github.com/shubinlabs/human-life-architecture/actions/runs/50942416397) | SUCCESS | Change detector passed; render/install job skipped |

B-04/B-05 run #50942416412 completed its static-contract job steps successfully. It did not invoke a Dockerfile parser or build. Its generated manifest artifact:
- Name: `p07-wsc-build-context-manifest`
- Artifact ID: `17498857242`
- Artifact ZIP SHA-256: `8f546779d5ad71e671ca6fb0a5d107233710aae9f875f2e7eb856a34db041d1e`
- Bound head: `2b56b38dbdbc4b5fa1d380e17ea3a3e12cc2c508`

The artifact was not downloaded or inspected during this review; the artifact metadata and successful generation/upload step are the evidence used here.

## 3. Gate assessment

| Gate | Result | Finding |
|---|---|---|
| Package 1 — Debian key identity | PASS — owner-verified | Both exact key files have matching byte lengths, SHA-256 values and primary OpenPGP fingerprints. Key bytes remain outside Git/CI/context. |
| Package 2 — builder identity | PASS — owner-accepted | Existing GitHub-hosted ARM64 runner and Docker-driver builder were captured read-only and explicitly accepted. The runner is ephemeral. |
| B-01 — Python environment | PASS — static | Exact Python/base/venv path, same-path stage transfer, runtime PATH and interpreter entrypoint are represented in the Dockerfile and specification. |
| B-02 — wheel-only install | PASS — static | uv 0.10.0 archive/sidecar pins, exact locked invocation, no-build/no-cache and hash policy are specified. Lock inspection records 67 hashed wheel artifacts and ARM64/CPython 3.13-compatible wheels for all 15 third-party dependencies. The exact final invocation has not been run in the pinned image. |
| B-03 — APT and cleanup | PASS — static | Exact ten-package RT-02 manifest binding, key SHA checks, signed snapshot sources, solver-plan guard and same-RUN cleanup are represented. No APT operation was executed in this review. |
| B-04 — Dockerfile and context | PASS — static source review | Pinned base/frontend, two stages, solver guard, default-deny Dockerfile-specific allow-list and `/opt/venv`-only transfer are present. No parser/frontend validation was run. |
| B-05 — schemas/context manifest | PASS — STATIC VALIDATION | Standard-library verifier applies every keyword used by the committed manifest schema, rejects unsupported keywords, enforces exact allow-list/cross-field pins, and binds exact HEAD, generator, input bytes and Git blob IDs in CI. No build receipt exists. |
| External BuildKit secret delivery | NOT READY | Owner-verified key bytes exist outside the repository, but no runner/BuildKit secret injection or preflight in the actual build environment is demonstrated. |
| Builder configuration completeness | PARTIAL | Captured profile identifies runner, Docker/Buildx/BuildKit versions, driver, node and ARM64 platform. Detailed BuildKit configuration/entitlements and a raw-output evidence artifact are not fully represented. Future build must recapture in-job. |
| Dockerfile parser/frontend validation | NOT VERIFIED | Pinned frontend is identified, but parser invocation would require frontend retrieval. It was not performed under the current boundary. |
| Runtime hardening and candidate launch | NOT VERIFIED | Image declares UID/GID 10001:10001. Read-only root filesystem, dropped capabilities, no-new-privileges, private network, egress controls and secret mounts are runtime/deployment controls; candidate launch arguments are separately owned. No runtime profile or test is accepted here. |
| Build receipt / image / runtime | NOT PRESENT / NOT AUTHORIZED | No image digest, build receipt, SBOM/provenance output or runtime evidence exists. |

## 4. Findings requiring resolution before a build-readiness claim

1. **Secret delivery:** define and test an ephemeral read-only BuildKit secret source for both verified Debian keys. Preflight must verify hashes without exposing bytes or machine-specific paths.
2. **Builder recapture:** recapture the actual selected runner/builder in the same future build job, compare against the accepted profile, and record relevant BuildKit configuration and entitlements. The current captured GitHub-hosted runner is not a durable identity.
3. **Manifest validation — RESOLVED AT STATIC LEVEL:** exact-head CI now validates the generated instance against every keyword used by the committed schema and applies cross-field/checkout bindings. The build receipt remains a future post-build artifact.
4. **Parser validation:** Dockerfile syntax/frontend validation remains unperformed. It requires separate explicit authorization before any frontend retrieval/invocation.
5. **Runtime deployment profile:** keep container security controls and candidate-specific command/module arguments in the owning launch profile. They are not all enforced by the shared dependency Dockerfile.

These findings do not require changing the approved pins or Revision-007. No package or image operation is needed to document them.

## 5. Decision

**Package 3: REVIEW COMPLETE — NOT READY.**

The review confirms that Packages 1 and 2 are closed and accepted, B-01 through B-04 are complete at the static specification/source level, and B-05 contracts plus exact-commit manifest generation exist. It also identifies remaining operational and validation gaps.

Overall status remains:

- **NOT BUILD-READY**
- **BUILD NOT AUTHORIZED**
- PR #86 remains Draft / Open / Unmerged
- `main` remains unchanged
- Revision-007 remains FROZEN / UNCHANGED

Completion of this review is not authorization for frontend/image/package downloads, installations, provisioning, build, container startup, endpoint/runtime tests, candidate loads or benchmarks. Each operation requires separate explicit owner authorization.


## 6. B-05 manifest validator remediation (2026-12-22)

A separate feature branch `fix/p07-b05-manifest-instance-validator-2026-12-22` adds `scripts/p07/validate_wsc_build_context_manifest.py` and synthetic tests. The verifier is Python Standard Library only, applies all keywords used by the manifest schema, rejects unsupported schema keywords, enforces project-specific cross-field constraints and can bind the manifest to the clean checkout, exact HEAD, generator bytes, input bytes and Git blob IDs.

The static workflow now runs the verifier after exact-commit manifest generation and before artifact upload. CI trigger paths include the validator and its tests. No external schema validator, package installation, network access, Docker frontend, image pull, build or runtime operation is used.

Disposition remains **B-05 IMPLEMENTED — EXACT-HEAD CI PENDING** until the new branch's tests and manifest verification pass. This remediation does not change Package 3's overall **NOT BUILD-READY / BUILD NOT AUTHORIZED** result or authorize any prohibited operation.


## 7. B-05 remediation — exact-head verification passed (2026-12-22)

HLA PR #89 adds:
- `scripts/p07/validate_wsc_build_context_manifest.py`: fail-closed standard-library schema-instance validator for every keyword used by the committed B-05 manifest schema, plus project cross-field semantics.
- `tests/p07/test_validate_wsc_build_context_manifest.py`: positive and negative synthetic tests, included in the existing unittest discovery.
- Static CI integration after exact-commit manifest generation and before artifact upload, with `--verify-working-tree`.

Exact-head P-07 B-04/B-05 static contracts run [#50944399945](https://github.com/shubinlabs/human-life-architecture/actions/runs/50944399945) on `f312e83c26209dad27e8c170b4eb6205fa1d8983`: **SUCCESS**. The unit-test step passed; manifest generation passed; the generated instance passed schema, semantic, clean-checkout/HEAD, generator digest, input byte/size and Git blob checks; artifact upload passed.

Artifact ID: `17499431710`; artifact ZIP digest: `sha256:52e9403888c7fdb526c544787801f3cac60c179678097a0c26c21e3443c72f83`. The artifact was not downloaded or inspected.

B-05 is now **PASS — STATIC MANIFEST VALIDATION**. This closes the specific manifest-instance validation gap only. Package 3 remains **REVIEW COMPLETE — NOT READY** because BuildKit secret delivery, future in-job builder configuration/entitlement evidence and separately authorized Dockerfile frontend/parser validation remain unresolved. Runtime launch controls remain outside this static review.


## 8.2 Static continuation — BuildKit secret delivery and builder evidence (2026-12-22)

The owner accepted GitHub Actions Environment secrets as the target static secret provider. Two companion specifications were added:

- `WS_C_RT07_BUILDKIT_SECRET_DELIVERY_STATIC_SPEC_V1.md` v1.0.0 — dedicated protected Environment, two Base64 transport values, exact byte/hash/fingerprint preflight, out-of-context temporary files, BuildKit secret-only transfer, redacted evidence and cleanup.
- `WS_C_RT07_BUILDER_CONFIGURATION_AND_ENTITLEMENTS_SPEC_V1.md` v1.0.0 — same-job recapture, workflow/runner provenance, Docker/Buildx/BuildKit identity, node/platform, safely observable configuration and entitlements, explicit NOT_EXPOSED semantics and fail-closed comparison.

This work is specification/documentation only. No GitHub Environment or secret was provisioned or changed. No secret value was accessed or transmitted. No workflow was executed for preflight or recapture. No builder configuration was inspected or changed.

Updated gate disposition:

| Gate | Current result | Evidence / remaining action |
|---|---|---|
| B-05 manifest validation | PASS — STATIC | Exact-head validator and CI remain accepted |
| BuildKit secret delivery | STATIC DESIGN COMPLETE — OPERATIONAL OPEN | Provider and contract defined; protected Environment, values and preflight not provisioned/performed |
| Builder identity | Package 2 CLOSED — OWNER ACCEPTED | Historical capture accepted; future same-job recapture remains OPEN |
| Builder configuration/entitlements | SPECIFIED — NOT CAPTURED | Docker-driver effective BuildKit config may be NOT_EXPOSED; required unknowns fail closed |
| Dockerfile frontend/parser validation | NOT VERIFIED | Separate explicit authorization remains required before retrieval/invocation |
| Runtime launch profile | OPEN | Candidate launch and deployment controls remain separate |
| Build receipt | NOT CREATED | Requires a future separately authorized build |

**Package 3 remains REVIEW COMPLETE — NOT READY. Overall remains NOT BUILD-READY / BUILD NOT AUTHORIZED.** This static continuation does not authorize secret provisioning, workflow execution, downloads, installations, parser invocation, builder bootstrap, build, provisioning, container startup, runtime tests, merge or changes to `main`. Revision-007 remains FROZEN / UNCHANGED.
