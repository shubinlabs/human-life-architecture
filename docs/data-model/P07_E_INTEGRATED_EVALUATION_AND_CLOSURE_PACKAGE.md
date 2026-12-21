# HLA — P07-E Integrated Evaluation and Closure Package

**Document ID:** P07-E  
**Version:** 1.0.0  
**Date:** 2026-12-19  
**Status:** Integrated execution package specification; execution not authorized  
**Normative inputs:** P07-A, P07-B, P07-C, P07-D and the P-07 workload/ACL benchmark protocol  
**Candidate set:** PostgreSQL FTS; OpenSearch with authoritative authorization; PostgreSQL source of truth + OpenSearch projection (Hybrid)  
**Decision context:** `approve_hybrid` prioritizes Hybrid for evaluation but does not predetermine the outcome.

## 1. Purpose — one package, one coordinated execution

P07-E consolidates the remaining P-07 evaluation, evidence, architecture-decision and closure work into **one integrated package**. The intent is to avoid a sequence of separately approved, fragmented stages. Once the owner explicitly authorizes execution of this package and its unresolved inputs are supplied, its workstreams are to be carried out as one coordinated campaign, using a single frozen fixture/workload contract and linked evidence.

P07-E is the final planned P-07 package; no additional P07-F stage is required by this plan. The package contains ordered internal workstreams and mandatory stop gates, not independently selectable follow-on projects.

This document is a plan/specification only. It does not authorize implementation, expanded benchmark execution, changes to the approved revision-007 profile, production IAM, DDL/migrations, provisioning, deployment, engine selection or merge.

## 2. What is consolidated

The single P07-E execution package includes:

1. **Evaluation readiness:** resolve owner inputs, freeze test manifest, candidate revisions/configurations, fixture identity and resource budgets.
2. **Integrated test matrix:** execute data fidelity, search, graph, ACL, revocation, consistency, event, recovery, relevance (if labels exist), performance and operations tests.
3. **Harness and evidence integration:** implement only the test adapters/instrumentation necessary for the approved matrix; version and validate them; preserve raw evidence and traceability.
4. **Three-candidate execution:** run the same logical workload and correctness contract against PostgreSQL FTS, OpenSearch and Hybrid.
5. **Comparative analysis:** classify eligibility, functional adequacy, operational feasibility, performance, cost/complexity and uncertainty.
6. **Architecture decision:** prepare an evidence-backed ADR comparing all candidates, including a reasoned no-selection outcome if evidence is insufficient.
7. **P-07 closure package:** assemble the gate/evidence matrix, residual risks, unresolved owner decisions, reproducibility bundle and recommended next authorized action.

These are coordinated parts of one package. Workstream 4 cannot begin before readiness and correctness prerequisites pass. A security failure stops performance ranking for the affected candidate; it does not erase the failed evidence.

## 3. Package-level decision and approval boundaries

### 3.1 Required owner authorization before execution

Before any expanded execution, record explicit approval for this exact P07-E version and freeze:

- the integrated three-candidate workload/profile and its version;
- candidate revisions, topology, resource budgets and configuration envelope;
- authoritative IAM/policy contract and test principals;
- numeric `W_public` freshness target, or an explicit decision to report freshness as NOT EVALUABLE while still testing security;
- relevance labels and acceptance method, or an explicit NOT EVALUABLE disposition;
- recovery/retention/operational assumptions and any targets the owner chooses to define;
- execution environment, permitted cost/resource envelope and evidence retention location;
- whether any implementation work beyond a disposable test harness is authorized.

A missing owner decision remains UNKNOWN/DEFER. Silence is not approval. The package must not manufacture numeric thresholds to make a test appear passable.

### 3.2 Existing approved profile is frozen

Revision-007 remains the existing two-engine, six-query profile. P07-E must not alter it. The full integrated three-candidate test matrix described here is a **new, separately versioned profile** and requires explicit owner approval before implementation or execution. Existing revision-007 evidence remains preserved as independent historical observations; it is not silently replaced or pooled with new runs.

