# WS-C — RT-07 Non-Build Secret Preflight Operational Admission Review

**Document ID:** P07-WS-C-RT07-NONBUILD-PREFLIGHT-ADMISSION-REVIEW  
**Version:** 1.0.0 · **Date:** 2026-12-22  
**Status:** ADMISSION NOT READY — STATIC REVIEW ONLY  
**Reviewed HLA baseline:** `7397f97995c06d8009798b38e846cb3003975b80` (PR #92 HEAD)

## 1. Purpose and decision

This review evaluates whether the accepted RT-07 non-build secret-preflight design is ready to receive a separate operational execution authorization.

**Decision: NOT READY FOR OPERATIONAL ADMISSION.** The static design and repository-side verifier are materially prepared, but the dedicated workflow, its source-of-truth integration, the Environment access model, and exact owner authorizations are not complete. This document is a readiness assessment and authorization boundary; it is not an authorization to provision or execute anything.

The non-build preflight has one narrow purpose: verify, in memory, that the two values supplied by the protected GitHub Actions Environment match the accepted transport, byte-length, SHA-256 and primary OpenPGP fingerprint pins. It does not test BuildKit delivery, file mounts, builder identity, Dockerfile parsing, image construction or runtime behavior.

## 2. Reviewed repository and continuity state

The following live PRs were checked:

| PR | Scope | Current state | Reviewed head |
|---|---|---|---|
| HLA #90 | Secret-delivery and builder evidence static specifications | Draft / Open / Unmerged | `f74c0d60053e0cd0844b7803ab88130854332848` |
| HLA #91 | Non-build preflight design and admission criteria | Draft / Open / Unmerged | `9ef5770e511694fcb860babc34f0e745bc38aa70` |
| HLA #92 | Synthetic verifier, negative tests and repeat owner review | Draft / Open / Unmerged | `7397f97995c06d8009798b38e846cb3003975b80` |
| PCS #10 | HLA continuity evidence for PRs #90–#92 | Draft / Open / Unmerged | `74797c8c0fb3eff5a2fd429c175988e802fb2d33` |

PR #92 is stacked on PR #91; PR #91 is stacked on PR #90. None of these PRs has been merged. The reviewed PR #92 head has exact-head static CI run #50958065287 SUCCESS and repeat owner review #6452261057, which resolved the three static code-review findings. That acceptance is limited to the verifier implementation and repository-side synthetic/static evidence.

The existing `.github/workflows/p07-b04-b05-static.yml` is a static-contract CI workflow. It checks out source, runs synthetic tests and static checks, generates/validates a metadata manifest, and uploads that manifest. It is not the non-build secret-preflight workflow and must not be repurposed to access Environment secrets. The existing RT-07 builder-capture workflow is a separate read-only historical capture; it is not the secret preflight.

A review of the workflow directory at PR #92 HEAD found no dedicated RT-07 non-build secret-preflight workflow.

PCS `HLA/CHAT_HANDOFF.md` and PCS PR #10 were checked. PCS currently records PR #92's owner review and static CI evidence. This admission review is the next bounded documentary continuation.

## 3. Static evidence cross-check

### 3.1 Immutable input bindings

The two values and pins below match across the accepted non-build preflight specification (PR #91), the companion BuildKit secret-delivery specification (PR #90), the B-05 manifest generator, the RT-02 APT guard and the Dockerfile's BuildKit IDs/targets.

| Input | Environment name | Bytes | SHA-256 | Primary fingerprint | BuildKit ID / target |
|---|---|---:|---|---|---|
| Archive key | `RT07_DEBIAN_ARCHIVE_KEY_B64` | 11,861 | `6f1d277429dd7ffedcc6f8688a7ad9a458859b1139ffa026d1eeaadcbffb0da7` | `04B54C3CDCA79751B16BC6B5225629DF75B188BD` | `debian_archive_key` → `/run/secrets/debian-archive.asc` |
| Security key | `RT07_DEBIAN_SECURITY_KEY_B64` | 11,873 | `844c07d242db37f283afab9d5531270a0550841e90f9f1a9c3bd599722b808b7` | `5E04A1E3223A19A20706E20F9904613D4CCE68C6` | `debian_security_key` → `/run/secrets/debian-security.asc` |

The SHA-256 pins are present in the APT guard; the SHA-256 and primary-fingerprint pins, secret IDs and delivery metadata are present in the manifest generator; the Dockerfile contains the matching BuildKit IDs and mount targets. This establishes repository-document consistency. It does **not** establish that any Environment currently exists, that values are provisioned there, or that the real values pass the verifier.

### 3.2 Synthetic verifier evidence

At PR #92 HEAD, the verifier has 26 synthetic unit tests. They cover:
- valid generated RSA v4 key material and complete two-input PASS;
- missing values, malformed and non-canonical Base64, transport-size and decoded-length failures;
- wrong SHA-256, malformed armor, invalid optional armor checksum;
- missing or multiple primary packets, unsupported packet tags, partial/old-indeterminate/truncated packet lengths, malformed RSA MPI, wrong primary fingerprint and unexpected trailing armor data;
- pair-level failure for either missing input, one valid plus one invalid, empty or one-entry expected-pin mappings, and rejection of caller-supplied pins by the production API.

The exact-head CI run #50958065287 passed 56 tests in total (6 APT, 13 B-05, 26 RT-07 verifier, 11 AST boundary). The parser is a narrow fingerprint extractor, not a complete OpenPGP certificate validator. The tests use synthetic fixtures; they do not parse the actual two pinned Debian key files. Actual-key compatibility remains unverified and is an intended purpose of the future non-build preflight.

## 4. Admission gate assessment

| Gate | Assessment | Evidence / closure required |
|---|---|---|
| Accepted design and companion delivery specification | PASS — DOCUMENTARY | PRs #90 and #91 contain the static contracts; both remain unmerged |
| Immutable pin consistency | PASS — REPOSITORY CROSS-CHECK | §3.1; no claim about live Environment values |
| Synthetic parser and fail-closed coverage | PASS — SYNTHETIC ONLY | 26 verifier tests and exact-head static CI; actual pinned files remain untested |
| Dedicated non-build workflow proposal | IN PROGRESS | Owner-approved design is now being implemented on a separate feature branch; no workflow has been merged or run |
| Workflow static security review | NOT MET | Cannot review a workflow that has not been proposed |
| Tested verifier source is connected to the no-checkout workflow | DESIGN APPROVED — STATIC PROOF PENDING | Embed the exact tested module in the single secret-consuming heredoc and add a byte-for-byte source synchronization guard; verify in PR CI |
| Protected Environment consumer policy | DESIGN APPROVED — NOT PROVISIONED | Exactly two permitted consumers: dedicated non-build preflight job and separately authorized future build job. Proposed name `rt07-build-secrets` is not yet owner-confirmed |
| Environment configuration / branch restrictions / reviewers | NOT VERIFIED | No Environment was queried, created or changed in this review |
| Secret provisioning | NOT AUTHORIZED / NOT VERIFIED | No secret values were accessed or checked |
| Exact repository, workflow commit and authorized ref | NOT SELECTED | Must be fixed in the proposed workflow and owner approval |
| Exact execution approval | NOT GRANTED | Requires a separate explicit owner decision after all prior gates pass |
| Build authorization | NOT GRANTED | Independent decision; a preflight PASS cannot imply it |

**Overall: OPERATIONAL ADMISSION NOT READY.** A successful static CI run cannot substitute for any missing operational gate.

## 5. Specification conflicts and design decisions required

### 5.1 Which jobs may reference the protected Environment?

There is a conflict between the two accepted static specifications:

- The non-build preflight specification (PR #91, §4.1) says the dedicated preflight job references the protected Environment containing the two secrets.
- The companion secret-delivery specification (PR #90, §2) says only the dedicated future build job may reference that Environment.

Both cannot be true if the non-build preflight must verify the exact values that the future build will consume.

**Owner decision — APPROVED:** use one protected Environment as the source of truth and permit exactly two consumers: (1) the dedicated non-build preflight job and (2) the separately authorized future build job. No other workflow/job may reference it. The label `rt07-build-secrets` is a proposed canonical name only; the owner has not separately confirmed the name. PR #90's consumer statement has been amended accordingly; the workflow proposal uses this proposed label and adds a repository-side static guard for unauthorized RT-07 Environment references. The Environment has not been created or configured. Its final name, allowed refs and protection/reviewer settings still require confirmation before provisioning.

A separate Environment for preflight would avoid the wording conflict but would require duplicate secret provisioning and would not prove that the future build Environment contains the same values. It is therefore not the preferred design if the objective is to validate the actual future build secret store.

### 5.2 How can a no-checkout workflow run the tested verifier?

PR #91 prohibits checkout, third-party actions, network access and package installation, while PR #92 stores the tested verifier as a repository Python module. The workflow must therefore define how it runs the tested logic without checking out the repository.

**Recommended resolution:** embed the standard-library verifier source in the dedicated workflow's single verification step and add a static test that extracts the embedded Python source and compares it byte-for-byte with `scripts/p07/verify_rt07_secret_preflight.py`. This preserves the no-checkout execution model and prevents an independently edited inline copy from drifting away from the tested source. The only step receiving the two Environment values must be that verifier step.

This is a design proposal only. No workflow file has been created.

### 5.3 How will manual dispatch work without an accidental run?

GitHub documents that a `workflow_dispatch` workflow must exist on the repository's default branch to receive manual dispatch events. A workflow file present only on a feature branch is not sufficient. See GitHub's [manual workflow execution requirements](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow) and [workflow event reference](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows).

**Required consequence:** keep the workflow non-operational while it is reviewed on a feature branch. Before any dispatch is possible, its presence on the default branch requires a separate explicit merge authorization. After that, the exact run must still be separately authorized against a named ref and workflow revision. Do not substitute a push trigger on the feature branch: that could automatically expose Environment secrets when a commit is pushed.

This review does not request or perform a merge to `main`.

## 6. Exact scope of a future non-build preflight

If and only if all gates in §4 are closed and the owner separately authorizes the exact run, the future preflight may do only the following:

1. Run the dedicated verifier on the explicitly authorized repository/ref and workflow revision.
2. Receive the two Base64 values from the approved protected Environment only in the environment of the single in-memory verification step.
3. Strictly validate presence, ASCII/canonical Base64, decoded byte length, SHA-256, armor structure/checksum where present, exactly one supported primary v4 public-key packet and the expected primary fingerprint.
4. Require pair completeness: both values must pass. Any failure or ambiguity returns FAIL / NOT VERIFIED and stops.
5. Emit only fixed sanitized status labels and categories, such as `archive_key: PASS`, `security_key: PASS`, and `overall: PASS — NON-BUILD SECRET PREFLIGHT ONLY`.
6. Retain only the GitHub workflow run metadata and sanitized step result, bound to repository, workflow revision, authorized ref, commit SHA, run ID and attempt.

The non-build preflight must not:
- write Base64 values or decoded key bytes to disk or create temporary key files;
- print, serialize, upload, cache, artifact, persist or place values in outputs, summaries, command-line arguments or workflow inputs;
- invoke GPG, OpenSSL, Docker, Buildx, BuildKit, APT, uv or any external executable;
- use checkout, third-party actions, setup actions, network access, package managers or artifact upload;
- inspect/configure/bootstrap/mutate a builder or Docker environment;
- retrieve or invoke the Dockerfile frontend/parser;
- perform BuildKit secret mounts or test BuildKit delivery;
- download/install packages, provision resources, build images, start containers or run runtime tests.

### Boundary from the later build-job preflight

Do not conflate this in-memory non-build verification with the separate future build-job secret-delivery preflight in PR #90. The latter writes decoded key files to ephemeral files outside the checkout/context, verifies file type/permissions, passes them only through BuildKit secret mounts and cleans them up. Those file and BuildKit operations are outside this non-build preflight and require separate future build authorization.

A PASS from the non-build preflight proves only that the two values available to that exact Environment/workflow run match the accepted pins. It does not prove BuildKit delivery, builder identity/configuration, Dockerfile validity, image buildability or runtime safety.

## 7. Independent owner authorizations

No approval is inferred from another. The following decisions remain separate:

| Decision | Exact scope that must be stated | Current status |
|---|---|---|
| A. Resolve design conflicts | Approve one protected Environment with exactly two consumers and embedded verifier + byte-for-byte source guard; proposed Environment name remains to be confirmed | APPROVED by owner on 2026-12-22 |
| B. Create/configure Environment | Exact repository, Environment name, allowed refs, protection/reviewer settings and permitted consumer workflows/jobs | NOT AUTHORIZED |
| C. Provision secrets | Exact two secret names and approved source values; no readback or exposure beyond the designated workflow | NOT AUTHORIZED |
| D. Merge workflow to default branch | Exact workflow PR/commit; this is required for manual dispatch availability and does not authorize execution | NOT AUTHORIZED |
| E. Execute non-build preflight | Exact workflow revision, repository, ref and dispatch intent; one run only unless otherwise stated | NOT AUTHORIZED |
| F. Build-related operations | Separate future authorization for builder recapture, file staging, BuildKit delivery, frontend/parser, downloads/installations and image build as individually scoped | NOT AUTHORIZED |

The owner may authorize one decision without authorizing any later row. An execution approval must be explicit and scoped to the named workflow/revision/ref. A preflight PASS is evidence for that run only and is not build authorization.

## 8. Immediate next work after this review

1. Owner has approved both design resolutions; PR #90 and PR #91 now encode the same Environment consumer policy and no-checkout source synchronization model.
2. Prepare the dedicated non-build workflow proposal on a feature branch only, with `workflow_dispatch` as its sole trigger and a default-false explicit approval input. Do not dispatch it.
3. Implement and statically test the embedded-verifier/source synchronization guard and Environment workflow allowlist; statically review every step, permission and secret exposure path.
4. Record the exact workflow commit/ref and Environment policy in the admission evidence.
5. Reassess every gate in §4. Environment creation/configuration, secret provisioning, default-branch merge and one exact preflight execution remain separate owner authorizations.

## 9. Actions not taken in this review

- No GitHub Environment was queried, created, renamed, configured or changed.
- No secret name inventory or secret value was accessed; no secret was provisioned, read, transmitted or exposed.
- No non-build preflight workflow was created, enabled, dispatched or executed.
- No Docker/Buildx/BuildKit/builder inspection, configuration, bootstrap or mutation occurred.
- No Dockerfile frontend/parser retrieval or invocation, image/package download, installation, provisioning, build, container startup or runtime test occurred.
- No HLA or PCS PR was merged; no `main` change was made; Revision-007 remains FROZEN / UNCHANGED.

**Final disposition: DESIGN ACCEPTED; OPERATIONAL ADMISSION NOT READY; EXECUTION NOT AUTHORIZED; BUILD NOT AUTHORIZED.**
