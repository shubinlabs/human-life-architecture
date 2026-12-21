# HLA — P07-E Readiness Closure Bundle

**Document ID:** P07-E-RCB  
**Version:** 1.0.0  
**Date:** 2026-12-19  
**Status:** OWNER-APPROVED — CONSOLIDATED READINESS WORK PACKAGE — NO CAMPAIGN AUTHORIZATION  
**Governing package:** P07-E Integrated Evaluation and Closure Package v1.0.0  
**Execution profile:** P07-E-EP v1.0.0 (explicitly owner-approved)  
**Readiness manifest:** P07-E Final Campaign Manifest v1.0.0  
**Branch:** `stage-03/p07-integrated-closure-2026-12-19-v2`

## 1. Purpose and operating decision

This bundle consolidates **all 15 remaining PARTIAL/OPEN readiness items (R-05–R-19)** into one coordinated closure work package. It replaces item-by-item planning and repeated approval requests with one integrated work sequence and one consolidated owner-decision batch.

The package is intended to complete documentary and disposable-test preparation in one controlled pass, then update the single readiness manifest with evidence-backed dispositions. It does not create a new P07 stage, a P07-F package, or a second campaign.

**This is not authorization to start the P07-E campaign.** The campaign remains NOT STARTED. No expanded benchmark, concurrency/cold/warm measurement, three-candidate execution, candidate provisioning, production deployment, production DDL/migrations, or production IAM/RLS is authorized here. Revision-007 remains frozen and unchanged. No final search architecture is selected. PR #42 remains Open/Unmerged.

## 2. Current readiness baseline

At bundle preparation:

| Status | Count | Items |
|---|---:|---|
| PASS | 5 | R-01, R-02, R-03, R-04, R-20 |
| PARTIAL | 4 | R-05, R-06, R-09, R-16 |
| OPEN | 11 | R-07, R-08, R-10–R-15, R-17–R-19 |
| **Remaining** | **15** | **R-05–R-19** |

R-03 is PASS after the owner's explicit approval of P07-E-EP v1.0.0. No other item is promoted by this bundle. Each item moves to PASS only after its required artifact/evidence exists and is read back. An owner-approved NOT EVALUABLE disposition is recorded as such; it is not relabelled PASS and does not waive unrelated hard gates.

## 3. Normative source set and evidence boundaries

This bundle operates under the existing, pinned P07-A/B/C/D/E documents and the approved P07-E execution profile. It does not amend them.

- P07-A defines reproducibility, environment capture, cache/measurement semantics, independent-run comparison and evidence integrity.
- P07-B defines the HLA logical workload, distributions, multilingual content, Q01–Q18 families, read/write/lifecycle scenarios and candidate fairness.
- P07-C defines visibility classes, authoritative authorization inputs, zero-leak rules, revocation, projection consistency, recovery and unresolved owner decisions.
- P07-D defines the three-candidate comparison and hard-gate order.
- P07-E defines the 65-test matrix, one-campaign execution sequence, dispositions and closure deliverables.
- P07-E-EP v1.0.0 fixes the approved evaluation frame and candidate set; unresolved input values must be frozen or explicitly dispositioned before a start request.

Existing Package 5 corpus/ACL evidence remains synthetic correctness evidence only. It does not prove three-candidate parity, candidate performance, production IAM, recovery objectives or P07-G04 closure.

## 4. Integrated closure workstreams

All workstreams below are executed as one readiness-closure batch. They produce one linked set of documentary manifests and deterministic self-test evidence. They do not run the integrated candidate campaign.

### WS-A — Shared fixture, generator and parity (R-05, R-06)

**Required output**
1. One canonical logical-fixture manifest containing fixture ID/version, entity/relation/revision/search-document/principal/policy cardinalities, language/text-kind distributions, visibility and lifecycle distributions, stable-ID rules, relation constraints, source-version linkage and deterministic hashes.
2. One generator lock containing generator repository commit, exact source-file hashes, dependency/runtime lock, seed, invocation, transformation steps and output hash algorithm.
3. One candidate parity contract for PG-FTS, OS-AUTH and HYBRID. It must distinguish the shared logical source hash from candidate-specific serialized/load artifacts, require exact logical counts and stable IDs, reconcile source/projection version links, and retain per-candidate load receipts and mismatch reports.
4. One deterministic parity validator specification and known-answer fixtures.

**Existing baseline that may be reused, not silently expanded**
- 100,000 canonical entities; 1,000,000 relations; 250,000 content revisions; 100,000 search documents; 10,000 synthetic actors.
- Existing recorded seed: 20261219.
- Existing growth corpus run: 50426057069, source head 35258d4814940d5d8379fc71ce2ec734a6ea6e06, logical JSONL SHA-256 ec74df05b47bf1f2f3b68412dfcfeb32ca857f69ba2786d2247ec3afd7c72461.
- Existing ACL run: 50426314265, 22/22 assertions; it is not a complete P07-E ACL matrix.
- Existing artifact retention is finite; it is not the durable P07-E evidence store.