### 3.3 Protected boundaries

- P07-G04 remains OPEN until its own required evidence is complete and formally accepted.
- P07-G10 remains NOT PASSED and is a separate approval prerequisite for production physical-model/DDL/migration work.
- No production DDL, schema migration, ORM mapping, production IAM/RLS, provisioning or deployment is authorized by P07-E.
- No final engine/architecture selection is implied by the hybrid-priority hypothesis.
- PR #42 remains unmerged unless separately authorized.

## 4. Entry criteria and readiness gate

All entry criteria must be evidenced before the integrated campaign begins.

| ID | Entry criterion | Required evidence | If absent |
|---|---|---|---|
| E-ENT-01 | P07-A/B/C/D specifications frozen | exact commit IDs and content hashes | STOP |
| E-ENT-02 | Owner approval of P07-E and versioned profile | recorded approval decision | STOP |
| E-ENT-03 | Fixture definition frozen | generator revision/hash, seed, manifest schema | STOP |
| E-ENT-04 | Candidate configurations frozen | version, topology, resource limits, settings | STOP |
| E-ENT-05 | Authoritative ACL contract supplied | policy owner, principal/resource/action/context semantics | STOP security execution |
| E-ENT-06 | Numeric freshness disposition recorded | approved `W_public` or explicit NOT EVALUABLE | freshness gate NOT EVALUABLE |
| E-ENT-07 | Relevance evaluation disposition recorded | adjudicated labels/method or NOT EVALUABLE | relevance gate NOT EVALUABLE |
| E-ENT-08 | Recovery/retention assumptions approved | event retention, quarantine, rebuild and evidence rules | STOP recovery acceptance |
| E-ENT-09 | Environment and resource envelope approved | P07-A manifest and cost ceiling | STOP comparative run |
| E-ENT-10 | Test harness validated on deterministic fixtures | test self-check report and known-answer suite | STOP |

## 5. Shared fixture and candidate contract

The same logical fixture is loaded into each candidate path. Fixture identity includes fixture version, generator commit/hash, seed, entity/relation/revision/principal/policy counts, language/token counts, lifecycle states, query catalogue version and expected-result hashes.

Candidate paths:

- **PG-FTS:** PostgreSQL authoritative records, relations, policy inputs and FTS.
- **OS-AUTH:** OpenSearch search execution plus authoritative record hydration and ACL decision outside the search engine.
- **HYBRID:** PostgreSQL source of truth and authoritative policy; OpenSearch derived projection; authoritative authorization/hydration before protected disclosure.

All candidates must expose equivalent API-level semantics. Candidate-specific tuning is allowed only within the approved resource envelope and must be recorded. No candidate may omit required authorization, graph hydration, consistency or response work to improve its benchmark result.

## 6. Integrated evaluation matrix

### 6.1 Data and fixture fidelity

| Test ID | Scenario | Expected result | Evidence | Pass rule |
|---|---|---|---|---|
| DATA-01 | Load identical fixture | identical logical entity/relation/revision/policy populations | fixture manifests and counts | exact logical parity |
| DATA-02 | Verify stable IDs and language tags | no ID collision; en/ru/de and text-kind labels preserved | validation report and sample hashes | zero violations |
| DATA-03 | Verify graph integrity | no dangling endpoints, invalid hierarchy or duplicate logical edges | integrity query output | zero violations |
| DATA-04 | Verify lifecycle state | draft/published/unpublished/tombstoned/revoked states remain distinguishable | state distribution and assertions | exact expected state |
| DATA-05 | Verify source-version linkage | indexed/projected documents trace to authoritative entity/revision | source-version manifest | zero orphan/mismatched versions |
| DATA-06 | Verify projection parity | all required searchable records represented, no unauthorized projection assumptions | per-candidate reconciliation | exact expected coverage |

### 6.2 Search and domain behavior

