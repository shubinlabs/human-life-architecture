# HLA — P07-D architecture comparison specification

**Document ID:** P07-D  
**Version:** 1.0.0  
**Date:** 2026-12-19  
**Status:** Comparative design and evaluation specification; no architecture selected  
**Depends on:** P07-A Benchmark Reproducibility Specification v1.0.0; P07-B Representative Workload Specification v1.0.0; P07-C ACL and Consistency Specification v1.0.0; P-07 workload/ACL benchmark protocol  
**Decision context:** Owner decision `approve_hybrid`; hybrid is the leading hypothesis, not a predetermined winner.

## 1. Purpose and decision boundary

This specification defines a fair, evidence-based comparison of three candidate search/data architectures for HLA:

1. **PostgreSQL FTS:** PostgreSQL is authoritative for domain records, relations, visibility and search.
2. **OpenSearch:** OpenSearch provides the search index; PostgreSQL (or the declared authoritative owner service) remains the trusted source for records and authorization. OpenSearch is not an authorization authority.
3. **Hybrid:** PostgreSQL is the source of truth and OpenSearch is a derived search projection; authorization is evaluated against authoritative policy before protected data is disclosed.

The comparison must use one logical HLA dataset, the same representative workload, the same authorization contract, and the same correctness and recovery expectations. It must assess data fidelity, search behavior, authorization, consistency, recovery, operational complexity and performance—not latency alone.

This is a specification, not an implementation or execution authorization. It does not select an engine, approve production architecture, alter the revision-007 benchmark profile, authorize expanded workload execution, set numeric SLO/RPO/RTO values, approve production DDL/schema/migrations, provision services, or close P07-G04/P07-G10. The existing hybrid-priority decision is a comparison priority only.

## 2. Normative inputs and precedence

Apply the documents in this order:

- **P07-A** governs run identity, environment manifests, measurement semantics, cache classification, run-level comparisons, evidence integrity and limits on conclusions.
- **P07-B** governs logical entity families, fixture distributions, en/ru/de text, Q01–Q18 operations, read/write lifecycle scenarios, candidate execution paths and fixture manifests.
- **P07-C** governs visibility classes, authoritative authorization, derived-data disclosure, revocation/unpublication, event propagation, freshness, replay, recovery, convergence and zero-leak acceptance.
- The owner-approved benchmark protocol governs the currently approved revision-007 measurement profile.

If a candidate implementation or a proposed test conflicts with a normative input, record the conflict; do not silently weaken the shared contract. P07-C security requirements take precedence over search availability, speed or projection freshness.

## 3. Common comparison contract

All three candidates must be evaluated against:

- the same logical fixture version, generator revision/hash, seed and record/relation content;
- the same entity, relation, revision, principal, policy and language distributions for a given comparison;
- the same Q01–Q18 operation semantics and expected-result definitions;
- the same authorization decisions for the same principal/resource/action/context;
- the same visibility and publication states, including restricted and closed content;
- the same mutation sequence and event history for lifecycle tests;
- the same correctness assertions, including zero-leak and post-revocation behavior;
- the same client-visible response contract, pagination, ordering and error semantics;
- equivalent hardware, resource limits, network placement, service versions and measurement boundaries wherever feasible.

Every difference that cannot be equalized must be recorded in the P07-A environment/comparability manifest and its effect assessed per metric. Candidate-specific tuning is permitted only when documented, reproducible, and consistent with the same resource budget and semantic contract. Report both default/configuration-baseline behavior and tuned behavior separately; do not hide tuning costs.

A candidate must not gain an apparent performance advantage by omitting graph hydration, ACL checks, freshness checks, lifecycle work, error accounting or response fields required of the other candidates.

## 4. Candidate architecture definitions and trust boundaries

### 4.1 PostgreSQL FTS

- PostgreSQL stores authoritative domain entities, relationships, revisions, publication state and access policy inputs.
- Search documents/vectors and relational filters are maintained within PostgreSQL.
- Search and graph retrieval may use SQL/FTS and relational joins, but every returned item and derived value must satisfy P07-C.
- Authorization must be enforced at the authoritative boundary; database row-level security may be evaluated as an implementation option but is not assumed to exist or be production-approved.
- Index maintenance, text-vector updates, relation traversal and policy evaluation costs are included in the candidate's measured work.

