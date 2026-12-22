# WS-C — RT-07 Non-Build Secret Preflight Operational Admission Review

**Document ID:** P07-WS-C-RT07-NONBUILD-PREFLIGHT-ADMISSION-REVIEW  
**Version:** 1.1.0 · **Date:** 2026-12-22  
**Status:** ADMISSION NOT READY — STATIC REVIEW ONLY  
**Reviewed HLA main baseline:** `130302a1dcf87cf847fb531a37d4758cc6b9c140` (PR #91 merge)  
**Reviewed PR #96 head:** `1156cb0cc5d4a7b57e2e9f0ef21cc0e0a6ae4b0e`

## 1. Purpose and decision

This review updates the prior admission assessment against the actual state after PR #91 was merged and the dedicated workflow proposal was implemented in PR #96.

**Decision: NOT READY FOR OPERATIONAL ADMISSION.** The documentary design is integrated into canonical `main`; the dedicated workflow and its static guards are present in PR #96 and have successful exact-head static CI. These facts close the earlier design/implementation gaps, but they do not establish the live GitHub Environment protection policy, actual-key compatibility, or authorization to execute the workflow.

The non-build preflight has one narrow purpose: verify in memory that the two values supplied by the protected GitHub Environment match the accepted transport, byte-length, SHA-256 and primary OpenPGP fingerprint pins. It does not test BuildKit delivery, file mounts, builder identity, Dockerfile parsing, image construction or runtime behavior.

This document is a readiness assessment and authorization boundary. It does not authorize a workflow dispatch, preflight execution, build or runtime operation.

## 2. Current repository and continuity state

| Item | Current state | Evidence / boundary |
|---|---|---|
| HLA PR #91 | CLOSED / MERGED | Merge commit `130302a1dcf87cf847fb531a37d4758cc6b9c140`; first parent `83c7dd9e5c46b7fc8f9dc2c3278d022ac618df8d`; second parent PR #91 head `2bfcee5d8d78aec80b71cbdd9b6888a06f15b2ba`; GitHub signature verification reported valid |
| HLA canonical `main` | Contains PR #91 merge | Main pointer was read back at the merge SHA |
| HLA PR #96 | OPEN / DRAFT / UNMERGED | Base is `docs/p07-rt07-nonbuild-preflight-admission-review-2026-12-22`; head is `feat/p07-rt07-preflight-workflow-guard-final-2026-12-22` at `1156cb0cc5d4a7b57e2e9f0ef21cc0e0a6ae4b0e` |
| PR #96 exact-head static CI | TWO SUCCESSFUL RUNS | Runs `50960507370` and `50960508283`, both on the exact head SHA; both predate the PR #91 merge |
| Dedicated preflight workflow | PROPOSED IN PR #96; NOT RUN | `.github/workflows/p07-rt07-secret-preflight.yml`; no dispatch or execution is evidenced |
| GitHub Environment | CREATED AS `rt07-build-secrets` | Existence/name are recorded; actual protection rules, allowed refs and reviewer configuration have not been independently verified in this review |
| Environment secrets | TWO SECRET NAMES PROVISIONED | `RT07_DEBIAN_ARCHIVE_KEY_B64` and `RT07_DEBIAN_SECURITY_KEY_B64`; secret values were not read, copied or exposed in this review |
| PCS continuity | PR #91 merge recorded | PCS commit `4a7a289820602e31c3eaf9289f44727094c4ca49`; read-back verified in `HLA/CHAT_HANDOFF.md`; PCS commit was reported unsigned |

PR #91's accepted non-build preflight specification is now integrated into `main`. PR #96 remains a separate draft proposal and has not been merged. The current PR #96 base is an intermediate documentation branch; this review update does not change PR #96's base or head.

## 3. Immutable input bindings

The two pinned inputs remain:

| Input | Environment name | Bytes | SHA-256 | Primary fingerprint | BuildKit ID / target |
|---|---|---:|---|---|---|
| Archive key | `RT07_DEBIAN_ARCHIVE_KEY_B64` | 11,861 | `6f1d277429dd7ffedcc6f8688a7ad9a458859b1139ffa026d1eeaadcbffb0da7` | `04B54C3CDCA79751B16BC6B5225629DF75B188BD` | `debian_archive_key` → `/run/secrets/debian-archive.asc` |
| Security key | `RT07_DEBIAN_SECURITY_KEY_B64` | 11,873 | `844c07d242db37f283afab9d5531270a0550841e90f9f1a9c3bd599722b808b7` | `5E04A1E3223A19A20706E20F9904613D4CCE68C6` | `debian_security_key` → `/run/secrets/debian-security.asc` |

The repository-side specifications and manifest/guard code carry these pins and identifiers. The Environment and two secret names have been provisioned, but this review does not read secret values or claim that the live values pass verification. Repository consistency and secret-name provisioning are not proof of actual-key compatibility.

## 4. Static implementation and CI evidence

### 4.1 Workflow structure in PR #96

Static inspection of PR #96's patch found a dedicated workflow with these properties:

- `workflow_dispatch` is its only declared trigger.
- The required boolean `owner_approved` input defaults to `false`.
- The job condition requires both `owner_approved == true` and `github.ref == refs/heads/main`.
- The job references the `rt07-build-secrets` Environment.
- The workflow and job declare empty permissions.
- There is one job and one secret-consuming step; the two secret values are mapped only into that step's environment.
- The verifier is embedded in a Python heredoc; no checkout or third-party action is used.
- The workflow contains no declared network access, package installation, build operation, artifact upload or cache operation.

These are source-level findings. They do not prove GitHub's live Environment protection configuration or that a dispatch can or should be performed.

### 4.2 Static guards

PR #96 adds:

- `scripts/p07/check_rt07_preflight_workflow.py` — checks workflow shape, manual-only trigger, default-false approval input, main-ref gate, one-job/one-step boundary, exact secret references, embedded-verifier synchronization and Environment allowlist;
- `tests/p07/test_rt07_preflight_workflow.py` — synthetic tests for these workflow invariants;
- updates to `.github/workflows/p07-b04-b05-static.yml` to run the new guard and tests.

The workflow guard permits the protected Environment reference only in the dedicated preflight workflow and the separately scoped future build workflow. This is a repository-side static allowlist, not a substitute for inspecting GitHub Environment settings.

### 4.3 Exact-head CI

Two exact-head static CI runs on PR #96 HEAD `1156cb0cc5d4a7b57e2e9f0ef21cc0e0a6ae4b0e` reported SUCCESS:

- `50960507370`
- `50960508283`

The reported static checks include synthetic verifier tests, verifier AST boundary, preflight workflow/Environment guard, B-05 schemas, Dockerfile/context policy, register validation and manifest generation/validation.

Both runs occurred before PR #91 was merged. They are exact-head results for the then-current PR #96 head, but they are not post-merge reruns against the updated canonical-main ancestry. The dedicated secret-preflight workflow itself was not dispatched or executed. These CI results are static/synthetic evidence only; they are not a real-secret verification or build/runtime result.

### 4.4 Verifier limitations

The verifier is a narrow standard-library parser/fingerprint extractor, not a complete OpenPGP certificate validator. Its parser intentionally rejects unsupported packet-length forms, including partial body lengths. Synthetic fixtures exercise its accepted and rejected cases. The actual two pinned Debian key files have not been run through this verifier in an authorized preflight.

A successful static test therefore proves neither actual-key compatibility nor operational correctness of the protected Environment.

## 5. Admission gate assessment

| Gate | Current assessment | Evidence / closure required |
|---|---|---|
| Accepted design and companion delivery specification | PASS — DOCUMENTARY | PR #91 is merged; its design remains bounded to non-build verification |
| Immutable pin consistency | PASS — REPOSITORY CROSS-CHECK | §3; does not establish live secret values |
| Environment existence and secret-name provisioning | RECORDED AS COMPLETE | Environment `rt07-build-secrets` and the two secret names are recorded as provisioned; no secret values read |
| Live Environment protection / allowed refs / reviewers | NOT VERIFIED | Inspect actual GitHub Environment configuration before any dispatch |
| Synthetic verifier and fail-closed coverage | PASS — SYNTHETIC ONLY | Static CI; actual pinned Debian key files remain untested |
| Dedicated no-checkout workflow proposal | PASS — STATIC IMPLEMENTATION IN PR #96 | Workflow source inspected; PR remains Draft/Open/Unmerged |
| Embedded verifier matches tested module | PASS — STATIC GUARD | Byte-for-byte source synchronization is enforced by the added guard and CI |
| Workflow permissions, trigger and secret-step boundary | PASS — STATIC REVIEW | Source-level properties only; no live execution |
| Exact workflow revision on default branch | NOT MET | PR #96 is unmerged; the workflow is not yet present on canonical `main` |
| Post-PR-91 exact-head static CI | NOT AVAILABLE | Existing exact-head runs predate PR #91 merge; rerun only through normal authorized CI after the branch/base state is deliberately updated |
| Actual-key compatibility | NOT VERIFIED | Requires the separately authorized non-build preflight |
| Exact execution approval | NOT GRANTED | Requires a separate explicit owner decision for exact workflow revision, repository, ref and one run |
| Build authorization | NOT GRANTED | Independent decision; a preflight PASS cannot imply it |

**Overall: OPERATIONAL ADMISSION NOT READY.** The earlier missing workflow implementation and source-synchronization proof are now addressed at the static proposal level. The live operational gates and execution authorization remain open.

## 6. Design and operational boundaries

### 6.1 Protected Environment consumer policy

The approved model is one protected Environment, `rt07-build-secrets`, with exactly two permitted consumer workflows/jobs:

1. the dedicated non-build preflight job;
2. a separately authorized future build job.

No other workflow/job may reference it. PR #96 adds a repository-side static allowlist for those paths. The actual GitHub Environment protection rules, allowed refs and reviewer settings remain unverified and must be inspected before execution. The future build job remains independently gated and is not authorized by this review.

### 6.2 Manual dispatch boundary

The workflow is currently proposed only in PR #96's feature branch. A `workflow_dispatch` workflow must be present on the repository's default branch to be manually dispatched. Therefore, the workflow's merge to the default branch is a separate prerequisite and requires a separate explicit owner authorization. A merge would not authorize execution.

Even after that prerequisite, a dispatch requires a separate approval for the exact workflow revision, repository, ref and one run. The default-false input and main-ref condition are additional workflow guards, not substitutes for owner authorization or Environment protection.

### 6.3 Scope of a future non-build preflight

If all admission gates are closed and the owner separately authorizes the exact run, the preflight may only:

1. execute the dedicated verifier for the explicitly authorized repository, workflow revision and ref;
2. receive the two Base64 values from the approved Environment only in the single in-memory verification step;
3. verify presence, ASCII/canonical Base64, decoded byte length, SHA-256, armor structure/checksum where present, supported primary v4 public-key packet structure and expected primary fingerprint;
4. require both inputs to pass; any failure or ambiguity returns FAIL / NOT VERIFIED;
5. emit only sanitized status labels/categories and retain run metadata plus sanitized result.

It must not write values or decoded bytes to disk; print, serialize, upload, cache, persist or expose them in outputs/arguments; invoke GPG, OpenSSL, Docker, Buildx, BuildKit, APT, uv or another external executable; use checkout, third-party actions, network or package managers; inspect/configure/bootstrap/mutate a builder; retrieve or invoke a Dockerfile frontend/parser; perform BuildKit secret mounts; download/install packages; provision resources; build images; start containers; or run runtime tests.

A PASS proves only that the two values supplied to that exact Environment/workflow run match the accepted pins. It does not prove BuildKit delivery, builder identity/configuration, Dockerfile validity, image buildability or runtime safety.

### 6.4 Boundary from later build-related work

Do not conflate this in-memory non-build verification with the separate future build-job secret-delivery preflight. File staging, ephemeral key files, BuildKit secret mounts, builder inspection/recapture, frontend/parser retrieval, downloads, package installation, provisioning, image builds, container startup and runtime tests are outside this review and require separate scoped authorization.

## 7. Independent owner authorizations

No approval is inferred from another. Current status:

| Decision | Exact scope | Current status |
|---|---|---|
| A. Resolve design conflicts | One protected Environment with exactly two consumers; embedded verifier and byte-for-byte source guard | APPROVED by owner on 2026-12-22; reflected in PR #91 and PR #96 |
| B. Create/configure Environment | Environment name, allowed refs, protection/reviewer settings and permitted consumer workflows/jobs | Environment and secret names are recorded as provisioned; live configuration remains NOT VERIFIED |
| C. Provision secrets | The two named secret values, without readback/exposure | Provisioning recorded as complete; values not read or verified in this review |
| D. Merge workflow to default branch | Exact workflow PR/commit | NOT AUTHORIZED |
| E. Execute non-build preflight | Exact workflow revision, repository, ref and one dispatch | NOT AUTHORIZED |
| F. Build-related operations | Builder recapture, file staging, BuildKit delivery, frontend/parser, downloads/installations, provisioning and image build as individually scoped | NOT AUTHORIZED |

The owner may authorize one decision without authorizing any later row. A preflight PASS is evidence for that run only and is not build authorization.

## 8. Next work

1. Complete a read-only inspection of the live GitHub Environment protection rules, allowed refs and reviewers; record only configuration metadata, never secret values.
2. Decide whether to update PR #96's base to canonical `main`; before and after any separately authorized base change, verify exact diff, ancestry and exact-head CI state.
3. If the PR is later accepted for integration, obtain a separate explicit authorization to merge the exact workflow revision to the default branch.
4. Only after the workflow is on the default branch and all Environment gates are verified, request a separate exact-scope authorization for one non-build preflight run.
5. Keep every build/runtime operation behind its own separate authorization.

No step above is authorized merely by this document update.

## 9. Actions not taken in this review

- No PR base, head, title, state or review status was changed.
- No PR #96 or PR #97 merge was performed.
- No workflow was dispatched or executed; no CI workflow was manually started.
- No secret value was read, copied, decoded, transmitted or exposed.
- No Environment configuration was changed; live protection settings were not inspected as part of this document update.
- No Docker/Buildx/BuildKit/builder inspection, configuration, bootstrap or mutation occurred.
- No Dockerfile frontend/parser retrieval or invocation, image/package download, installation, provisioning, build, container startup or runtime test occurred.
- No PCS file or repository was changed.
- Revision-007 remains FROZEN / UNCHANGED. RT-07 remains NOT BUILD-READY / BUILD NOT AUTHORIZED.

**Final disposition: DESIGN INTEGRATED; WORKFLOW STATIC PROPOSAL IMPLEMENTED; OPERATIONAL ADMISSION NOT READY; PREFLIGHT EXECUTION NOT AUTHORIZED; BUILD NOT AUTHORIZED.**