**Closure evidence:** canonical manifest hash, generator lock, candidate mapping table, exact-count reconciliation contract, validator tests and read-back. No database/search candidate is loaded as part of this readiness-only work.

### WS-B — Query catalogue, workload mix and phase semantics (R-07, R-08, R-09)

**Required output**
1. Freeze concrete Q01–Q18 entries from P07-B: purpose, language, visibility class, operation, request shape, filters, pagination/graph parameters, expected IDs/counts, forbidden IDs, response-field assertions, authorization context, and deterministic known-answer dataset reference.
2. Map every query/operation to the relevant P07-E test IDs and to candidate-specific adapter semantics without changing user-visible semantics.
3. Define read/write/lifecycle workload composition and phase transitions. Report exact proportions and counts in the fixture manifest; distinguish fixture population distributions from request-arrival mix.
4. Specify the approved intended shape already recorded by the owner: 100 sustained workers, 500 burst workers, five cold and five warm repeats. Add explicit fields for ramp, arrival/barrier model, phase duration, warm-up, cache reset boundary, retry/timeout policy and dropped-work accounting.
5. Keep transport TCP, protocol readiness, query latency, end-to-end response time and throughput as separate measurements under P07-A.

**Closure evidence:** versioned query catalogue and hash, expected-result fixture hashes, workload-mix table, lifecycle transition table, phase schedule, cache classification and a validator that rejects missing/ambiguous fields.

**Boundary:** no query execution against candidate engines, no load generation, no new cold/warm or concurrency measurement. Any parameter that changes the approved profile must be represented as a proposed profile amendment and must not be silently applied to v1.0.0.

### WS-C — Candidate configuration, environment and resource envelope (R-10, R-16, R-17)

**Required output**
1. Three separate candidate manifests for PG-FTS, OS-AUTH and HYBRID: source revision, immutable image digest, engine/runtime version, extensions/plugins, topology, node/replica/shard settings, connection/pool limits, non-secret configuration hash, network path, storage class and resource allocation.
2. A common disposable execution-environment manifest following P07-A: runner OS/image/architecture, CPU and memory limits, storage, kernel, container runtime, Python/dependency lock, region if available, co-tenancy and cache controls. Unknown fields are explicit unknowns with reasons.
3. A comparability matrix distinguishing equal, different and unknown fields; metric-specific classification may be Comparable, Conditionally comparable or Not comparable.
4. An owner-approved resource envelope and stop conditions covering CPU, memory, storage, network, wall-clock duration and spend. Hard stop behavior must be fail-safe and preserve partial evidence.

**Existing known declarations are not a complete candidate pin:** P07-A records the earlier disposable workflow declarations (GitHub-hosted ubuntu-latest, Python 3.13, PostgreSQL 17 and OpenSearch 2.19.1). These do not establish immutable image digests, exact runner hardware, full topology or a comparable three-candidate environment. They may be used as a proposed disposable baseline only after the owner accepts the exact manifest.

**Closure evidence:** three pinned manifests, environment manifest, comparability matrix, resource ceilings and stop-condition validator. No infrastructure is provisioned and no candidate services are started by this readiness package.

### WS-D — Authorization, freshness and relevance dispositions (R-11, R-12, R-13)

**Required output**
1. A synthetic-only policy contract for readiness validation, explicitly separated from production IAM/RLS. It must define principal, action, resource, scope/tenant, visibility, lifecycle, contextual attributes, expected decision and expected response disclosure.
2. A cross-product synthetic principal/action/resource/context matrix that exercises public, restricted and closed content; owner/editor/reader/anonymous/unauthorized cases where defined by the approved model; tenant/scope boundaries; and fail-closed behavior.
3. A zero-leak oracle covering hits, titles, snippets, highlights, facets, counts, autocomplete, graph neighbors/paths, evidence, revisions, attachments, URLs and error messages.
4. Record an owner decision for public freshness: either a numeric W_public value with its mutation classes and measurement boundary, or an explicit NOT EVALUABLE disposition.
5. Record an owner decision for relevance: adjudicated labels and acceptance method, or an explicit NOT EVALUABLE disposition.

**Hard boundary:** the synthetic policy contract is test-only and cannot be represented as production IAM approval. Production IAM/RLS/adapters remain prohibited. Security freshness/revocation is a hard zero-post-commit-disclosure property and is not waived by marking public-content W_public NOT EVALUABLE.

**Closure evidence:** policy-contract version, complete matrix and oracle hashes, owner disposition records for W_public and relevance, and deterministic tests against synthetic fixtures only.

