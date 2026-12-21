# HLA — P07-C ACL and Consistency Specification

**Document ID:** P07-C  
**Version:** 1.0.0  
**Date:** 2026-12-19  
**Status:** Design specification; owner approval required for numeric freshness objectives and implementation  
**Depends on:** P07-A Benchmark Reproducibility Specification v1.0.0; P07-B Representative Workload Specification v1.0.0; P07 workload/ACL benchmark protocol  
**Decision context:** P-07 Integrated Closure Package; owner decision `approve_hybrid`

## 1. Purpose and decision boundaries

This specification defines the authorization and consistency contract for comparing three candidate paths:

1. PostgreSQL FTS with authoritative records and search in PostgreSQL.
2. OpenSearch as a search engine with authoritative policy decisions performed outside the search index.
3. Hybrid PostgreSQL source of truth plus OpenSearch derived search projection.

The hybrid path remains the leading hypothesis, not a predetermined winner. The same security and externally observable consistency guarantees apply to all candidates. Candidate-specific implementation paths may differ, but no candidate may weaken the contract to improve benchmark results.

P07-C is a logical and test specification. It does not approve production IAM adapters, a final authorization architecture, a particular event broker, production schema/DDL/migrations, a numeric SLO, engine selection, or an expanded benchmark execution. It does not close P07-G04 or P07-G10. Any implementation or execution that changes the approved revision-007 benchmark profile requires separate explicit owner approval.

## 2. Security and consistency principles

- **Deny by default:** absence, ambiguity, timeout or failure in an authorization decision never grants access.
- **Authoritative policy:** the search index is never the authority for current permissions.
- **Authorize before disclosure:** protected entity data and derived information are not returned until the relevant principal and resource access have been checked.
- **No metadata side channel by default:** titles, snippets, counts, facets, relation labels and graph topology can themselves be protected data.
- **Revocation takes precedence over availability:** if current authorization cannot be established, protected results fail closed or are omitted.
- **Publication is not authorization:** public publication state and explicit access policy are separate dimensions; publication does not override legal, owner or lifecycle restrictions.
- **Monotonic safety:** a delayed, duplicated or reordered event must not restore access revoked by a newer source state.
- **Versioned projection:** every projected record is traceable to a source entity revision and authorization-relevant source version.
- **Observable staleness:** projection lag, failed delivery and incomplete rebuild are measurable states, never silently represented as current.
- **Candidate parity:** all engines are tested against the same logical fixture, principal grants, mutation history and expected visibility oracle.

## 3. Data classification and visibility model

### 3.1 Required visibility classes

| Class | Meaning | Default audience | Search/index handling |
|---|---|---|---|
| Public | Explicitly published and approved for public distribution | Anonymous and authenticated users | May be searchable in public projections; still subject to current publication, lifecycle and policy checks |
| Restricted | Available only to explicitly granted principals or groups | Authorized principals only | May be represented in a protected projection, but every result and derived field must be authorized before disclosure |
| Closed | Private, owner-only, embargoed, legally/operationally sealed, or otherwise not generally discoverable | Explicit owner/administrative principals named by policy | Must not appear in public search, public facets, snippets, counts, autocomplete or graph expansion; access is explicit and fail-closed |

The labels describe the minimum access boundary, not a complete legal classification scheme. More granular policy attributes may refine them, but must not weaken these defaults.

### 3.2 Independent state dimensions

Every fixture entity must model at least these independent dimensions:

- `publication_state`: draft, published, unpublished, archived, tombstoned;
- `visibility_class`: public, restricted, closed;
- `lifecycle_state`: active, superseded, revoked, deleted/tombstoned;
- `policy_version`: monotonically increasing authorization-relevant version;
- `source_revision`: content revision represented by the record;
- `publication_version`: version of publication/lifecycle state;
- `tenant_or_scope`, where the fixture requires isolation between scopes.

A record is publicly discoverable only when its current source state explicitly permits publication and its current policy permits anonymous access. A stale search projection cannot make a draft, unpublished, revoked or tombstoned record public.

### 3.3 Classification invariants

