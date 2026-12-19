# HLA — P07-B integrated representative workload specification

**Document ID:** P07-B  
**Version:** 1.0.0  
**Date:** 2026-12-19  
**Status:** Design specification; not an authorization to alter or execute the approved benchmark profile  
**Depends on:** P07-A Benchmark Reproducibility Specification v1.0.0; P07 workload/ACL benchmark protocol  
**Decision context:** P-07 Integrated Closure Package, owner decision `approve_hybrid`

## 1. Purpose and boundaries

Define a representative, synthetic HLA knowledge workload that exercises the data shapes and access patterns expected from the platform rather than a search-only document corpus. The workload is intended to support later comparative evaluation of:
1. PostgreSQL full-text search (PostgreSQL FTS);
2. OpenSearch as the search engine;
3. hybrid PostgreSQL source-of-truth + OpenSearch derived search projection.

The hybrid option is the leading hypothesis, not a predetermined winner.

This document is a workload design specification only. It does not change the currently approved benchmark profile (100,000 synthetic search documents per engine; five cold restarts; five warm repeats / 500 warm requests; sustained 100 × 10; burst 500 × 1; six en/ru/de query cases). It does not authorize a new run, a larger corpus, new load phases, production provisioning, production DDL/migrations, a production physical model, or a numeric SLO. Any integrated workload implementation or execution that changes the approved profile requires explicit owner approval and a versioned profile.

## 2. Workload design principles

- **Domain fidelity:** model the HLA knowledge graph, not generic flat documents only.
- **Same logical data:** all candidates receive equivalent logical records, text, relations, visibility rules and mutations.
- **Source-of-truth neutrality:** compare each architecture on its own legitimate execution path; do not give one candidate precomputed data unavailable to another without declaring it.
- **Search and graph together:** include full-text retrieval, faceted filtering, graph-neighbour expansion, entity detail and revision-aware reads.
- **Multilingual realism:** preserve original-language text and language metadata; do not silently translate or normalize all content to English.
- **Deterministic synthetic data:** fixed seed, generator version and fixture manifest; no personal or copyrighted full-text corpus.
- **Access-control realism:** generate public, restricted and owner-only fixtures with explicit principals and expected visibility; ACL correctness is a correctness gate, not a performance score.
- **Mutation realism:** model create/update/publish/unpublish/revoke and index propagation as separate observable stages.
- **Reproducibility:** comply with P07-A for run identity, environment capture, cache labels, raw evidence and independent-run comparisons.
- **No premature physical design:** logical workload entities do not approve production tables, indexes, graph schema, event bus or migrations.

## 3. Logical domain model

### 3.1 Entity families

| Family | Synthetic entity types | Representative fields |
|---|---|---|
| Content | Book, Chapter, Article, Lesson | stable ID, title, summary, body segments, language, status, publication timestamp |
| People and intellectual history | Author, School, Tradition | names/aliases, lifespan or period label, biography excerpt, language variants |
| Knowledge objects | Concept, Claim, Theory, Argument | canonical label, aliases, definition, statement, confidence/status, language |
| Evidence | Source, Citation, EvidenceRecord | bibliographic metadata, source type, locator, evidence status, excerpt/abstract |
| Structure | Section, Heading, ContentBlock | parent ID, order, block type, text, anchor |
| Relationships | authored_by, contains, discusses, defines, supports, contradicts, cites, belongs_to, related_to | source ID, target ID, relation type, direction, weight/metadata |
| Governance and history | Revision, PublicationEvent, AccessPolicy, Principal | revision ID, entity ID, actor, timestamp, change class, visibility policy |
| Search projection | SearchDocument, EntitySearchRecord | entity reference, searchable fields, language, filters, projection version, source revision |

Relationship labels are semantic fixture vocabulary, not a commitment to a production graph schema. Each relationship must point to valid endpoints and preserve declared directionality.

### 3.2 Required data invariants