### WS-E — Recovery, retention, operational targets and evidence custody (R-14, R-15, R-18)

**Required output**
1. One candidate-neutral recovery contract covering event identity/order/idempotency, retention, replay windows, poison-event quarantine, gap detection, rebuild, reconciliation, backup/restore assumptions, cutover and convergence evidence.
2. Separate source-of-truth durability from derived-index rebuildability. Specify which data is authoritative and which can be regenerated.
3. Owner dispositions for RPO, RTO, availability and durability: numeric targets or explicit NOT EVALUABLE for each dimension. Do not infer a target from a benchmark timeout or from P07-C scenarios.
4. One evidence-custody policy: canonical location, access roles, immutable/content-addressed naming, hashes, artifact expiry handling, retention period, backup/export procedure and secret/PII redaction. GitHub Actions artifacts with finite retention alone do not satisfy durable retention.
5. An evidence index template linking each test row to campaign/fixture/query/candidate/environment identities and immutable evidence objects.

**Closure evidence:** recovery/retention matrix, owner disposition record, evidence-custody record, integrity-check procedure and testable templates. No production backup, restore, event broker, index rebuild or deployment is performed.

### WS-F — Disposable harness scope and known-answer self-test (R-19)

**Required output**
1. One disposable-only harness boundary and adapter contract for the three candidates. No production code path, credentials, production IAM/RLS or infrastructure.
2. A deterministic known-answer suite for fixture parsing, stable IDs, logical counts, language metadata, expected query results, policy decisions, zero-leak fields, event ordering/idempotency and hash reconciliation.
3. A result schema that emits PASS/FAIL/BLOCKED/NOT EVALUABLE/NOT RUN/UNKNOWN without converting missing evidence into PASS.
4. Secret-redaction tests and deterministic repeatability checks for the self-test itself.
5. Explicit separation between local fixture/oracle self-tests and engine-backed candidate tests.

**Closure evidence:** source commit and file hashes, dependency lock, self-test command, machine-readable output and successful read-back. Self-tests may run only on synthetic fixtures. No integrated engine-backed test, performance, concurrency, cold/warm or candidate comparison run is included.

## 5. Consolidated owner-decision batch

The following are the only decisions that cannot be supplied by repository inspection or technical implementation. They are collected here so the owner can approve or edit them together rather than answer serial questions.

| Decision ID | Required owner decision | Proposed safe default if accepted | Consequence if not accepted |
|---|---|---|---|
| OD-01 | Confirm that the existing approved fixture cardinalities and seed 20261219 are the P07-E shared logical fixture baseline; permit deterministic documentary fixture/parity validation | Reuse exact 100k/1m/250k/100k/10k dimensions and seed; any distribution not evidenced remains TBD, not invented | R-05/R-06 remain PARTIAL |
| OD-02 | Approve creation of the concrete Q01–Q18 known-answer catalogue and request/lifecycle mix as disposable synthetic test data, without changing revision-007 | Preserve P07-B semantics; derive assertions from deterministic fixture IDs; proposed mix is separately versioned and not applied to benchmark until accepted | R-07/R-08 remain OPEN |
| OD-03 | Approve the phase-definition work for the already-approved 100 sustained / 500 burst and five cold/five warm shape, while explicitly reserving actual execution | Phase timing/cache details are proposed in the bundle and require owner sign-off before profile freeze; no run | R-09 remains PARTIAL |
| OD-04 | Approve a disposable-only three-candidate configuration and synthetic authorization contract; confirm no production IAM/RLS | Pin versions/digests and test-only principal matrix in manifests; production auth remains outside scope | R-10/R-11 remain OPEN |
| OD-05 | Choose W_public and relevance dispositions independently | Mark both NOT EVALUABLE for this campaign if no numeric freshness target or adjudicated relevance labels are supplied; retain hard security freshness and zero-leak gates | R-12/R-13 remain OPEN |
| OD-06 | Approve recovery/retention and operational dispositions | Mark RPO/RTO/availability/durability NOT EVALUABLE if no numeric targets are supplied; define a synthetic-only replay/rebuild contract and durable evidence custody | R-14/R-15/R-18 remain OPEN |
| OD-07 | Approve a disposable harness and known-answer self-test implementation scope only | Permit synthetic fixture/oracle self-tests; prohibit engine-backed benchmark execution, provisioning and production integrations | R-19 remains OPEN |
| OD-08 | Approve a common disposable environment and resource-stop envelope | Pin only what is observable; unknown hardware fields remain unknown; no infrastructure provisioning; stop on owner-set resource ceiling | R-10/R-16/R-17 remain OPEN |

