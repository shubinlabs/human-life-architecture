# WS-C — RT-07 Non-Build Secret Preflight Specification

**Document ID:** P07-WS-C-RT07-NONBUILD-SECRET-PREFLIGHT  
**Version:** 1.0.0 · **Date:** 2026-12-22  
**Status:** DESIGN ACCEPTED — NOT PROVISIONED / NOT EXECUTED  
**Target provider:** GitHub Actions Environment secrets

## 1. Purpose

Define a separately gated, non-build procedure that verifies the two owner-verified Debian archive signing-key values stored as GitHub Actions Environment secrets. The procedure proves that the values supplied to the protected Environment match the already accepted byte-length, SHA-256 and primary OpenPGP fingerprint pins.

The preflight is an integrity and secret-handling check only. It is not a BuildKit delivery test, builder identity capture, Dockerfile validation, build-readiness decision or build authorization.

## 2. Authorization boundary

This document records the approved design only. It does not authorize or perform any of the following:

- create, rename, configure or delete a GitHub Actions Environment;
- add, read, replace, rotate or delete Environment secrets;
- expose secret values to any workflow or process;
- enable or dispatch a workflow, or execute a preflight;
- inspect, configure, bootstrap or mutate Docker, Buildx, BuildKit or a builder;
- retrieve a Dockerfile frontend, invoke a parser, pull images, download packages, install software, provision resources, build images, start containers or run runtime tests;
- merge HLA or PCS pull requests, change main, or modify Revision-007.

Each operational action requires its own explicit owner authorization. Approval of this specification is not operational authorization.

## 3. Inputs and immutable expected values

The preflight consumes the two Base64 transport values defined by the companion secret-delivery specification:

| Purpose | Environment secret | Expected bytes | Expected SHA-256 | Expected primary fingerprint |
|---|---|---:|---|---|
| Debian archive | RT07_DEBIAN_ARCHIVE_KEY_B64 | 11,861 | 6f1d277429dd7ffedcc6f8688a7ad9a458859b1139ffa026d1eeaadcbffb0da7 | 04B54C3CDCA79751B16BC6B5225629DF75B188BD |
| Debian security archive | RT07_DEBIAN_SECURITY_KEY_B64 | 11,873 | 844c07d242db37f283afab9d5531270a0550841e90f9f1a9c3bd599722b808b7 | 5E04A1E3223A19A20706E20F9904613D4CCE68C6 |

The names, lengths, hashes and fingerprints are fixed inputs from the accepted Package 1 evidence. This specification does not authorize changing them.

## 4. Execution model

### 4.1 Dedicated non-build workflow

The future preflight must use a dedicated workflow and job, separate from the future build workflow.

- The job references the single protected Environment named `rt07-build-secrets` (proposed canonical name; not created or configured by this specification). Exactly two jobs may reference this Environment: this dedicated non-build preflight job and the separately authorized future RT-07 build job. No other workflow/job is permitted to reference it. The future build job must complete its same-job read-only builder identity/configuration capture before exposing Environment secrets.
- The workflow is restricted to the canonical repository and the default-branch workflow revision, and accepts only `workflow_dispatch`. It requires a boolean `owner_approved` input that defaults to `false`; the job is skipped unless that input is explicitly `true` and the selected ref is the approved default branch. This input is a safety interlock, not a substitute for a separate owner approval scoped to the exact workflow revision, repository, ref and one run.
- The job uses the approved GitHub-hosted runner family only if separately selected for execution; runner identity is not evaluated by this preflight.
- The workflow contains no third-party actions, checkout, setup actions, Docker commands, Buildx/BuildKit commands, package managers, network calls or artifact uploads.
- The workflow uses only the runner's already available Python 3 standard library. If a suitable interpreter is unavailable, it fails; it does not install one. To preserve the no-checkout requirement while executing the tested implementation, the workflow embeds the exact contents of `scripts/p07/verify_rt07_secret_preflight.py` in the sole secret-consuming step's Python heredoc. A static guard extracts that heredoc and requires byte-for-byte equality with the tested module on every relevant PR CI run.
- Secret values are mapped only into the environment of the single verification step. They are not placed in job-level environment, outputs, command-line arguments or workflow inputs. The workflow contains no checkout, third-party `uses`, artifact/cache upload, network command, package installation, external executable or build-related operation.
- The job has the minimum available token permissions; no repository write permission is required.

