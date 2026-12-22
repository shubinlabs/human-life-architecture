# WS-C — RT-07 GitHub Actions Environment Protection Static Specification

**Document ID:** P07-WS-C-RT07-GITHUB-ACTIONS-ENVIRONMENT-PROTECTION  
**Version:** 1.0.0 · **Date:** 2026-12-22  
**Status:** STATIC PROPOSAL — NOT CREATED / NOT CONFIGURED  
**Scope:** One protected GitHub Actions Environment; two approved consumer jobs only

## 1. Purpose and non-authorization

This document proposes the exact repository-side protection policy for the RT-07 Environment. It is a review artifact only.

It does not query, create, rename, configure or delete an Environment; inspect or change secrets; dispatch or execute a workflow; merge a pull request; change `main`; or authorize builder, download, installation, provisioning, build, container or runtime activity. Each of Environment creation, secret provisioning, default-branch merge and one exact preflight run remains a separate owner decision.

**Current disposition: POLICY PROPOSED — ENVIRONMENT NOT CREATED — OPERATIONAL ADMISSION NOT READY.**

## 2. Decisions already accepted vs. decisions proposed here

Already accepted by the owner:
- One protected Environment is the common source for the two pinned RT-07 values.
- Exactly two consumer jobs are permitted: the dedicated non-build preflight job and a separately authorized future build job.
- The no-checkout preflight embeds the tested verifier in its sole secret-consuming step; static CI enforces byte-for-byte synchronization with `scripts/p07/verify_rt07_secret_preflight.py`.

This document does not reopen those decisions. It proposes the Environment label and protection configuration below. The literal Environment name has **not** been separately confirmed by the owner.

## 3. Proposed exact Environment identity

| Setting | Proposed value | Status |
|---|---|---|
| Repository | `shubinlabs/human-life-architecture` | Canonical repository |
| Environment name | `rt07-build-secrets` | **Proposed; owner confirmation still required** |
| Purpose | Hold only the two pinned RT-07 Base64 public-key transport values | Proposed scope |
| Permitted consumers | Non-build preflight job; separately authorized future build job | Owner-approved policy |
| All other workflows/jobs | Denied by repository static allowlist | Required invariant |

Do not silently substitute a different Environment name. Before any creation action, the owner must explicitly confirm the exact spelling `rt07-build-secrets`. GitHub Environment names are case-insensitive and unique within a repository; the creation decision must account for that behavior.

## 4. Deployment branch and tag restrictions

**Recommendation: Selected branches and tags; allow only branch `main`; allow no tags.**

Configure the Environment's deployment policy as:
- Policy mode: **Selected branches and tags**.
- Branch pattern: exactly `main`.
- Tag patterns: none.
- Do not use **No restriction**.
- Do not use **Protected branches only** as a substitute for an explicit allowlist. GitHub documents that if no branch protection rules exist, that mode can allow all branches.

The preflight workflow already has a job condition requiring `github.ref == 'refs/heads/main'`. The Environment deployment policy is a second, independent boundary. The future build consumer must also be constrained to `main` unless a later owner-approved revision explicitly changes this policy.

The branch policy matches the workflow run ref; it does not select a workflow file, job ID, commit SHA, actor or event type. Therefore:
- A branch restriction alone does not prove that only the two intended jobs reference the Environment.
- The existing static allowlist must continue to reject all other workflow paths.
- Before the future build workflow is admitted, static checks must verify its exact approved workflow path and exact Environment-consuming job, and reject any additional consumer.
- Keep the preflight workflow's `workflow_dispatch`-only trigger, default-false `owner_approved` input and main-ref condition. Do not add automatic triggers.

## 5. Reviewer and bypass policy

### 5.1 Required reviewers

**Default recommendation for the current single-owner operating model: no Required reviewers configured.**

Rationale:
- No independent reviewer has been designated or authorized.
- Adding a required reviewer without a real, available reviewer would make the Environment unusable.
- A self-review prohibition combined with a sole required reviewer who is also the dispatcher can deadlock the run.
- A required-reviewer prompt is not a substitute for the separate explicit owner approvals governing Environment creation, secret provisioning, merge and exact preflight execution.

If a second trusted reviewer is later explicitly designated, revise this document first. In that separate policy revision, list only the designated person/team and enable **Prevent self-review**. Do not invent or nominate a reviewer in this specification.

With no Required reviewers configured, Prevent self-review is not applicable; do not claim that this setting provides an active control.

### 5.2 Other protection controls

- Wait timer: **none**. A delay does not add meaningful authorization in this manually gated, single-owner flow.
- Custom deployment protection rules: **none** proposed.
- Administrator bypass: **disallow bypass of configured protection rules** where GitHub exposes that option. This does not create a reviewer gate; it prevents an administrator bypass from weakening any configured Environment protection rules.
- Repository write access: keep limited to explicitly trusted maintainers. A boolean workflow input named `owner_approved` is an interlock, not cryptographic proof of owner identity. Anyone with sufficient repository permissions to dispatch the workflow may be able to set it; the repository's access-control policy remains relevant.

Feature availability depends on repository visibility and GitHub plan. In particular, GitHub documents that on Free/Pro/Team, required reviewers are available only for public repositories. Verify feature availability before any future configuration; do not change repository visibility or plan as part of this work.