### 4.2 OpenSearch

- OpenSearch is the search execution engine and holds a derived or synchronized representation of searchable content.
- The authoritative record, publication state and access decision remain outside OpenSearch unless a future owner decision explicitly changes the trust model.
- OpenSearch hits, IDs, scores, snippets, highlights, facets, counts, autocomplete suggestions and graph-like fields are untrusted candidate data until checked against authoritative state and policy.
- The comparison must include the cost and latency of authoritative hydration/authorization and filtering, not report raw OpenSearch query latency as end-to-end application latency.
- Stale or missing documents must not cause unauthorized disclosure or override authoritative revocation/unpublication.

### 4.3 Hybrid PostgreSQL + OpenSearch

- PostgreSQL is the authoritative write and policy store.
- OpenSearch is a derived search projection updated through the P07-C propagation contract.
- Query execution may begin in OpenSearch, but authoritative authorization and required record hydration occur before protected results or derived metadata are returned.
- Measure projection lag, outbox/event processing, retries, reconciliation, replay and rebuild costs in addition to query performance.
- Include operational costs of operating two data systems and their failure modes.

### 4.4 Common authorization invariant

No candidate may disclose protected information unless the authoritative policy decision allows the exact principal, action, resource and context at the time required by P07-C. Search indexes are not policy authorities. Filtering only after returning a response to the client is prohibited. Candidate-specific implementation may differ, but the externally observable security contract must be identical.

## 5. Comparison dimensions

For each dimension, record design assessment, executable test evidence (when authorized), observed metrics, unresolved assumptions and confidence. Do not collapse all dimensions into one score without an owner-approved weighting model.

| Dimension | Required comparison |
|---|---|
| Data fidelity | Entity/relation/revision coverage, language preservation, stable IDs, aliases, lifecycle state and source-version traceability |
| Search behavior | Exact/full-text/phrase/multilingual queries, relevance, facets, filters, pagination, typo/alias behavior where specified |
| Graph and domain reads | Relation expansion, hierarchy, evidence trails, graph hydration, fan-out and duplicate/missing edges |
| Authorization | Authoritative decision path, scope isolation, protected hit filtering and authorization cost |
| Derived-data leakage | Snippets, highlights, counts, facets, autocomplete, URLs, graph edges and side channels |
| Revocation/unpublication | Post-commit denial, stale projection behavior, cache invalidation and stale-event non-resurrection |
| Write and projection path | Write amplification, transaction/outbox behavior, event delivery, indexing throughput and failure isolation |
| Consistency/freshness | Read-your-writes, version visibility, projection lag, ordering, duplicate/missing event handling and watermark convergence |
| Recovery | Retry, quarantine, replay, reconciliation, full rebuild, catch-up, cutover and recovery correctness |
| Performance | Query/end-to-end latency, throughput, error rate, resource use, indexing/update cost and concurrency behavior |
| Operations | Deployment components, monitoring, backup/restore, upgrades, capacity management, incident/debug complexity |
| Cost/complexity | Infrastructure footprint, duplicated storage, operational burden, scaling model and implementation complexity |

### 5.1 Performance boundaries

Report at least the following separately where the authorized workload supports them:

- raw search-engine execution time;
- authoritative authorization time;
- record/graph hydration time;
- projection/event processing time;
- complete end-to-end request time;
- write acknowledgement and projection visibility time;
- recovery/rebuild duration and resource consumption;
- CPU, memory, storage and network use.

Raw engine latency is diagnostic only. Architecture-level comparisons must use the same end-to-end semantic boundary and include required authorization and hydration. Do not add unlike timings together if their boundaries overlap; define the instrumentation boundary before measurement.

### 5.2 Relevance and result quality

Performance does not establish search quality. Use the shared query catalogue and expected-result judgments/fixtures. Report recall/precision or other ranking measures only when relevance labels and evaluation methodology are defined. If no adjudicated relevance set exists, mark relevance quality NOT EVALUABLE; do not infer it from hit counts or latency.

## 6. Shared correctness and security gates

A candidate is not eligible for performance ranking unless it passes the applicable correctness gates:

1. Fixture parity: identical logical entities, relations, revisions, policies and expected query results.
2. Structural integrity: no missing/duplicate entities, dangling edges, invalid hierarchy or source-version mismatch.
3. Language integrity: language tags, original/translated/alias distinctions and Unicode content are preserved.
4. Authorization parity: identical policy inputs produce identical allow/deny outcomes.
5. Search disclosure: zero unauthorized IDs, titles, snippets, highlights, URLs, facet/count contributions or autocomplete disclosures.
6. Graph disclosure: zero unauthorized relation, path, neighbor, evidence or hierarchy disclosures.
7. Revocation/unpublication: zero disclosures for requests whose authorization begins after the authoritative mutation commit, consistent with P07-C.
8. Event integrity: duplicate delivery is idempotent; out-of-order/stale events cannot overwrite newer state; gaps are detected and repaired.
9. Convergence: projection state converges to the authoritative source after the defined event/reconciliation process; no silent divergence.
10. Recovery: replay and rebuild restore the expected projection without resurrecting revoked/unpublished content.
11. Accounting: every requested operation is reconciled to success, expected denial or explicit failure; no hidden dropped work.
12. Response parity: pagination, filtering, error semantics and required fields satisfy the common API contract.

**Security failures are hard failures.** A single unauthorized disclosure or stale-event resurrection fails the candidate's security gate for that test suite. A candidate that fails a hard correctness gate must not be ranked as a faster valid architecture. Fixes require a new identified test execution; do not erase failed evidence.

## 7. Consistency and failure-injection scenarios

The comparison test plan must include, where the workload harness can represent them:

- create/update followed by immediate read;
- publish followed by search visibility;
- unpublish and access downgrade followed by requests started after commit;
- revoke principal/resource access while stale search documents remain;
- duplicate event delivery;
- out-of-order delivery and stale version arrival;
- event delay, temporary consumer outage and consumer restart;
- missing sequence/version gap and reconciliation;
- poison event quarantine and subsequent repair;
- partial indexing failure and retry;
- concurrent updates to the same logical entity;
- full projection rebuild while writes continue;
- rebuild catch-up and cutover;
- stale cache or cached search response after policy mutation;
- replay after a prior successful projection;
- authoritative source unavailable while search service remains available, and the inverse.

For each scenario define initial state, operation/event sequence, expected authoritative state, expected projection state, allowed response behavior, security assertion, recovery action and evidence captured. Availability behavior under dependency failure must be described explicitly; fail-open authorization is not allowed.

## 8. Freshness and consistency acceptance

P07-C intentionally leaves numeric public-content freshness window `W_public` unapproved. Therefore:

- record observed source-commit-to-search-visibility lag distributions per mutation/query class;
- report p50/p95/p99, maximum observed lag, sample count, failures and measurement boundary;
- distinguish public-content freshness from security mutation enforcement;
- do not declare a numeric freshness pass/fail until the owner approves `W_public`;
- do not use the freshness window to relax immediate post-commit authorization/revocation requirements;
- do not invent RPO/RTO, durability or availability objectives.

Until the threshold is approved, public projection freshness is **NOT EVALUABLE against a numeric acceptance target**. Security correctness remains evaluable and mandatory.

## 9. Recovery and operational comparison

For each candidate, document and (only when authorized) test:

- authoritative backup and restore boundary;
- search/index backup strategy and whether index can be rebuilt;
- event/outbox retention and replay horizon;
- idempotency and ordering mechanism;
- dead-letter/quarantine visibility and operator workflow;
- reconciliation method and divergence detection;
- rebuild resource profile, catch-up strategy and cutover safety;
- behavior during partial outage and dependency restoration;
- operational alerts, dashboards and evidence retention.

A derived index must be demonstrably reconstructible from authoritative data plus retained events/fixtures. If a candidate cannot meet the common recovery contract, state the gap rather than weakening the contract for that candidate. No RPO/RTO target is implied by this requirement.

## 10. Measurement and analysis protocol

When execution is separately authorized:

1. Freeze candidate revisions, configuration, resource limits, fixture version, seed and workload definition.
2. Produce a common fixture manifest and candidate-specific projection manifests.
3. Validate fixture parity and all hard correctness gates before performance runs.
4. Capture P07-A environment manifests and immutable run/artifact identities.
5. Execute the owner-approved profile unchanged unless a new profile is explicitly approved and versioned.
6. Run each candidate under equivalent topology/resource constraints; document unavoidable differences.
7. Separate cold/warm, sustained/burst, read/write, authorization, projection and recovery phases.
8. Preserve raw samples, errors, event traces, query plans, resource telemetry and artifact hashes.
9. Compare complete workflow executions as independent observations; do not pool nested samples or average run-level percentiles.
10. Report per-candidate results, absolute/relative deltas, comparability class, correctness outcomes, unknowns and limitations.
11. Repeat only according to an approved analysis plan; do not invent replication counts or stability tolerances.
12. Keep observed facts, interpretations and hypotheses explicitly separated.

The currently approved revision-007 profile remains the existing two-engine, six-query profile. It does not cover the full P07-B workload or the complete P07-C consistency/recovery matrix. Executing P07-D's expanded three-candidate comparison therefore requires a separate owner-approved, versioned profile and implementation plan. This specification itself authorizes neither.

## 11. Evidence and reporting schema

Every candidate report must include:

- candidate ID and architecture revision;
- fixture/workload/profile IDs, generator revision/hash and seed;
- candidate configuration and resource budget;
- environment manifest and P07-A comparability classification;
- query/operation coverage and expected-result definition;
- authorization and security test outcomes;
- consistency/freshness observations and threshold status;
- event delivery/replay/reconciliation evidence;
- recovery/rebuild evidence;
- per-phase raw samples or explicit aggregate-only limitation;
- error/retry/drop accounting;
- resource and operational measurements;
- run/artifact identifiers and integrity hashes;
- unresolved assumptions, excluded tests and reasons;
- conclusions separated into observed facts, interpretations and hypotheses.

A missing evidence field is marked unknown/not captured, never guessed. Failed runs and contradictory results remain in the evidence set with explicit validity classification.

## 12. Decision framework

The comparison produces an evidence matrix, not an automatic winner. Apply this order:

1. **Hard eligibility:** candidate satisfies common data, authorization, zero-leak, revocation, consistency and recovery requirements.
2. **Functional adequacy:** candidate supports the required HLA search, graph and lifecycle workload with acceptable result semantics.
3. **Operational feasibility:** candidate can be operated, monitored, backed up, restored and reconciled within an explicitly approved operating model.
4. **Performance and resource efficiency:** compare equivalent end-to-end measurements after the preceding gates pass.
5. **Complexity and cost:** compare engineering effort, duplicated infrastructure, failure modes and ongoing operational burden.
6. **Trade-offs and uncertainty:** identify where evidence is incomplete or conditional; do not conceal a disadvantage behind a composite score.

No numeric weights, score thresholds or tie-break rules are set here. The owner retains final architecture authority. Hybrid remains the prioritized hypothesis for evaluation, but it must demonstrate that its added projection and operational complexity provides sufficient value over PostgreSQL FTS and OpenSearch with authoritative authorization.

## 13. Open decisions and acceptance status

The following remain owner-controlled or evidence-dependent:

- numeric `W_public` freshness target;
- any RPO/RTO, availability or durability targets;
- relevance judgment set and acceptance methodology;
- expanded three-candidate workload/profile and implementation authorization;
- candidate resource budgets and production-like topology;
- operational ownership, backup/restore and incident-response assumptions;
- numeric decision weights or trade-off priorities;
- final architecture selection and production physical model.

P07-D is complete as a comparison specification only when the document and protocol reference are read back and its scope boundaries are preserved. It does not claim that any candidate has passed the comparison.

## 14. Explicit non-goals and guardrails

- No production schema, SQL/DDL, ORM model or migration.
- No production IAM adapter, RLS policy or access-control implementation.
- No engine selection or final hybrid approval.
- No change to revision-007 workload parameters or existing artifacts.
- No expanded three-candidate workload implementation or execution.
- No numeric freshness, latency, availability, RPO/RTO or capacity SLO.
- No production provisioning, deployment or data migration.
- No closure of P07-G04 or P07-G10.
- No merge of PR #42 or any other PR without separate explicit authorization.

P07-G04 remains OPEN and P07-G10 remains NOT PASSED. The Stage 3 physical-model and production-readiness gates remain governed by their existing acceptance process.