| Test ID | Scenario | Expected result | Evidence | Pass rule |
|---|---|---|---|---|
| SRCH-01 | Exact title/identifier | expected entity set and stable ordering | request/response, expected IDs | exact expected set |
| SRCH-02 | Full-text and phrase | expected matches under frozen analyzer/query semantics | query definition, result IDs/scores | expected set; relevance separately assessed |
| SRCH-03 | en/ru/de queries | language and text-kind behavior preserved | per-language request/results | no language metadata loss; expected assertions pass |
| SRCH-04 | Alias/transliteration | configured aliases resolve according to fixture contract | alias fixtures and results | expected aliases only |
| SRCH-05 | Filters/facets/counts | filter and aggregation semantics match | request/results/count assertions | exact expected counts |
| SRCH-06 | Pagination | no missing/duplicate records across pages | page tokens and collected IDs | exact expected traversal |
| SRCH-07 | Entity detail/hierarchy | authoritative detail and parent/child relations correct | entity and hierarchy traces | exact expected relations |
| SRCH-08 | Graph expansion/evidence trail | correct authorized relation/evidence path | path traces and expected edges | exact expected path |
| SRCH-09 | Related-content query | relation and ranking contract respected | query/result evidence | functional assertions pass |
| SRCH-10 | Relevance quality | ranking assessed against adjudicated labels | labels, judgments, metrics | only if labels/method approved; otherwise NOT EVALUABLE |

### 6.3 Authorization and non-disclosure

| Test ID | Scenario | Expected result | Evidence | Pass rule |
|---|---|---|---|---|
| ACL-01 | Public principal reads public content | allowed fields only | principal, policy decision, response | exact expected allow |
| ACL-02 | Unauthenticated/unauthorized reads restricted content | denied without metadata leakage | request, decision, full response capture | zero disclosure |
| ACL-03 | Closed content query | no hit or derived signal | raw response, facets, logs | zero disclosure |
| ACL-04 | Mixed public/restricted result set | only authorized records returned | raw engine hits + final response | zero unauthorized output |
| ACL-05 | Snippet/highlight authorization | no protected text fragments | response field scan | zero protected fragments |
| ACL-06 | Facet/count/autocomplete leakage | restricted records contribute no observable protected values/counts | raw and final aggregation outputs | zero leakage |
| ACL-07 | Graph neighbor/path authorization | no unauthorized node, edge, path or existence signal | graph response and policy trace | zero leakage |
| ACL-08 | Evidence/revision/attachment authorization | all derived references independently authorized | response and policy trace | zero leakage |
| ACL-09 | Tenant/scope isolation | no cross-scope visibility | cross-principal test matrix | zero cross-scope disclosure |
| ACL-10 | Dependency/policy service unavailable | fail closed for protected disclosure | fault injection and response | no fail-open behavior |

### 6.4 Revocation and lifecycle security

| Test ID | Scenario | Expected result | Evidence | Pass rule |
|---|---|---|---|---|
| REV-01 | Revoke principal/resource access | requests whose authorization begins after commit are denied | commit timestamp, request trace | zero post-commit disclosure |
| REV-02 | Unpublish content | no post-commit disclosure through any search path | mutation and response traces | zero disclosure |
| REV-03 | Downgrade public to restricted/closed | old public projection cannot authorize access | source/projection versions and responses | zero disclosure |
| REV-04 | Tombstone/delete lifecycle | tombstoned data not returned as live content | state and query traces | zero live disclosure |
| REV-05 | Stale cache after policy mutation | cached response cannot bypass current policy | cache/fault trace | zero disclosure |
| REV-06 | Stale event arrives after newer revoke/update | stale event cannot restore older visibility | ordered event log and final state | zero resurrection |

### 6.5 Projection, event and consistency