- Missing or unknown visibility is treated as closed.
- A public label alone is insufficient if publication is not active.
- Restricted access requires a positive, current grant or policy decision; absence of a deny is not a grant.
- Closed access requires an explicit principal/purpose policy; generic authenticated status is insufficient.
- Related objects, attachments, evidence excerpts and embedded blocks inherit the stricter applicable boundary unless a separately authorized policy explicitly permits broader access.
- Classification changes are security-relevant mutations and increment the policy version.
- Fixture generation must include all classes, lifecycle states and conflicting combinations, including invalid combinations that must be rejected or fail closed.

## 4. Authorization contract and decision point

### 4.1 Canonical decision inputs

The authorization oracle must be deterministic for the synthetic fixture and must accept, at minimum:

- principal ID and principal type (anonymous, user, service, owner/admin);
- action (discover, read, read-snippet, aggregate/facet, traverse, read-revision, download);
- resource ID and resource type;
- current visibility, publication and lifecycle state;
- current policy version and relevant grant/group versions;
- scope/tenant context where applicable;
- request purpose/context if a scenario explicitly models it.

The decision output is one of **ALLOW**, **DENY**, or **INDETERMINATE** with a machine-readable reason code and the policy/source versions evaluated. INDETERMINATE is handled as DENY for protected disclosure.

### 4.2 Authoritative check

The candidate architecture must identify the trusted authorization decision point and prove that it evaluates current authoritative policy, not merely a possibly stale search document.

For PostgreSQL FTS, the query path may enforce policy in SQL or through an authoritative application layer, but the exact boundary and query semantics must be documented.

For OpenSearch and hybrid paths, OpenSearch may narrow candidate IDs using indexed metadata, but it must not independently authorize protected content. A trusted source/policy check must validate the current state before any protected response field is emitted. If the candidate cannot validate a result, that result is omitted.

A cached authorization decision is acceptable only if its invalidation/versioning semantics satisfy the revocation contract in §7. A cache TTL by itself is not proof of revocation correctness.

### 4.3 Result-set handling

For a query result:

1. Parse and validate the principal/context.
2. Retrieve candidate IDs and non-sensitive routing metadata.
3. Resolve current authorization for each candidate or an equivalently safe batch.
4. Remove DENY and INDETERMINATE candidates.
5. Hydrate protected fields only for ALLOW candidates.
6. Compute snippets, highlights, facets, counts and graph expansion only over the authorized set.
7. Return only authorized fields and record the policy/source watermark used.

No protected title, body, snippet, highlight, source excerpt, attachment URL or relation detail may be fetched into an externally observable response before authorization. Internal candidate IDs may be processed inside the trusted boundary, but must not leak through logs, errors, traces or client-visible pagination tokens.

## 5. Search-result and derived-data authorization

### 5.1 Search hits and snippets

- Every hit must be authorized against current source policy before its title, summary, body fragment, highlight, score explanation or URL is returned.
- Snippets and highlights are protected content, not harmless search metadata.
- A stale OpenSearch document may nominate a candidate but cannot establish that it remains visible.
- If authorization is unavailable, omit the hit; do not return a redacted placeholder that confirms its existence unless the policy explicitly authorizes existence disclosure.
- Pagination must be stable over the authorized result set. Cursor tokens must not encode protected titles, IDs or counts in a client-readable form.

### 5.2 Facets, aggregations, counts and autocomplete

Facets and counts can reveal the existence and attributes of restricted records. Therefore:

- Apply authorization before aggregation, or use an equivalent method proven not to include unauthorized documents or leak their contribution.
- Never calculate public counts from a mixed-visibility index and merely hide individual hit rows afterward.
- Bucket labels, bucket counts, empty/non-empty differences, autocomplete suggestions and spelling corrections are subject to the same policy.
- A facet dimension is visible only when both the record and the facet value are authorized for the principal.
- Query errors and timing should not disclose whether a protected term or entity exists.

If the candidate cannot securely aggregate after authorization at the required scale, it must disable or coarsen that facet for the affected principal rather than expose an unsafe count.

### 5.3 Graph relations and traversal

A graph edge is independently protected data. Authorization must cover:

- source node;
- target node;
- edge existence, type, direction and attributes;
- path membership and path length where those reveal protected relationships;
- edge-derived labels, counts and neighbourhood summaries.

A traversal may return an edge only if the principal is allowed to discover the edge and read both endpoints. If either endpoint is denied or indeterminate, omit the edge and do not return a dangling placeholder unless an explicit policy permits it.

Graph expansion must re-check current policy at each hop or use a batch authorization method with equivalent guarantees. Search-result authorization does not automatically authorize all related nodes.