- Every entity has a stable synthetic identifier and a declared entity type.
- Every translatable/searchable text field carries a language tag; unknown language is explicit.
- Every relation references existing endpoints; dangling references are counted and must be zero in a valid fixture.
- Content hierarchy has deterministic ordering and no accidental cycles.
- Revision history is append-only in the fixture; current-state materialization is derived from a selected revision.
- Publication state and access policy are separate dimensions.
- Search documents identify their source entity and source revision; projection freshness can therefore be checked.
- Soft deletion, unpublishing and access revocation remain distinguishable events.
- Synthetic principals and all generated text are fictitious; no personal data or real credentials are used.

## 4. Corpus composition and distributions

### 4.1 Composition dimensions

The generator must support a configurable scale while preserving documented proportions. At minimum it must report counts for:
- each entity family and subtype;
- each relation type and total edges;
- text-bearing records and total searchable characters/tokens;
- revisions per entity and total revision events;
- principals, policies and policy-to-entity assignments;
- public, restricted and owner-only entities;
- published, draft, archived and unpublished content;
- per-language document and token counts;
- projected search records and stale/missing/duplicate projection counts.

The exact integrated corpus cardinalities are deliberately **not fixed in this specification**. They must be derived from the owner-approved scale and the approved benchmark profile constraints in a separate fixture manifest. Do not infer that the 100,000 search-document count automatically means 100,000 of every entity type.

### 4.2 Distribution requirements

The fixture should include:
- a long tail of low-degree entities and a small number of high-degree hubs;
- short labels, medium summaries and long multi-section bodies;
- entities with many aliases and entities with no aliases;
- sparse and dense relation neighbourhoods;
- entities with one revision and entities with multiple revisions;
- public, restricted and owner-only records;
- a mix of published and non-published states;
- common and rare terms, exact phrases, inflections and multilingual aliases;
- records with missing optional metadata, while required fields remain valid;
- both recent and older timestamps to exercise date filters.

All distributions and generator parameters must be machine-readable and seeded. Report the realized distribution rather than only intended percentages.

### 4.3 Scale controls

Separate:
- **logical corpus scale** — number of entities, edges, revisions and text volume;
- **search projection scale** — number of indexed records and payload size;
- **query scale** — query cases and requests;
- **concurrency profile** — workers and request counts.

A scale-up in one dimension must not silently scale the others. Keep the approved revision-007 load profile unchanged unless a separately approved profile version states otherwise.

## 5. Language and text model

The required language set for the integrated fixture is English (en), Russian (ru) and German (de), matching the established benchmark query language coverage.

The generator must:
- assign an explicit primary language to every text-bearing entity;
- include language-specific titles, summaries and body text where a translated variant is intentionally present;
- preserve original script, punctuation, diacritics and Unicode normalization form;
- include multilingual aliases and cross-language concept links;
- record whether a field is original, translated, transliterated or an alias;
- avoid treating machine-generated translations as semantically equivalent relevance ground truth.

Query cases must include exact terms, phrase searches, filters and cross-language entity discovery. Russian morphology and German compound handling must be evaluated as explicit capability dimensions; current simple PostgreSQL text configuration results do not establish production-quality stemming, morphology or relevance.

Do not use external copyrighted book/article full text. Generate synthetic passages that resemble structural shapes without reproducing protected expression.

## 6. Query and operation catalogue

The integrated workload must cover the following operation families. Each operation has a stable case ID, input fixture IDs, expected result set or invariant, access principal, language, timing boundary and result checksum.