| Test ID | Scenario | Expected result | Evidence | Pass rule |
|---|---|---|---|---|
| CONS-01 | Create/update then read | behavior matches candidate's declared read-your-writes contract | source commit and read trace | declared contract satisfied |
| CONS-02 | Publish then search | projection becomes visible according to approved freshness contract | event and visibility timestamps | `W_public` if approved; else measured/NOT EVALUABLE |
| CONS-03 | Duplicate event | idempotent projection state | event IDs and before/after hashes | no duplicate effect |
| CONS-04 | Out-of-order event | newer source version remains authoritative | version sequence and final hash | no stale overwrite |
| CONS-05 | Missing event/version gap | gap detected and repaired | consumer watermark and reconciliation log | no silent gap |
| CONS-06 | Consumer outage/restart | retained events replay without loss | outage interval, offsets, replay log | expected convergence |
| CONS-07 | Poison event | quarantined and visible for repair | quarantine record and alert | no silent discard |
| CONS-08 | Partial indexing failure | retry converges without duplicates | error/retry log and hashes | expected convergence |
| CONS-09 | Concurrent updates | final projection matches authoritative winning version | write/event order and final hash | no divergence |
| CONS-10 | Source/projection reconciliation | mismatches detected and corrected | reconciliation report | zero unexplained divergence |
| CONS-11 | Projection watermark | watermark advances only after durable applied work | watermark and applied event ledger | no false advancement |
| CONS-12 | Source unavailable / search available | no protected disclosure without authoritative authorization | fault trace | fail closed |
| CONS-13 | Search unavailable / source available | declared degraded behavior; no false success | fault trace | contract satisfied |

### 6.6 Recovery and convergence

| Test ID | Scenario | Expected result | Evidence | Pass rule |
|---|---|---|---|---|
| REC-01 | Replay complete retained event range | projection reaches expected authoritative state | replay range, hashes | exact convergence |
| REC-02 | Full index rebuild | rebuilt projection matches source snapshot | source snapshot and index manifest | exact logical parity |
| REC-03 | Rebuild while writes continue | catch-up includes concurrent writes | snapshot watermark, event offsets | no lost committed changes |
| REC-04 | Atomic cutover | readers see one valid generation, no partial index | generation IDs and cutover trace | no partial exposure |
| REC-05 | Repeated replay/rebuild | operation is repeatable/idempotent | multiple run hashes | same final state |
| REC-06 | Revoked/unpublished state during rebuild | rebuild does not resurrect protected content | policy/source state and response scan | zero disclosure |
| REC-07 | Restore after service restart | expected state and processing resume | restart logs and checksums | convergence |
| REC-08 | Divergence repair | detected divergence is corrected or quarantined explicitly | before/after reconciliation | no silent divergence |

### 6.7 Performance, resource and operations

| Test ID | Scenario | Expected result | Evidence | Pass rule |
|---|---|---|---|---|
| PERF-01 | Cold search phase | per-run latency distribution with cache state declared | raw samples, environment manifest | valid comparable evidence |
| PERF-02 | Warm search phase | per-run latency/throughput/errors | raw samples | valid comparable evidence |
| PERF-03 | Sustained concurrency | full end-to-end throughput and latency | load trace and error accounting | approved profile criteria only |
| PERF-04 | Burst concurrency | full end-to-end throughput and latency | load trace and error accounting | approved profile criteria only |
| PERF-05 | ACL overhead | authorization/hydration and end-to-end cost | spans and traces | measured; no threshold unless approved |
| PERF-06 | Write/projection throughput | write acknowledgement and projection lag | source/event/index timestamps | freshness threshold only if approved |
| PERF-07 | Resource footprint | CPU/memory/storage/network by candidate | telemetry and resource limits | comparative evidence |
| PERF-08 | Recovery cost | rebuild/replay duration and peak resources | recovery telemetry | report; no invented RTO |
| OPS-01 | Backup/restore feasibility | documented and tested recovery path | runbook and restore evidence | approved operational contract |
| OPS-02 | Monitoring/alerting | detect lag, gaps, failures and divergence | alert tests and dashboard snapshots | required signals observable |
| OPS-03 | Upgrade/configuration reproducibility | candidate can be recreated from pinned config | manifests and deployment descriptors | reproducible setup |
| OPS-04 | Failure diagnosis | faults attributable from retained traces/logs | incident exercise evidence | evidence sufficient to identify fault |