### 5.4 Evidence, revisions and attachments

- Evidence excerpts, citation annotations and source locators inherit their own policy and the applicable claim/content policy.
- Historical revisions do not automatically inherit current public access. Revision access is independently authorized.
- An attachment, export or download URL must be protected at retrieval time; obscuring the URL is not an authorization control.
- A public parent must not expose a restricted child through embedded content, relation traversal or generated previews.

## 6. PostgreSQL-to-OpenSearch projection contract

### 6.1 Source of truth and event identity

For the hybrid candidate, PostgreSQL is authoritative for entities, relations, revisions, publication/lifecycle state and access policy. OpenSearch is a derived, rebuildable projection.

Every committed projection-relevant mutation must produce a durable propagation record in the same transactional boundary as the source change, or use an explicitly justified mechanism with equivalent no-lost-change guarantees. The preferred candidate for evaluation is a transactional outbox; this is a design candidate, not an approved production technology choice.

Each event must carry:

- globally unique event ID;
- aggregate/entity ID and type;
- monotonically increasing aggregate sequence or source version;
- event type and schema version;
- source transaction/commit identity where available;
- content revision, policy version and publication/lifecycle version;
- occurred/committed timestamp in a declared clock domain;
- idempotency key and correlation/causation IDs;
- payload checksum and secret-redaction classification.

Do not place credentials, secrets or unnecessary protected body content in event metadata. Event payload access itself must be restricted and auditable.

### 6.2 Projection update semantics

- Consumers must be idempotent for duplicate event delivery.
- Older versions must not overwrite newer projected versions.
- Events for the same aggregate must be applied in source-version order, or the consumer must detect gaps and reconcile from authoritative state.
- A delete, unpublish, tombstone or access-revocation event must produce an explicit non-discoverable projection state or remove the record safely.
- Partial failures must not advance the acknowledged watermark.
- Projection writes must record the applied source/policy/publication versions.
- Acknowledgement occurs only after the projected state is durable and query-visible under the declared refresh semantics.
- Retry exhaustion moves the event to an observable quarantine/dead-letter state and raises an operational alert; it must not silently discard the change.

### 6.3 Out-of-order, duplicate and missing events

For duplicate delivery, the same event ID/version produces no duplicate logical record and no regression.

For out-of-order delivery, a consumer must reject or defer an older version, detect a sequence gap, and obtain missing changes or reconcile the aggregate from the authoritative source.

For missing events, periodic reconciliation compares authoritative source versions and projection versions, identifies missing/stale/orphaned documents and schedules repair. Reconciliation is not a substitute for immediate security enforcement at read time.

For schema evolution, event schema versions must be explicit. Unknown incompatible events are quarantined; consumers must not guess field meaning or silently skip security-relevant fields.

## 7. Revocation, unpublication and other security mutations

### 7.1 Mutations covered

At minimum test:

- revoke one principal's grant;
- remove a principal from a group or role;
- downgrade restricted access to closed;
- change public to restricted;
- unpublish public content;
- tombstone/delete content;
- revoke access to a source, evidence record, attachment or relation;
- revoke access to a parent or child where inheritance affects visibility;
- invalidate a previously issued cursor, cached response or download capability.

### 7.2 Immediate safety boundary

The security contract is **zero unauthorized disclosure after the authoritative mutation commit** for every request whose authorization decision begins after that commit.

This is achieved by checking current authoritative policy (or a versioned authorization cache with proven synchronous invalidation/fencing) before disclosure. OpenSearch projection lag is not permitted to extend the authorization window. If the current policy cannot be reached or its version cannot be validated, protected results fail closed.

An already transmitted response cannot be recalled. For in-flight requests, the implementation must define a linearization point: authorization is checked against a source version at or after request authorization begins, and the response must not be emitted if a newer revocation is known before disclosure. The fixture must include a race test around commit and response emission.

### 7.3 Projection cleanup

Revocation and unpublication events must also remove stale searchable fields from OpenSearch so that protected content is not retained indefinitely in derived storage, logs or operational tooling. Projection cleanup is a separate measurable propagation path; it does not replace the immediate read-time authorization boundary.

For tombstones, retain only the minimum non-sensitive tombstone/version metadata needed to prevent stale-event resurrection and support reconciliation, subject to future owner-approved retention policy. Do not infer a legal retention period here.

