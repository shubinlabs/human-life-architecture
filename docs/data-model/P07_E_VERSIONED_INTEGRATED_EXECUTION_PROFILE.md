# HLA — P07-E Versioned Integrated Execution Profile

**Profile ID:** P07-E-EP  
**Version:** 1.0.0  
**Date:** 2026-12-19  
**Status:** Prepared; owner input freeze and separate execution authorization pending  
**Governing package:** P07-E Integrated Evaluation and Closure Package v1.0.0  
**Approval record:** Owner approved P07-E v1.0.0 and the one-package execution approach on 2026-12-19. This approval accepts the package and authorizes preparation/finalization of this profile; it does **not** authorize expanded benchmark execution.  
**Branch:** `stage-03/p07-integrated-closure-2026-12-19-v2`

## 1. Purpose and authority

This document is the versioned execution-profile companion to P07-E. It converts the approved integrated evaluation package into a controlled, reproducible profile definition and records which inputs are settled, which remain owner-controlled, and which are deliberately not assigned.

P07-E is approved as the single coordinated P-07 evaluation and closure campaign. Its internal workstreams are not separate projects and do not require separate P07-F approval. The profile remains **not execution-ready** until mandatory entry inputs are frozen and the owner gives a separate, explicit authorization to start the expanded campaign.

This profile is a specification and decision register only. Creating or approving it does not start implementation, benchmark runs, infrastructure provisioning, production changes, deployment, engine selection, or PR merge.

## 2. Approved evaluation frame

| Dimension | Controlled definition |
|---|---|
| Campaign | One integrated P07-E campaign with one campaign ID and linked evidence set |
| Candidates | (A) PostgreSQL FTS; (B) OpenSearch with authoritative authorization and authoritative record hydration; (C) Hybrid: PostgreSQL source of truth + OpenSearch derived search projection + authoritative authorization/hydration |
| Candidate hypothesis | Hybrid is prioritized for evaluation, not selected in advance |
| Workload source | P07-B Representative Workload Specification v1.0.0; Q01–Q18 operation families and lifecycle scenarios |
| Security/consistency contract | P07-C ACL and Consistency Specification v1.0.0 |
| Comparison contract | P07-D Architecture Comparison Specification v1.0.0 |
| Reproducibility/evidence | P07-A Benchmark Reproducibility Specification v1.0.0 |
| Test matrix | P07-E v1.0.0; 65 tests across DATA (6), SRCH (10), ACL (10), REV (6), CONS (13), REC (8), PERF (8), OPS (4) |
| Fixture rule | One frozen logical fixture contract and deterministic fixture identity, loaded/reconciled equivalently for all candidates |
| Measurement rule | End-to-end application/API behavior; engine-only timings must remain separately identified and cannot replace authorization, hydration, projection, or recovery costs |
| Gate order | Data integrity and functional correctness → security/zero-leak and revocation → consistency/recovery → performance/operations → comparison/ADR |
| Result rule | No arbitrary composite score, weights, thresholds, or inferred PASS; use P07-E dispositions and retain raw evidence |

## 3. Profile boundaries and non-inheritance

1. The existing **revision-007** profile remains frozen, unchanged, and historical. Its two-engine/six-query measurements are independent historical observations only.
2. This profile defines a **new, separately versioned three-candidate integrated campaign**. It does not modify, supersede, relabel, pool, or average revision-007 runs.
3. No revision-007 workload parameters are inherited as integrated-profile settings unless a future owner-approved profile manifest explicitly maps them. In particular, revision-007's document count, query set, concurrency, repetition counts, and cold/warm procedure are not silently reused.
4. P07-B's Q01–Q18 are workload families, not a claim that every query has a finalized query string, expected result set, corpus cardinality, or weighting. Those details belong in the frozen fixture/workload manifest.
5. The 65 P07-E test IDs and their hard-gate ordering are fixed by P07-E v1.0.0. Test-specific data values, candidate configuration and environment must be frozen before execution.
6. Any change to this profile's scope, workload, measurement semantics, or acceptance criteria requires a new profile version and explicit owner approval. Typographical/editorial corrections that do not alter meaning must be recorded.

## 4. Profile parameters

The following are intentionally **TBD / NOT APPROVED** until an accountable owner supplies or explicitly declines them. No numeric values are inferred from revision-007 or from tool defaults.