## 6. Secret scope and consumer boundary

If separately authorized for provisioning, the Environment may contain only these two names:

- `RT07_DEBIAN_ARCHIVE_KEY_B64`
- `RT07_DEBIAN_SECURITY_KEY_B64`

No other secret, variable or credential is proposed for this Environment. This document contains no secret values.

Consumer allowlist:
1. `.github/workflows/p07-rt07-secret-preflight.yml` — the dedicated `non-build-secret-preflight` job only.
2. `.github/workflows/p07-rt07-build.yml` — one future build job only, after its exact job ID and same-job read-only builder-capture ordering are reviewed and separately authorized.

The second path is a reserved future path and is not an authorization to create or run that workflow. The existing builder-capture workflow is not a secret consumer under this policy.

The current static guard allowlists the two workflow paths and rejects all other RT-07 Environment references. Before the future build workflow is introduced, extend its static tests to assert exactly one reference in each allowed workflow and the exact expected job IDs; path-only allowlisting must not be treated as proof of job-level scope.

## 7. Creation and activation ordering — separate approvals

GitHub documents that a workflow referencing a nonexistent Environment can cause GitHub to create that Environment automatically, initially without protection rules or secrets (except for special implicit page-build behavior). Therefore the safe order is mandatory:

1. **Owner confirms the exact name and this protection specification.**
2. **Separate owner authorization to create/configure the Environment.** Create it and apply the selected-branch policy and agreed protection settings before any workflow that references it can run.
3. **Read-only verification of the configured Environment protection** by an authorized owner/operator. Confirm exact name, selected branch `main`, no tag patterns, reviewer/bypass settings and no unexpected rules.
4. **Separate owner authorization for secret provisioning.** Add only the two approved secret names/values. No readback of secret values is permitted.
5. **Separate owner authorization for merging the workflow proposal to the default branch.** Merge is not implied by Environment creation or secret provisioning.
6. **Separate owner authorization for exactly one preflight run**, bound to the exact repository, workflow commit, `main` ref and run intent.

Do not merge the workflow or dispatch it while the Environment is absent or while its protection configuration is unverified. A workflow reference is not a safe way to bootstrap the Environment.

## 8. Static acceptance checklist

Before this specification can be marked statically consistent, verify all of the following from repository files and static tests only:

- [ ] Exact proposed name is consistently `rt07-build-secrets`; status remains proposed until owner confirms it.
- [ ] Exactly one Environment is intended for both approved consumers.
- [ ] Proposed deployment mode is Selected branches and tags; only branch `main`; no tags.
- [ ] No use of Protected branches only or unrestricted deployment.
- [ ] Preflight trigger remains `workflow_dispatch` only; input defaults to `false`; job condition requires explicit `true` and `refs/heads/main`.
- [ ] Static allowlist permits only the preflight workflow path and reserved future build workflow path.
- [ ] No additional workflow references the protected Environment.
- [ ] The future build consumer remains absent or, when separately proposed, is checked for its exact job ID and same-job builder-capture-before-secret-exposure ordering.
- [ ] Only the two named Environment secrets are referenced by the designated consuming step(s).
- [ ] Workflow/job token permissions remain least-privilege (`permissions: {}` unless a separately justified permission is documented).
- [ ] No reviewer is fabricated; no required reviewer is proposed for the current single-owner model.
- [ ] No secret value, Environment API, Environment creation/configuration or workflow execution is touched by static validation.

Static acceptance does not establish that GitHub has the Environment configured, that a secret exists, that a real secret value matches its pins, or that a preflight run is safe or successful.

## 9. Four independent operational decisions

| Decision | Exact scope | Current status |
|---|---|---|
| 1. Create/configure Environment | Confirm name; create one protected Environment; set branch/tag policy and reviewer/bypass settings | **Not authorized** |
| 2. Provision secrets | Add only the two named Base64 values to that Environment | **Not authorized** |
| 3. Merge workflow | Merge the exact reviewed PR/commit to the default branch | **Not authorized** |
| 4. Execute preflight | One exact workflow revision, repository, `main` ref and run | **Not authorized** |

None of these decisions authorizes any build-related action. Build authorization remains separate.

## 10. Source references

- [GitHub Docs — Deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments): deployment branch modes, selected branch/tag matching, required reviewers, self-review prevention, Environment secrets and plan availability.
- [GitHub Docs — Managing environments for deployment](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments): Environment creation/configuration, access requirements and implicit creation behavior.
- [GitHub REST — Deployment environments](https://docs.github.com/en/rest/deployments/environments): Environment configuration and branch-policy fields.
- [GitHub REST — Deployment branch policies](https://docs.github.com/en/rest/deployments/branch-policies): explicit branch/tag pattern policy.

## 11. Final status

**STATIC POLICY PROPOSAL COMPLETE — OWNER NAME CONFIRMATION PENDING — ENVIRONMENT NOT CREATED — SECRETS NOT PROVISIONED — WORKFLOW NOT MERGED OR RUN — BUILD NOT AUTHORIZED.**

No Environment was queried, created, renamed or configured. No secret inventory or value was accessed, provisioned, read, transmitted or exposed. No workflow/preflight was dispatched or executed. No merge or `main` change occurred. Revision-007 remains FROZEN / UNCHANGED.