## 8. Consistency model and acceptable projection staleness

### 8.1 Separate safety from freshness

Two different guarantees must not be conflated:

- **Authorization safety:** no unauthorized disclosure after a committed policy/publication/lifecycle restriction. This is a hard correctness invariant, not an eventual-consistency target.
- **Search freshness:** how quickly an authorized content change becomes visible in search, snippets and facets. This is an operational freshness objective and must be measured independently.

A projection may be stale about newly added or edited public content, but it must not cause restricted, unpublished, revoked or tombstoned content to be disclosed.

### 8.2 Mutation classes and freshness policy

| Mutation class | User-visible requirement | Permitted stale behavior |
|---|---|---|
| Grant revocation / role removal | Denial effective at authoritative commit boundary | Zero post-commit unauthorized disclosure; projection cleanup may lag but must be measured |
| Public → restricted/closed | New restriction effective at commit boundary | Zero post-commit unauthorized disclosure |
| Unpublish / tombstone / delete | Removed from discoverable responses at commit boundary | Zero post-commit disclosure; stale projection must be filtered by source state |
| Restricted → public / publish | Newly public only after source state authorizes it | May become searchable after projection catches up; never expose before source authorization |
| Public content edit/title change | Old authorized version may remain searchable temporarily | Bounded freshness lag; response must not misrepresent source revision as current |
| Relation/evidence update | New authorized graph/evidence state appears after projection/hydration catches up | Bounded, observable lag; no unauthorized endpoint or edge disclosure |
| Projection rebuild/replay | Queries use a complete, consistent generation | Incomplete generation must not be presented as current |

### 8.3 Numeric freshness window

P07-C defines the measurement contract but does **not** invent a numeric freshness SLO. The owner-approved maximum for non-security public-content freshness, denoted `W_public`, remains **TBD / not approved** and must be set before integrated consistency performance testing or any pass/fail freshness claim.

The specification requires that `W_public` be expressed as a maximum elapsed time from authoritative commit to query-visible projection, measured at a declared observation point and under a declared workload/environment. Reports must include p50, p95, p99, maximum, sample count, errors and out-of-window count. If no numeric value has been approved, report observed lag only and mark freshness acceptance **NOT EVALUABLE**.

This TBD does not weaken the zero-post-commit authorization-safety invariant in §8.2. Security-relevant mutations are enforced by the authoritative read path, independently of `W_public`.

### 8.4 Read-your-writes and version visibility

Where a user expects to find a just-published or edited item immediately, the application may use a source-of-truth fallback, wait for a projection watermark, or return a clearly defined pending-index state. The chosen behaviour must be explicit and tested.

Responses must not claim a result reflects the current source revision unless the returned projection version matches the required source version. If a stale but still authorized version is served, its version/freshness semantics must be explicit and must not mix fields from incompatible revisions.

## 9. Recovery, replay and convergence

### 9.1 Recovery objectives

A recoverable projection process must demonstrate:

- no committed source mutation is permanently lost;
- duplicate delivery does not duplicate or regress logical state;
- sequence gaps are detected;
- quarantined events are visible and replayable;
- full rebuild can be performed from authoritative source state;
- incremental catch-up during rebuild is not lost;
- the active query target changes atomically to a complete generation;
- after processing all committed changes through a known source watermark, projection and source-derived expected state converge.

### 9.2 Full rebuild protocol

The candidate rebuild procedure must:

1. Establish a source snapshot and record its consistent watermark.
2. Build a new isolated projection generation from that snapshot.
3. Capture/replay all changes committed after the snapshot watermark.
4. Validate document counts, IDs, source versions, policy/publication versions, checksums and representative query results.
5. Run authorization leakage tests against the candidate generation.
6. Confirm the consumer has caught up to a recorded high-water mark.
7. Atomically switch the query alias/route to the new generation.
8. Retain the previous generation for a bounded rollback interval defined by operations policy, without serving it if its security state is unsafe.
9. Continue reconciliation and monitor lag after cutover.

If validation fails, do not switch. If a security-relevant mutation occurs during cutover, current authoritative authorization still governs every response.

### 9.3 Convergence definition

For a fixed source watermark `H`, the projection is converged only when:

- every relevant committed event through `H` is applied or reconciled;
- each live projected entity matches the authoritative searchable representation and relevant source versions at `H`;
- revoked, unpublished and tombstoned entities are absent from discoverable projection state;
- no orphan or duplicate logical document remains;
- relation-derived search data references valid, authorized endpoints;
- expected query, facet and graph checksums match the fixture oracle for the same policy snapshot;
- no unprocessed gap, quarantined security event or unresolved reconciliation discrepancy exists through `H`.

A consumer offset alone is not proof of convergence.

## 10. Failure-mode and threat model

The fixture and candidate implementation must exercise at least these failure modes:

| Failure | Required safe behaviour |
|---|---|
| Authorization service/database unavailable | Fail closed for protected data; public-only fallback only if independently proven safe |
| OpenSearch unavailable | Candidate-specific fallback or explicit search failure; never bypass ACL |
| Outbox/event delivery delayed | Current authorization still enforced; lag visible and alertable |
| Duplicate event | Idempotent no-op or safe reapplication |
| Out-of-order event | Reject/defer stale version; detect gap |
| Consumer crash after write before acknowledgement | Redelivery produces no duplicate or regression |
| Consumer crash before write | Event remains pending and is retried |
| Poison/incompatible event | Quarantine, alert, preserve evidence; no silent skip |
| Projection refresh delayed | Do not acknowledge query-visible completion prematurely |
| Rebuild interrupted | Active generation remains valid; incomplete generation is not exposed |
| Alias cutover race | Atomic route switch after validation and watermark check |
| Stale cache/cursor/download token | Revalidate current authorization or expire/reject |
| Tombstone followed by old update | Old update cannot resurrect the entity |
| Policy version unavailable/mismatch | Fail closed |
| Partial batch authorization failure | Omit uncertain rows; never default-allow the batch |

Threat coverage includes direct object reference, cross-scope access, stale cache, inference through counts/facets, snippet leakage, graph-edge inference, revision/attachment leakage, cursor reuse, event replay and projection resurrection.

## 11. Required correctness test matrix

Every case must have a stable ID, fixture seed/version, principal, resource, source state, event history, query/operation, expected result and machine-readable evidence.

| Test family | Minimum assertions |
|---|---|
| ACL-01 Classification | Public/restricted/closed defaults and invalid/missing labels fail closed |
| ACL-02 Principal matrix | Anonymous, unrelated user, granted user, owner/admin produce exact expected access |
| ACL-03 Search hits | No unauthorized IDs or protected fields |
| ACL-04 Snippets/highlights | No protected text fragment, title or URL leakage |
| ACL-05 Facets/counts | No unauthorized bucket, count contribution or autocomplete leakage |
| ACL-06 Graph | No protected node, edge, path, relation label or neighbour count leakage |
| ACL-07 Evidence/revisions | No inherited-access or historical-version bypass |
| ACL-08 Scope isolation | No cross-tenant/scope result or aggregation leakage |
| ACL-09 Revocation | Grant/role removal effective at commit boundary |
| ACL-10 Unpublish/downgrade | Public → unpublished/restricted/closed denied immediately |
| ACL-11 Tombstone | No stale discoverability and no resurrection |
| ACL-12 Cache/cursor | Reused cache/cursor/token cannot bypass new policy version |
| CONS-01 Event atomicity | Every committed mutation has a durable propagation identity |
| CONS-02 Idempotency | Duplicate event delivery has one logical effect |
| CONS-03 Ordering | Old event cannot overwrite newer source version |
| CONS-04 Gap detection | Missing sequence is detected and repaired |
| CONS-05 Retry/quarantine | Transient failure retries; poison event is visible and recoverable |
| CONS-06 Projection freshness | Commit-to-query-visible lag is measured by mutation class |
| CONS-07 Read-your-writes | Defined pending/fallback/wait behaviour is correct |
| CONS-08 Reconciliation | Source/projection drift is detected and repaired |
| CONS-09 Rebuild | Snapshot + catch-up + atomic cutover loses no changes |
| CONS-10 Convergence | Projection matches source oracle at watermark H |
| CONS-11 Recovery | Crash at each processing boundary does not lose or resurrect state |
| CONS-12 Security during outage | Stale projection cannot disclose restricted data during source/policy outage |

### 11.1 Zero-leak acceptance rule

For every tested principal/query/mutation sequence:

- unauthorized entity IDs returned = **0**;
- unauthorized titles/snippets/highlights/URLs returned = **0**;
- unauthorized facet/count contribution = **0**;
- unauthorized graph nodes/edges/path disclosures = **0**;
- post-commit unauthorized responses after revocation/unpublish/downgrade = **0**;
- stale-event resurrection of revoked/tombstoned state = **0**.

Any non-zero observation is a correctness failure. Performance results from a run with a failed security assertion are invalid for comparative interpretation. The assertion is limited to the tested fixture and scenarios; it is not proof of production IAM correctness.

### 11.2 Evidence schema

Retain, with secrets and protected content redacted:

- test/run ID, candidate, harness commit and fixture manifest hash;
- principal class/ID pseudonym and policy version;
- source entity/revision/publication versions;
- event IDs, aggregate sequence, delivery attempts and consumer result;
- source commit timestamp and projection-applied/query-visible timestamps;
- projection generation and watermark;
- expected/actual authorized IDs and result checksum;
- unauthorized-leak counters by channel (hit, snippet, facet, graph, revision, attachment);
- retry, quarantine, gap, reconciliation and rebuild outcomes;
- raw timing samples and declared clock/synchronization limitations.

Do not store leaked protected payloads in evidence artifacts. Preserve only the minimum identifiers and redacted diagnostic data needed to prove the failure.

## 12. Candidate comparison requirements

All three candidates must run the same logical ACL and mutation oracle. Report separately:

- authorization decision latency and batch size;
- number of policy lookups/round trips;
- candidate hits before authorization and authorized hits after filtering;
- hydration and snippet-generation cost;
- facet/aggregation correctness and cost;
- graph traversal and per-hop authorization cost;
- mutation-to-projection lag by event class;
- retry/quarantine/gap/reconciliation counts;
- rebuild duration, catch-up duration and cutover outcome;
- storage/index amplification and operational dependencies;
- fail-closed behaviour during dependency outages.

Do not compare engine-local query latency while omitting authorization, hydration or graph work required to return a safe end-user response. Do not reward a candidate for returning fewer results because it silently drops authorized records; completeness is a correctness assertion.

The current revision-007 six-query public benchmark remains unchanged. P07-C test families are a design catalogue for a later separately approved integrated workload. No additional cases, concurrency, duration or load phases are authorized by this document.

## 13. Acceptance and unresolved owner decisions

P07-C design is complete when:

- [ ] public, restricted and closed data classes and independent state dimensions are defined;
- [ ] authorization inputs, decision semantics and fail-closed behaviour are defined;
- [ ] hits, snippets, facets, counts, autocomplete and graph relations are covered;
- [ ] revocation, unpublication, downgrade and tombstone boundaries are explicit;
- [ ] PostgreSQL-to-OpenSearch event identity, ordering, idempotency and retry requirements are defined;
- [ ] public-content freshness measurement and security freshness are separated;
- [ ] rebuild, replay, reconciliation and convergence are testable;
- [ ] zero-leak assertions and evidence schema are defined;
- [ ] candidate comparison includes end-to-end authorization cost;
- [ ] P07-A and P07-B boundaries and the approved benchmark profile remain unchanged.

Owner decisions still required before implementation/performance acceptance:

1. Approve the authoritative IAM/policy owner and exact production policy contract.
2. Approve the numeric `W_public` freshness maximum for non-security content changes.
3. Approve operational recovery/alerting objectives and retention rules for event/quarantine evidence.
4. Approve any implementation technology (outbox, broker, cache invalidation, projection deployment) after candidate comparison.
5. Approve a separately versioned integrated test profile before expanded execution.

Until those decisions are made, numeric freshness acceptance is NOT EVALUABLE, production authorization is NOT APPROVED, and implementation-specific recovery objectives remain TBD.

## 14. Non-goals and decision guardrails

This specification does not:

- select PostgreSQL FTS, OpenSearch or hybrid as the final engine/architecture;
- approve production IAM adapters, RLS policies or application authorization code;
- define production tables, indexes, graph storage, DDL or migrations;
- set a numeric freshness SLO, availability SLO, RPO or RTO;
- change the revision-007 six-query workload or load profile;
- authorize expanded workload implementation or execution;
- close P07-G04 or P07-G10;
- approve physical-model acceptance, production provisioning or deployment.

The hybrid architecture remains the leading hypothesis only. P07-G04 remains OPEN and P07-G10 remains NOT PASSED until their separately defined criteria and evidence are satisfied.