| Parameter | Required freeze artifact | Current disposition |
|---|---|---|
| Fixture cardinalities and entity/relation/revision/actor/policy distributions | Deterministic fixture manifest | TBD; P07-B defines dimensions, not approved counts |
| Fixture generator, seed, schema and expected-result hashes | Generator revision/hash and fixture manifest | TBD |
| Language/text distribution and analyzer/tokenization settings | Per-language fixture and candidate analyzer manifest | en/ru/de coverage is required; proportions and analyzer settings TBD |
| Concrete query definitions and expected result assertions | Versioned Q01–Q18 query catalogue and known-answer data | Families defined; concrete catalogue/labels TBD |
| Workload mix, operation rates and read/write lifecycle proportions | Workload manifest | TBD |
| Concurrency, arrival model, sustained/burst shape and duration | Load profile | TBD; no revision-007 inheritance |
| Cold/warm definitions, repeat counts, independent-run count and cache treatment | P07-A-compliant run protocol | TBD; no revision-007 inheritance |
| Candidate engine/runtime versions, topology and configuration | Per-candidate pinned manifest | TBD |
| Authoritative ACL/IAM contract, policy owner, principals, resource/action/context semantics | Approved policy contract and synthetic principal matrix | TBD; security tests cannot pass without it |
| Public projection freshness target | Numeric `W_public`, or explicit owner decision to mark freshness NOT EVALUABLE | TBD |
| Relevance acceptance | Adjudicated labels and method, or explicit NOT EVALUABLE decision | TBD |
| Recovery/retention assumptions | Event retention, replay, quarantine, rebuild, backup/restore and evidence-retention contract | TBD |
| RPO/RTO, availability/durability targets | Owner-approved operational targets, or explicit NOT EVALUABLE | TBD; do not invent |
| Execution environment and comparability | P07-A environment manifest: runner/hardware/OS/kernel/container/runtime/storage/network/cache details where available | TBD |
| Resource and cost envelope | Explicit CPU/memory/storage/network and spend ceilings, plus stop thresholds | TBD |
| Evidence location/access/retention | Immutable or content-addressed evidence location and access/retention rules | TBD |
| Disposable harness implementation scope | Explicit boundary for test-only adapters/instrumentation | P07-E allows bounded harness work within the campaign; no production adapter is authorized |

An explicit NOT EVALUABLE decision is valid only where P07-E permits it. It does not waive security, data integrity, revocation, or other hard correctness gates.

## 5. Candidate execution contract

### A — PostgreSQL FTS
- PostgreSQL is the candidate's authoritative record, relationship, revision and policy-data store.
- Search and required domain operations execute through the PostgreSQL path.
- Authorization, hydration, filtering, graph and response work remain part of the measured application path.

### B — OpenSearch with authoritative authorization
- OpenSearch performs search only; it is not the authority for access decisions.
- Every protected result and derived response element is checked against the authoritative policy/record source before disclosure.
- Search hits, snippets, highlights, facets/counts, autocomplete, graph paths, evidence, revisions and attachments are all within the zero-leak contract.

### C — Hybrid
- PostgreSQL is the source of truth for authoritative records, lifecycle and policy.
- OpenSearch is a derived projection for search.
- Authoritative authorization/hydration is required before protected disclosure; stale projections cannot restore revoked, unpublished, downgraded or tombstoned visibility.
- Event propagation, ordering, idempotency, gap detection, replay, reconciliation, rebuild and convergence are tested.

All candidates must implement equivalent externally observable API semantics for the same fixture and test assertions. Candidate-specific optimizations are permitted only inside the frozen resource envelope and must be recorded.

## 6. Frozen test matrix and execution order

The test matrix is exactly the 65 test IDs in P07-E v1.0.0:

| Suite | IDs | Count | Required disposition |
|---|---|---:|---|
| Data and fixture fidelity | DATA-01–06 | 6 | Exact logical parity; zero integrity violations |
| Search and domain behavior | SRCH-01–10 | 10 | Expected functional assertions; relevance separately evaluated |
| Authorization and non-disclosure | ACL-01–10 | 10 | Zero unauthorized disclosure; fail closed |
| Revocation and lifecycle security | REV-01–06 | 6 | Zero post-commit disclosure and zero stale-event resurrection |
| Projection, event and consistency | CONS-01–13 | 13 | Declared consistency contract, no silent gaps/divergence |
| Recovery and convergence | REC-01–08 | 8 | Exact logical convergence; no protected resurrection |
| Performance/resource | PERF-01–08 | 8 | Valid comparable raw evidence; thresholds only if approved |
| Operations | OPS-01–04 | 4 | Required signals and reproducible diagnosis/recovery evidence |
| **Total** | | **65** | |

Execution is one campaign, with mandatory internal sequence:
0. owner-input/readiness gate;
1. freeze profile, fixture, candidates and environment;
2. implement and validate bounded disposable harness/evidence capture;
3. establish fixture parity;
4. functional correctness;
5. security/zero-leak and revocation;
6. consistency/recovery;
7. performance/operations only for candidates passing applicable hard gates;
8. comparative analysis;
9. evidence-backed ADR and owner decision;
10. P-07 closure bundle and PCS read-back.

A hard-gate failure blocks performance ranking for the affected candidate. It does not erase the failed evidence. Confirmed disclosure, corruption, fixture mismatch, missing authoritative authorization, uncontrolled cost/resource breach, or untrustworthy evidence triggers the P07-E stop rule.

## 7. Outcome semantics

Test outcomes are limited to: **PASS, FAIL, BLOCKED, NOT EVALUABLE, NOT RUN, UNKNOWN / NOT CAPTURED**.