| Family | Representative operation | Correctness oracle |
|---|---|---|
| Q01 Exact title | Search an exact book/article/entity title | Expected entity IDs and rank tie policy |
| Q02 Full-text | Search title + summary + body | Expected eligible IDs and relevance labels |
| Q03 Phrase | Exact phrase / proximity-style query where supported | Expected matching fixture IDs; semantic differences documented |
| Q04 Multilingual | en/ru/de term and alias lookup | Expected cross-language links and language filters |
| Q05 Faceted | Search constrained by type, status, author, period or language | Exact filter membership |
| Q06 Graph expansion | Search a concept then fetch related claims/sources/authors | Expected edge types, direction and neighbour IDs |
| Q07 Entity detail | Load one entity with metadata, relations and current revision | Stable entity and relation snapshot |
| Q08 Content hierarchy | Load book → chapter → article/lesson hierarchy | Correct parentage and ordering |
| Q09 Evidence trail | Resolve claim → evidence/source/citation chain | Complete expected path and statuses |
| Q10 Revision-aware read | Fetch current and prior revision | Correct version and immutable history |
| Q11 Visibility-filtered search | Search as public/restricted/owner principals | No unauthorized IDs or snippets |
| Q12 Related-content | Find related content by explicit relations and terms | Expected eligible related IDs |
| Q13 Create/update | Create or update synthetic content and its relations | Source state, revision and relation integrity |
| Q14 Publish/unpublish | Change publication state | Correct public visibility and lifecycle |
| Q15 Revoke access | Revoke principal access to an entity | No post-propagation unauthorized result |
| Q16 Projection repair | Rebuild/replay derived search projection | Projection converges to source state |
| Q17 Delete/tombstone | Tombstone entity and remove/mark derived record | No stale visible result after declared convergence |
| Q18 Bulk read | Retrieve a bounded set of entity details | Completeness, stable ordering and access correctness |

The six currently approved revision-007 query cases remain unchanged for that benchmark profile. The catalogue above is the design for a later integrated fixture and must not be interpreted as an instruction to add 18 cases to the existing six-case run.

## 7. Read/write scenario model

### 7.1 Read scenarios

1. **Discovery:** full-text search with language/type/status facets.
2. **Knowledge navigation:** search a concept, traverse typed relations, open entity detail.
3. **Structured reading:** navigate book/chapter/article hierarchy and read ordered content blocks.
4. **Evidence inspection:** follow claims to arguments, citations and sources.
5. **Personalized/privileged view:** execute equivalent retrieval as principals with different grants and compare allowed result sets.
6. **Revision inspection:** compare current published state with an earlier revision.

### 7.2 Write and lifecycle scenarios

1. Create a draft entity and its initial revision.
2. Edit text/metadata and create a new revision.
3. Add/remove typed relations while preserving referential integrity.
4. Publish content and update its searchable projection.
5. Unpublish content and verify visibility removal.
6. Change access policy and revoke a principal's grant.
7. Tombstone an entity and ensure dependent projections/relations are handled.
8. Rebuild or replay the search projection and verify convergence.

For every mutation record:
- source-of-truth commit/transaction outcome;
- event/outbox or equivalent propagation identity, if the candidate architecture uses one;
- projection update start/end and resulting source revision;
- visibility before/after;
- retry, duplicate and failure behaviour;
- measured convergence time and stale-result window.

This specification does not mandate an outbox, event broker or particular consistency mechanism. Those are architecture candidates to evaluate.

## 8. Candidate execution paths

To preserve a fair comparison, document the path each candidate uses:

- **PostgreSQL FTS:** authoritative records and searchable representation in PostgreSQL; relational filters and graph traversal use explicit SQL/recursive or join-based operations as implemented by the candidate.
- **OpenSearch:** same logical fixture exported/indexed into OpenSearch; any required authoritative metadata or ACL decision still uses the declared trusted source/authorization path. Do not pretend the search index is the authority for permissions.
- **Hybrid:** PostgreSQL remains source of truth for entities, relations, revisions and policy; OpenSearch is a derived projection for retrieval; application authorization checks eligible results against authoritative policy before returning protected data.

For each path record:
- data duplication and storage footprint;
- indexing/projection build time;
- write amplification and update/delete propagation;
- query plan/index configuration;
- round trips and network boundaries;
- ACL filtering point and post-filter cost;
- failure/retry/rebuild behaviour;
- operational components and resource consumption.

Candidate-specific optimizations are allowed only when documented and equivalent in correctness guarantees. Compare end-to-end user-visible operations as well as engine-local query timings.

## 9. Workload execution phases and metric boundaries

The workload definition must distinguish:
- fixture generation and load time;
- index/projection build and refresh time;
- service readiness;
- transport connection;
- protocol-specific client readiness;
- search/query execution;
- graph/entity hydration;
- authorization decision;
- projection propagation/convergence;
- end-to-end response completion.