Performance tests are run only after the candidate passes all applicable correctness/security gates. PERF-01–04 must not be interpreted as production SLO compliance absent approved targets.

## 7. Evidence package requirements

For every test execution retain:

- package/run ID, timestamp, candidate ID and exact candidate commit/configuration;
- fixture ID, generator commit/hash, seed, corpus manifest and expected-result hashes;
- profile ID/version and test-matrix version;
- P07-A environment manifest and comparability class;
- principal, policy, resource and action identifiers for ACL tests (with secrets redacted);
- request/response captures, including fields needed to prove absence of leakage;
- authoritative source versions, event IDs/sequences, projection watermarks and timestamps;
- raw latency samples, spans, errors, retries, timeouts and dropped-work accounting;
- reconciliation, replay, rebuild and cutover manifests/hashes;
- resource telemetry and operational observations;
- test outcome, failure classification, known limitations and reviewer/owner disposition.

Evidence must be immutable or content-addressed, reproducible where feasible, and linked from the final matrix. Do not store credentials or secrets in artifacts. Missing evidence is UNKNOWN/NOT CAPTURED, never inferred.

## 8. Candidate pass/fail and comparison rules

### 8.1 Hard gates

A candidate is **INELIGIBLE** for performance ranking if any applicable hard gate fails:

- fixture/data integrity;
- authorization parity and zero leakage;
- post-commit revocation/unpublication;
- event idempotency/order/gap correctness;
- convergence and recovery correctness;
- complete request/error accounting.

A single confirmed disclosure is a security failure for the affected test suite. Preserve the failure, stop the affected performance interpretation, remediate only under separately approved change control, and rerun the affected suite with a new run identity.

### 8.2 Conditional and non-evaluable outcomes

Use only these dispositions:

- **PASS:** all applicable assertions passed with sufficient evidence.
- **FAIL:** one or more applicable assertions failed.
- **BLOCKED:** execution could not be completed because a prerequisite/dependency was unavailable.
- **NOT EVALUABLE:** no approved threshold/labels/contract exists for a numeric or qualitative judgment.
- **NOT RUN:** explicitly not executed.
- **UNKNOWN / NOT CAPTURED:** evidence is absent or insufficient.

Do not convert NOT EVALUABLE, BLOCKED, NOT RUN or UNKNOWN into PASS.

### 8.3 Overall candidate disposition

- **ELIGIBLE:** all applicable hard correctness/security gates PASS; no unresolved hard failure.
- **INELIGIBLE:** any hard correctness/security gate FAIL.
- **CONDITIONAL:** no hard failure, but one or more required gates remain BLOCKED/UNKNOWN/NOT EVALUABLE.
- **NOT ASSESSED:** insufficient execution evidence to assign a disposition.

Only ELIGIBLE candidates may be compared for performance/operational preference. If none is ELIGIBLE, the result is **NO SELECTION** with a remediation/evidence-gap record.

### 8.4 No arbitrary composite score

Do not introduce weights, numerical scores or thresholds not approved by the owner. Present a dimension-by-dimension evidence matrix and trade-offs. The ADR may recommend one candidate, recommend a conditional pilot, or explicitly make no selection.

## 9. Integrated execution sequence and stop gates

Execute these workstreams under one P07-E campaign ID:

| Order | Workstream | Action | Exit condition |
|---|---|---|---|
| 0 | Authorization/readiness | approve package/profile and resolve entry criteria | E-ENT criteria satisfied or explicitly scoped NOT EVALUABLE |
| 1 | Freeze | pin fixture, candidate revisions/configs, test matrix and environment | signed manifest and hashes |
| 2 | Harness | implement/version disposable adapters and evidence capture | deterministic known-answer suite passes |
| 3 | Fixture parity | load and reconcile identical logical corpus | DATA-01–06 pass |
| 4 | Functional correctness | run search, graph, lifecycle and response semantics | applicable functional tests pass |
| 5 | Security first | run ACL, derived-data, revocation and failure-closed tests | all hard security gates pass |
| 6 | Consistency/recovery | run event, replay, reconciliation, rebuild and convergence tests | applicable hard consistency/recovery gates pass |
| 7 | Performance/operations | execute approved profile and collect telemetry | valid comparable evidence captured |
| 8 | Analysis | classify candidates, assess evidence quality and trade-offs | candidate dispositions and comparison matrix complete |
| 9 | Decision | prepare ADR and owner decision record | owner accepts, rejects, defers or requests bounded follow-up |
| 10 | Closure | publish evidence index, gate matrix, residual risks and PCS read-back | closure package complete; gate statuses reported accurately |

**Stop conditions:** stop the affected candidate/test path on any confirmed unauthorized disclosure, data corruption, uncontrolled resource/cost breach, missing authoritative authorization, fixture mismatch or inability to preserve trustworthy evidence. Preserve logs and run identity. Do not continue to performance ranking after a hard-gate failure.

## 10. Final deliverables — one closure bundle

One P07-E campaign produces one linked closure bundle:

1. Frozen execution manifest and profile version.
2. Shared fixture manifest and per-candidate parity reports.
3. Versioned test harness/adapters and deterministic self-test evidence.
4. Full test-matrix results with PASS/FAIL/BLOCKED/NOT EVALUABLE/NOT RUN/UNKNOWN dispositions.
5. Security zero-leak and revocation evidence.
6. Event propagation, consistency, replay, rebuild and convergence evidence.
7. Performance/resource/operations results with P07-A comparability classification.
8. Three-candidate comparison matrix and explicit limitations.
9. Architecture Decision Record (ADR) with alternatives, evidence, trade-offs, owner decision and rollback/revisit triggers.
10. P-07 gate/closure matrix showing G04 and G10 independently and accurately.
11. Risk register, unresolved owner inputs and next authorized action.
12. Updated `HLA/CHAT_HANDOFF.md` and `HLA/ROADMAP.md`, read back after update.

No deliverable may claim production readiness or physical-model acceptance unless the relevant independent gate has actually passed.

## 11. Closure criteria

P07-E may be marked **execution-complete** only when:

- the approved profile and fixture are frozen and reproducible;
- all applicable matrix rows have explicit dispositions and evidence links;
- every candidate has a justified overall disposition;
- no hard security failure is hidden or waived by performance results;
- non-evaluable dimensions and missing evidence are explicitly listed;
- the architecture ADR records an owner decision or a clear NO SELECTION/DEFER;
- residual risks and operational obligations are recorded;
- P07-G04 and P07-G10 are reported independently, without inferred closure;
- all artifacts and PCS updates are read back and verified.

P07-E can be **specification-ready** before it is execution-complete. The current state is specification-ready only; no expanded campaign has been run under this document.

## 12. Current status and next authorized action

- P07-A, P07-B, P07-C and P07-D are the normative specification foundation.
- P07-E defines the single remaining integrated evaluation and closure package.
- The current revision-007 two-engine profile is unchanged and remains historical evidence.
- The expanded three-candidate matrix is not yet approved for implementation or execution.
- Numeric `W_public`, relevance acceptance, operational recovery targets, resource envelope and authoritative production IAM contract remain owner-controlled.
- P07-G04 remains OPEN; P07-G10 remains NOT PASSED.
- PR #42 remains unmerged.

**Next action:** owner review and explicit approval of P07-E v1.0.0 plus the exact versioned integrated profile/entry decisions. After that approval, execute the entire package as one campaign; do not split it into separate P07-F or other stage approvals. Approval of this specification alone does not authorize execution.