A separate future build job must still perform the builder identity/configuration capture required by the companion builder evidence specification before that build job exposes Environment secrets. This non-build workflow does not satisfy or replace that same-job requirement.

### 4.3 Dispatch and workflow-source integrity

- The workflow file is proposed at `.github/workflows/p07-rt07-secret-preflight.yml` and must be present on the repository default branch before GitHub will accept `workflow_dispatch`. A feature-branch copy is review-only and cannot be manually dispatched.
- The workflow has no `push`, `pull_request`, `schedule` or other automatic trigger. Its only trigger is `workflow_dispatch`; the `owner_approved` boolean input defaults to false and the job additionally requires the approved default-branch ref.
- The Python heredoc is the complete verifier module, not a separately maintained implementation. The repository static guard compares the extracted heredoc bytes with `scripts/p07/verify_rt07_secret_preflight.py` and fails on any drift.
- A separate repository static guard scans all workflow files. The only permitted Environment references are in this dedicated preflight workflow and the future separately authorized RT-07 build workflow; the latter is an allowlisted future path and does not yet exist.
- Proposed Environment name: `rt07-build-secrets`. Naming and consumer policy are accepted as design decisions only. Creating/configuring the Environment, setting allowed refs/reviewers, provisioning secrets, merging the workflow to the default branch and dispatching one exact run each remain separate owner-authorized actions.

### 4.2 In-memory-only processing

The verifier reads each Base64 value from its process environment and performs all checks in memory.

It must not:
- write the encoded values or decoded key bytes to disk;
- create temporary key files;
- pass values through command-line arguments;
- invoke GPG, OpenSSL, Docker, Buildx, BuildKit, APT, uv or any external executable;
- print, serialize, upload, cache or persist any secret value or decoded bytes.

The verifier must not enable shell tracing or dump process/environment state. Exceptions and diagnostics must be sanitized; failure messages identify only the input name and failed check, never the supplied value.

## 5. Required verification algorithm

For each of the two inputs, independently:

1. **Presence:** require the named environment variable to exist and be non-empty.
2. **Transport syntax:** require ASCII Base64 with strict decoding; reject whitespace, invalid characters, malformed padding and non-canonical encodings. Re-encoding the decoded bytes must reproduce the supplied Base64 string exactly.
3. **Byte length:** compare decoded length with the exact expected length in §3.
4. **Byte integrity:** calculate SHA-256 over the complete decoded .asc file bytes and compare with §3.
5. **Armor parsing:** parse the ASCII-armored public-key material in memory. Reject malformed armor, missing payload, multiple primary public keys, unexpected packet structure, unsupported packet encodings and invalid armor checksum when a checksum is present.
6. **Primary fingerprint:** identify exactly one primary OpenPGP public-key packet. For the pinned version-4 primary key packet, calculate the fingerprint using SHA-1 over the OpenPGP v4 framing byte 0x99, the two-octet packet-body length and the packet body. Compare the uppercase hexadecimal result with §3. Do not substitute a subkey fingerprint, user ID, key ID or short fingerprint.
7. **Pair completeness:** report PASS only when both independent inputs pass every check.

The parser is deliberately narrow: it must support the packet/armor encodings present in the two owner-verified pinned files and fail closed on anything else. It must not silently accept multiple primary keys, select the first matching key from a keyring, or treat a parser error as a successful fingerprint check.

## 6. Logging, outputs and evidence

The only permitted output is a small fixed set of non-secret status lines, for example:

- archive_key: PASS
- security_key: PASS
- overall: PASS — NON-BUILD SECRET PREFLIGHT ONLY