Do not combine these into one ambiguous “search latency”. Report each component and end-to-end latency where the harness can measure it.

For reads report successful requests, errors, p50/p95/p99, throughput and response payload sizes. For writes report accepted/committed mutations, failures/retries, propagation lag, stale-read window and convergence outcome. For graph traversal report depth, fan-out, returned node/edge counts and truncation policy.

The current profile's sustained and burst phases remain exactly as approved. This specification does not set additional concurrency, duration, request counts or numeric SLOs for integrated read/write testing. Those require a separate profile and owner approval.

## 10. Correctness and quality gates

A fixture/run is invalid for performance interpretation if any mandatory correctness invariant fails:
- entity/relation counts differ unexpectedly between candidate paths;
- fixture seed, generator version or logical data hash differs;
- missing or duplicate source IDs in a projection;
- broken relation endpoints or hierarchy ordering;
- language tags or Unicode normalization are lost;
- expected query results differ without an explained engine-semantic difference;
- unauthorized entity IDs, titles, snippets, facets or graph neighbours are returned;
- access revocation is not enforced at the declared consistency boundary;
- stale projection state is presented as current without being reported;
- mutation accounting does not reconcile to success/failure/retry totals.

Search relevance is evaluated using labelled synthetic query-result judgments, not throughput alone. Record precision/recall or ranking metrics only when the fixture includes explicit relevance labels and the metric definition is fixed. Do not infer semantic relevance from result count.

## 11. Required fixture manifest and evidence

Before implementation/approval, the fixture manifest schema must include:
- fixture ID/version, generator commit/hash and deterministic seed;
- entity counts by type and lifecycle state;
- edge counts by relation type and degree distribution;
- revision and principal/policy counts;
- per-language text counts and token/character volume;
- body-length and alias distributions;
- source dataset and projection checksums;
- query catalogue version, case IDs and expected result checksums;
- mutation scenario definitions and expected state transitions;
- candidate-specific configuration and execution-path identity;
- secret-redaction status and synthetic-data declaration.

Each execution must follow P07-A and preserve immutable run artifacts, environment manifest, raw evidence where available, logs and hashes.

## 12. Open design questions for P07-C/P07-D

The workload deliberately exposes, but does not decide:
- authorization placement and authoritative policy evaluation;
- acceptable revocation and unpublish propagation boundary;
- whether protected snippets/facets can be exposed before final authorization;
- consistency model and projection lag handling;
- relation traversal depth/fan-out limits;
- update ordering, duplicate delivery and replay semantics;
- index rebuild and recovery guarantees;
- relevance ranking and multilingual analysis configuration;
- storage and operational cost trade-offs.

These questions become explicit test cases and decision criteria in P07-C and architecture comparison in P07-D.

## 13. Acceptance checklist

P07-B design is complete when:
- [ ] logical entity and relation families are defined;
- [ ] required invariants and deterministic fixture identity are defined;
- [ ] multilingual text and query coverage is defined;
- [ ] entity/edge/revision/access distributions are specified as configurable, measured outputs;
- [ ] read, write and lifecycle scenarios are catalogued;
- [ ] candidate execution paths are described fairly;
- [ ] metric boundaries and correctness gates are explicit;
- [ ] fixture manifest and evidence requirements are defined;
- [ ] no unapproved profile change, numeric SLO or production schema decision is introduced;
- [ ] P07-A evidence requirements are referenced and retained.

## 14. Non-goals and decision guardrails

This P07-B specification does not:
- choose PostgreSQL, OpenSearch or hybrid as the final architecture;
- define production relational tables, graph storage schema, indexes or migrations;
- approve production ACL adapters or IAM policy;
- define numeric SLOs or performance pass thresholds;
- change the existing six-query benchmark profile or its load parameters;
- authorize implementation or execution of an expanded workload;
- close P07-G04 or P07-G10.

The hybrid architecture remains the owner-approved leading hypothesis for evaluation. P07-G04 remains OPEN and P07-G10 remains NOT PASSED until their separately defined evidence and acceptance criteria are satisfied.