Candidate dispositions are limited to: **ELIGIBLE, INELIGIBLE, CONDITIONAL, NOT ASSESSED**.

- Missing evidence is not PASS.
- NOT EVALUABLE is not PASS.
- Any applicable hard correctness/security FAIL makes the candidate INELIGIBLE for performance ranking.
- Only ELIGIBLE candidates may be compared for performance/operational preference.
- If no candidate is ELIGIBLE, record NO SELECTION and the evidence/remediation gap.
- No arbitrary weighted score or unapproved numeric threshold may be introduced.

## 8. Required run and evidence identity

Before any run, the campaign manifest must pin at minimum:
- campaign ID and profile ID/version;
- P07-A/B/C/D/E exact source commits and content hashes;
- test-matrix version;
- fixture generator revision/hash, seed, fixture ID and expected-result hashes;
- candidate source revisions, versions, topology and complete relevant configuration;
- ACL contract revision and synthetic principal/policy matrix;
- workload and load-profile revision;
- environment/comparability manifest;
- resource/cost envelope;
- evidence destination and retention policy.

Each test record must link its raw inputs, outputs, traces/logs, assertions, outcome and limitation. Secrets must be redacted. Existing revision-007 artifacts remain separately addressable and are never pooled into the integrated campaign.

## 9. Explicit approval and authorization ledger

| Decision | Owner disposition | Effect |
|---|---|---|
| P07-E v1.0.0 package | **APPROVED — 2026-12-19** | One integrated P-07 campaign is accepted as the governing package |
| One-package/no-P07-F approach | **APPROVED — 2026-12-19** | Workstreams are coordinated under one campaign, not split into separately approved stages |
| Three-candidate comparison | **APPROVED AS EVALUATION SCOPE** | Evaluate PostgreSQL FTS, OpenSearch + authoritative ACL, and Hybrid |
| Hybrid priority | **APPROVED AS HYPOTHESIS ONLY** | Prioritize evaluation; do not predetermine selection |
| Revision-007 | **FROZEN / NO CHANGE** | No edit, relabel, extension, or new execution under revision-007 |
| Expanded integrated profile | **PREPARED; FINAL INPUT FREEZE PENDING** | This v1.0.0 defines structure and fixed scope; TBD inputs must be resolved or explicitly dispositioned |
| Expanded benchmark execution | **NOT AUTHORIZED** | Requires separate explicit owner authorization after readiness review |
| Production DDL/schema/migrations/ORM | **NOT AUTHORIZED** | P07-G10 remains a separate prerequisite |
| Production IAM/RLS/adapters | **NOT AUTHORIZED** | Test-only synthetic/disposable authorization instrumentation only within separately frozen scope |
| Provisioning/deployment | **NOT AUTHORIZED** | No infrastructure or production changes |
| Final engine/architecture selection | **NOT AUTHORIZED / NOT DECIDED** | Requires evidence-backed ADR and owner decision |
| PR #42 merge | **NOT AUTHORIZED** | Remains separate and unmerged |

## 10. Gate and project status at profile creation

- P07-G04: **OPEN**.
- P07-G10: **NOT PASSED**.
- P-07 closure: **NOT COMPLETE**.
- Physical-model acceptance: **NOT GRANTED**.
- Revision-007: **unchanged and frozen**.
- P07-E: **package approved; execution profile prepared; campaign not authorized to run**.
- PR #42: **must remain unmerged absent separate authorization**.

## 11. Readiness checklist before requesting execution authorization

The campaign may be presented for a single explicit start authorization only after the following are complete:

- [ ] Exact P07-A/B/C/D/E source commits and hashes recorded.
- [ ] Fixture cardinalities/distributions, generator, seed and expected-result contract frozen.
- [ ] Q01–Q18 concrete operation/query definitions and known-answer assertions frozen.
- [ ] Three candidate revisions, engine/runtime versions, topology and configurations pinned.
- [ ] Authoritative ACL policy contract and test-principal matrix approved.
- [ ] `W_public` approved numerically or explicitly marked NOT EVALUABLE.
- [ ] Relevance labels/method approved or explicitly marked NOT EVALUABLE.
- [ ] Recovery, event-retention, replay, rebuild, backup/restore and operational assumptions approved.
- [ ] Environment manifest and resource/cost stop limits approved.
- [ ] Evidence location, access, integrity and retention rules fixed.
- [ ] Disposable harness scope and known-answer validation criteria fixed.
- [ ] Revision-007 freeze and all non-authorized production/merge boundaries reconfirmed.

After this checklist is evidenced, present one concise readiness record and request one explicit authorization to execute the entire P07-E campaign. Until then, do not start expanded benchmark runs or represent the campaign as execution-ready.

## 12. Change control

This profile is versioned. Any substantive change to candidate scope, fixture/workload, concurrency/repetition/cache semantics, measurement boundaries, test matrix, acceptance rules, or resource envelope requires a new version and explicit owner approval. Every campaign run records the exact profile version. No silent parameter drift is permitted.