The owner may accept a proposed default, edit it, or leave it unresolved. Silence is not approval. An explicit NOT EVALUABLE disposition is valid only for the named dimension and does not turn that dimension into PASS or waive security/correctness gates.

## 6. Single-batch execution order

After the consolidated owner-decision batch is resolved, perform the work in one coordinated branch/work package:

1. Lock source revisions and record the owner-decision ledger.
2. Freeze the logical fixture manifest, generator identity and candidate parity rules.
3. Freeze Q01–Q18 expected-result definitions and workload/lifecycle composition.
4. Freeze phase/cache semantics without running the phases.
5. Freeze candidate/environment/resource manifests using immutable identifiers; record unknowns explicitly.
6. Freeze synthetic ACL matrix and the approved NOT EVALUABLE/metric dispositions.
7. Freeze recovery/retention and evidence-custody contracts.
8. Implement the disposable harness/self-test boundary and run only deterministic synthetic known-answer tests, if OD-07 is approved.
9. Reconcile every R-05–R-19 row against its required artifact and independent read-back.
10. Update the final campaign manifest once with the full readiness delta; update protocol links and PCS handoff/roadmap; read all changed files back.
11. Recheck CI and PR #42 state. Present one consolidated readiness report and, only if all entry requirements are resolved, request one separate explicit campaign-start authorization.

No item is promoted to PASS merely because its design is described in this bundle.

## 7. Required acceptance evidence by readiness item

| Item | Required evidence to move to PASS or record approved disposition |
|---|---|
| R-05 | Shared fixture manifest, distributions, logical hash contract, candidate parity map and validator evidence |
| R-06 | Generator commit/file hashes, dependencies, seed, exact command, transformation/load manifest and output hashes |
| R-07 | Frozen Q01–Q18 payloads, expected IDs/counts/forbidden IDs, assertions and catalogue hash |
| R-08 | Request mix, read/write/lifecycle proportions, phase mapping and workload hash |
| R-09 | Ramp/arrival model, duration, repeats, cache/warm-up and error-accounting contract; no execution required to close the definition |
| R-10 | Three candidate source/image/runtime/topology/config manifests and parity-relevant settings |
| R-11 | Approved synthetic policy contract and complete principal/action/resource/context matrix; production contract remains NOT APPROVED unless separately approved |
| R-12 | Owner-approved numeric W_public or owner-approved NOT EVALUABLE |
| R-13 | Owner-approved relevance labels/method or owner-approved NOT EVALUABLE |
| R-14 | Recovery/retention/replay/rebuild/backup-restore contract and owner disposition |
| R-15 | Owner disposition for RPO/RTO/availability/durability, numeric or NOT EVALUABLE |
| R-16 | P07-A environment manifest, unknown-field reasons and metric-specific comparability classification |
| R-17 | Owner-approved resource/cost ceilings, stop limits and fail-safe behavior |
| R-18 | Durable evidence location, access, integrity, retention and expiry/export procedure |
| R-19 | Disposable harness source/dependency lock, deterministic known-answer suite and machine-readable self-test result |

## 8. Non-negotiable campaign and project boundaries

- P07-E expanded benchmark: NOT STARTED.
- Campaign ID and run IDs: NOT ASSIGNED / NONE.
- Revision-007: FROZEN / UNCHANGED.
- No expanded query/load/cold/warm/concurrency measurement.
- No three-candidate engine-backed run.
- No candidate provisioning or deployment.
- No production DDL/schema/ORM/migrations.
- No production IAM/RLS/adapters.
- No final engine/architecture selection.
- PR #42: Open / Unmerged.
- P07-G04: OPEN.
- P07-G10: NOT PASSED.
- P-07 closure: NOT COMPLETE.

The separate explicit owner authorization to start the entire P07-E campaign remains mandatory **after** readiness closure. Approval of this readiness bundle, its decisions, a self-test, or successful CI is not campaign-start authorization.

## 9. Next action

Resolve OD-01–OD-08 as one owner-decision batch. Then execute the approved documentary/disposable self-test workstreams together and update the existing readiness manifest. Do not create another general specification and do not start the campaign.


## 10. Owner approval recorded — 2026-12-19

The owner explicitly approved OD-01–OD-08 (“Утверждаю”). The approval and exact scope are recorded in [P07-E Owner Approval and Workstream Closure Record v1.0.0](./P07_E_OD_APPROVAL_AND_WORKSTREAM_CLOSURE_RECORD_v1.0.0.md). This closes the owner-decision request; it does not close technical readiness items by declaration. R-12, R-13 and R-15 have owner-approved NOT EVALUABLE dispositions (not PASS). Remaining WS-A–WS-F evidence requirements and current dispositions are recorded in the approval/workstream record. OD-07 permits only synthetic-fixture known-answer self-tests; campaign start, engine-backed runs, provisioning and production changes remain unauthorized.