On failure, output only the input identifier, failed check category and overall FAIL or NOT VERIFIED. Never include the supplied Base64, decoded bytes, raw armor, fingerprints derived from unexpected values, temporary paths, environment contents, stack traces containing values or raw parser input.

No artifact, cache, job output, workflow summary, PR comment or generated receipt is required or permitted. The canonical evidence is the workflow run metadata and its sanitized step result. The run must be bound to repository, workflow revision, authorized ref, commit SHA, run ID and attempt.

A successful run may record the expected pins and the pass/fail state; it must not publish any secret-derived material beyond the fixed PASS result. The expected pins are already public project specification data and are not secret values.

## 7. Fail-closed outcomes

| Outcome | Meaning | Consequence |
|---|---|---|
| PASS | Both inputs passed transport, length, SHA-256 and primary-fingerprint checks; output remained sanitized | Preflight evidence accepted for this exact run only |
| FAIL | Any supplied value was missing, malformed or mismatched, or any required check failed | Stop; no fallback, repair, or build step |
| NOT VERIFIED | Required check could not be completed safely or unambiguously | Treat as failure; no success receipt and no build step |

No partial pass is allowed. A successful preflight does not attest to secret delivery into BuildKit, file permissions/mount behavior, builder identity, Dockerfile correctness or runtime behavior.

## 8. Criteria for operational admission

Before a separate execution authorization is considered, all of the following design and repository conditions must be satisfied:

- this specification and the companion secret-delivery specification are present on the exact proposed workflow branch;
- the two input names and all expected pins match the accepted Package 1 evidence and Dockerfile/manifest bindings;
- the proposed workflow has been statically reviewed to confirm workflow_dispatch-only triggering, a default-false explicit approval input, no checkout/third-party actions/network/package installation/external executables/artifacts/caches/outputs, one in-memory secret-consuming step and no build operation;
- the embedded Python heredoc matches the tested verifier module byte-for-byte, and the static Environment allowlist guard passes;
- exactly two jobs are allowlisted for the single protected Environment (`rt07-build-secrets`): this preflight job and the future build job; all other workflow references are rejected by a static repository guard;
- the workflow exposes values only to the one in-memory verification step;
- the verifier's parser behavior is covered by synthetic positive/negative tests, including malformed Base64, non-canonical Base64, wrong lengths, wrong hashes, malformed armor, multiple primary keys, unsupported packet encodings, invalid checksum and wrong fingerprint;
- the failure path is fail-closed and cannot reach any build-related step;
- the owner has separately approved the exact Environment creation/provisioning actions, the exact workflow run, and the intended repository/ref.

If any condition is absent or cannot be established from repository evidence, admission is NOT READY. A successful static CI run can validate repository-side tests and guards only; it cannot validate the actual Environment or secret values.

## 9. Explicit separation of approvals

The following are independent decisions and must not be inferred from one another:

1. **Design approval:** accepts this static procedure and its criteria.
2. **Environment authorization:** permits creation/configuration of the named GitHub Actions Environment.
3. **Secret provisioning authorization:** permits adding the two specified Base64 values to that Environment.
4. **Preflight execution authorization:** permits exposing those values to the dedicated workflow and running the exact approved ref.
5. **Build authorization:** separately permits a later build operation after its own gates.

A single approval must be scoped to the named action(s), repository, Environment, ref and workflow. Approval of steps 2–4 does not authorize a build. A preflight PASS does not authorize a build.

## 10. Status

**DESIGN ACCEPTED — STATIC WORKFLOW PROPOSAL PENDING REVIEW; OPERATIONAL ADMISSION NOT READY.** No Environment was created or changed. No secret was provisioned, accessed or exposed. No workflow was run. No secret bytes were written to disk. No builder, parser, image, package or runtime operation was performed.

Package 1 remains CLOSED for key identity only. Package 2 remains CLOSED — OWNER ACCEPTED for the historical capture only. Package 3 remains REVIEW COMPLETE — NOT READY. HLA remains NOT BUILD-READY / BUILD NOT AUTHORIZED. main remains unchanged; Revision-007 remains FROZEN / UNCHANGED.
