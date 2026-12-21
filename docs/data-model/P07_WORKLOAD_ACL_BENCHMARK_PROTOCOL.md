# HLA — P-07 workload and ACL benchmark protocol

**Version:** 0.2.0  
**Date:** 2026-12-19  
**Status:** Owner-approved synthetic growth-profile baseline; engine-backed performance benchmark remains blocked pending DB/search and environment selection  
**Related gates:** ADR-011, ADR-009, ADR-010, P07-G04, PM-AUD-008, NFR-009

## 1. Purpose and evidence boundary

This protocol turns the existing candidate index-to-query map into a reproducible benchmark plan. It does not claim measured performance, choose indexes, define numeric SLOs, or approve a search engine. The product owner approved the first synthetic growth-profile baseline on 2026-12-19. This does not select a DB/search engine, pin an execution environment, establish numeric SLOs or authorize production capacity claims.

Authoritative query families are taken from PHYSICAL_ER_VIEWS.md §5. The current map is a candidate workload catalogue, not a measurement result.

## 2. Workload families

| Family | Query / operation | Expected shape | Primary correctness checks |
|---|---|---|---|
| Knowledge lookup | Public ID, alias, external identifier | Point read; collision/redirect cases | Stable identity, lifecycle, exact alias normalization |
| Knowledge browse | Node type + lifecycle | Filtered list, pagination | No retired/hidden leakage; deterministic ordering |
| Version/provenance | Entity and relation history | Ordered range read | Immutable history, pinned versions |
| Content | Revision by locale; hierarchy siblings; nested element traversal | Point + recursive reads | Same-revision parent, order/nesting, visibility |
| Media | Reverse asset references and current eligibility | Fan-out read | Rights/scan/lifecycle fail-closed behavior |
| Science | Claim/evidence assessment history; argument components | Aggregate load | Version-pinned provenance and ordered components |
| Graph | Outgoing/incoming adjacency and relation history | Bounded traversal | Endpoint eligibility, relation type/version, no cross-owner writes |
| Editorial | Queue by state/time; assignment/review history | Queue and timeline | Assignment ACL, reviewer confidentiality, COI boundary |
| Import | Recent jobs, staging dedupe, issue triage | Dashboard + idempotent write | Same-key retry, no replay of completed effects |
| Search | Text retrieval with locale and visibility filters | Full-text + facets | ACL filtering, freshness, deindex and stale-result rejection |
| Learning | User/path/step progress | User-scoped point and range reads | Private-by-default progress, no cross-user leakage |
| AI | Job status and suggestions by target | Queue and filtered review | Owner authorization, no autonomous canonical writes |
| Audit | Subject timeline and operation/actor lookup | Append + ordered reads | Restricted access, append-only behavior |
| Operations | Health snapshots by component/time | Time-series range | No personal-data leakage, bounded retention policy remains open |

## 3. ACL and visibility scenarios

All cases must be run against the actual owner-module authorization boundary when it exists. The pure-function IAM probe is not a substitute.

1. Public projection: only current published/visible state is served; draft/review records never leak.
2. Authenticated but ungranted actor: protected resource denied.
3. Global, module and resource scope: exact match succeeds only where the approved matrix permits; wrong or unknown scope fails closed.
4. Exact version: stale role/permission/policy versions do not silently float to latest.
5. Deny-overrides-allow: a matching deny wins regardless of priority.
6. Revocation: next protected request denies immediately even if a projection/cache has not yet consumed an invalidation event.
7. Account/session disablement and validity expiry: same synchronous deny property.
8. Resource visibility/lifecycle change: serving/query paths re-check current owner eligibility; stale index results are filtered or rejected.
9. Editorial confidentiality and COI: only explicitly assigned/eligible reviewers can read/review; conflict blocks the action.
10. Learning progress: one learner cannot read another learner's private progress.
11. AI context: retrieval uses the requesting actor's effective access; provider/tool context cannot widen it.
12. Audit: only approved audit readers see restricted actor/subject details.

Unresolved capability/role cells remain Open; no synthetic role assignment should be treated as normative.

## 4. Owner-approved synthetic growth-profile baseline and environment parameters

Owner decision (2026-12-19): growing public platform; approve this first synthetic profile:

| Dataset / load parameter | Approved value | Evidence boundary |
|---|---:|---|
| Canonical entities | 100,000 | Synthetic corpus fixture |
| Relations | 1,000,000 | Synthetic corpus fixture |
| Content revisions | 250,000 | Approved target count; not yet represented as full revision objects by current generator |
| Search documents | 100,000 | Synthetic corpus fixture |
| Registered test actors | 10,000 | Synthetic actors only; no real IAM role matrix |
| Concurrent requests | 100 sustained / 500 burst | Approved target for later engine-backed load-driver runs |
| Repeats | 5 cold + 5 warm | Approved later run protocol |
| Reported metrics | p50/p95/p99, throughput, errors, CPU/RAM/I/O and query plans | Numeric acceptance thresholds remain unset |

A deterministic in-memory corpus generation run is now authorized. The generator now materializes entities, relations, 250,000 content revision records, search documents and synthetic actors. It validates revision counts, entity references and revision numbering/locales. It still does not model a representative read/write mix, realistic relation skew, or execute concurrent request traffic. Those remain explicit harness extensions, not assumed coverage.

Before any DB/search performance run, still pin engine versions/configuration, CPU/RAM/storage, schema fixture, search analyzer/index configuration and run seed. ADR-009 and search-engine selection remain open.

## 4A. Additional dataset and environment parameters still requiring evidence

Before performance runs, record and approve:
- Candidate DB/search versions and configuration; CPU, RAM, storage type and filesystem.
- Entity counts by node type/lifecycle; content revisions, locales, block counts and nesting depth.
- Relation counts and degree distribution; hot/cold entity and adjacency skew.
- Editorial queue sizes and assignment/review history depth.
- Import batch sizes, staging rows and issue distributions.
- Search corpus language mix, document length, tokenization, synonyms, query mix and update frequency.
- Learner/progress cardinalities; AI job/suggestion queue sizes; audit events per subject/operation.
- Public vs protected read proportions and ACL/visibility-change frequency.
- Concurrency profiles, connection-pool limits, read/write mix and burst duration.

No numeric volume or target is invented in this protocol.

## 5. Measurement procedure

For each candidate engine/search configuration:
1. Pin hardware/runtime, DB/search versions, schema fixture version and generator seed.
2. Generate deterministic synthetic data with declared distributions and no real personal data.
3. Validate semantic correctness and ACL outcomes before measuring latency.
4. Run cold-start and warm-cache phases separately.
5. Execute point reads, list/filter, history, recursive traversal, search, queue, write/idempotency and revocation scenarios.
6. Capture p50/p95/p99 latency, throughput, error rate, CPU/RAM, disk I/O, index size, cache hit rate, lock waits and connection utilization.
7. Capture explain plans and relevant buffer/row estimates for each critical query family.
8. Repeat runs and record variance; compare the same workload against each candidate.
9. Inject ACL revocation/visibility changes during active cached/indexed reads and measure correctness first, propagation second.
10. Retain raw machine results, environment manifest, scripts, seeds and query plans.

## 6. Acceptance and open decisions

- ADR-011 requires language relevance and ACL correctness as hard gates, not performance-only scoring.
- ADR-009 engine selection requires integrity, concurrency, portability, operations and backup/restore evidence in addition to workload.
- ADR-010 must supply an owner-approved action/capability/role/scope baseline before real ACL benchmarks can be interpreted.
- Dataset scale is owner-approved for the first synthetic profile. Numeric SLO/p95/p99 acceptance thresholds still require explicit owner decision after measured engine-backed runs.
- PM-AUD-008 remains Partially Addressed; P07-G04 remains Open.
- No benchmark was executed by this protocol; no index, engine, schema or numeric SLO is selected.


## P-07.5 WS-5 workload/ACL correctness smoke — 2026-12-18

- Added parameterized synthetic generator `p07-workload/synthetic_workload_generator.py`, machine result `workload-acl-run-001.json` and report `P07_WORKLOAD_ACL_CORRECTNESS_001.md`.
- Executed with explicit smoke parameters: 40 entities, 50 relations, 100 search documents, 8 users, seed 20261218; Python 3.13.5; no DB/search engine.
- Deterministic corpus SHA-256: `fdf059bc610fdbbd4bab483f9fd9f0b222be2099da5d77e4b492c90e6e8cee5b`.
- ACL correctness: **19/19 Pass**. Public serving requires one of the five owner-approved source kinds plus current + Published + Public state. Draft/retracted/private/restricted/stale/unknown/malformed cases deny. Protected access requires explicit owner-boundary allow; no role/capability mapping is modeled.
- This is a bounded correctness smoke only, not a representative workload baseline, benchmark, EXPLAIN or SLO. No engine selected; ADR-011 remains Open; PM-AUD-008 remains Partially Addressed.


## P-07.5 WS-5 owner-approved growth profile checkpoint — 2026-12-19

- Owner explicitly approved the growing-public-platform synthetic baseline: 100,000 entities; 1,000,000 relations; 250,000 content revisions (target count); 100,000 search documents; 10,000 test actors; 100 sustained / 500 burst concurrency; five cold and five warm repeats; p50/p95/p99, throughput, errors and resource reporting.
- This approval authorizes deterministic synthetic corpus generation and harness preparation. It does not establish SLOs, measured traffic, production capacity, DB/search selection or engine-backed performance evidence.
- The streaming generator added in `p07-workload/growing_public_profile_generator.py` emits all five approved datasets (including 250,000 content revisions) to deterministic gzip JSONL without retaining the full corpus in memory. The current run is corpus generation only; realistic production skew, concurrency driver, DB/search execution and EXPLAIN capture remain separate work/dependencies.


## 7. Owner-approved growth-profile corpus generation — 2026-12-19

- The owner approved the six numerical dimensions listed in §4 for the first synthetic benchmark.
- The streaming generator writes a deterministic gzip-compressed JSONL corpus without retaining the 1.46 million records in memory; it records the logical uncompressed SHA-256, counts, seed, Python version and output size. A miniature same-seed determinism self-test runs before the full corpus.
- GitHub Actions validates exact dataset counts, executes the miniature determinism self-test, then uploads the corpus and machine manifest as an artifact. Entity/relation/search-document references are generated from bounded index ranges by construction.
- This run is data-generation/readiness evidence only. No DB/search engine, EXPLAIN plan, concurrent request benchmark, latency result or production capacity claim is implied.


## 8. First approved synthetic growth-corpus execution — 2026-12-19

- GitHub Actions: [run 50426057069](https://github.com/shubinlabs/human-life-architecture/actions/runs/50426057069) — completed / success on commit `35258d4814940d5d8379fc71ce2ec734a6ea6e06`.
- Result: `P07-SYNTHETIC-GROWTH-CORPUS-001`, PASS; seed `20261219`; Python `3.13.18`; 1,460,000 records: 100,000 entities; 1,000,000 relations; 250,000 content revisions; 100,000 search documents; 10,000 synthetic actors.
- Logical uncompressed JSONL SHA-256: `ec74df05b47bf1f2f3b68412dfcfeb32ca857f69ba2786d2247ec3afd7c72461`. Compressed corpus size: 16,278,224 bytes.
- Determinism self-test: PASS; same-seed miniature fixture SHA-256 `f1b3f8e27f91fb4c68681110826e334aeb306b79aeec744ec2f74a6beb6a802c`.
- Artifact: [hla-growing-public-profile-001](https://github.com/shubinlabs/human-life-architecture/actions/runs/50426057069/artifacts/17284425060), ID `17284425060`, ZIP SHA-256 `f7bff83c77fae84bfca20f5d2feae9e363fc060758d391cca77a0f48686e6f46`, 15,440,657 bytes, retained until 2027-01-02.
- Artifact read-back: downloaded ZIP contained the gzip corpus and JSON manifest; decompression yielded exactly 1,460,000 JSONL rows and independently recomputed logical SHA-256 matched the manifest.
- This is corpus generation and artifact integrity evidence only. No DB/search engine, concurrency driver, EXPLAIN, latency/throughput measurement, production IAM authorization or SLO acceptance was exercised. P07-G04 remains Open.


## P-07.5 WS-5 generator coverage update — 2026-12-19

- Generator revision adds the approved 250,000 content revision records, each linked to a generated canonical entity and carrying deterministic revision number, locale and state fields.
- Added assertions for revision count, referential integrity and supported revision numbering/locale. Large-corpus hashing now uses incremental JSON encoding, and determinism is checked on a bounded sample to avoid duplicating the full approved corpus in memory.
- No claim is made that this in-memory generator simulates real DB/search request latency, concurrency, hot-key skew, query plans or production IAM authorization.


## 9. Owner-approved two-engine benchmark scope — 2026-12-19

The product owner approved a controlled comparison of **PostgreSQL FTS + OpenSearch**. This approves the benchmark candidates only; it does not select an engine, approve ADR-009/ADR-011 implementation details, or close P07-G04.

Implementation added on the integrated PR #42 branch:
- `p07-workload/search_engine_benchmark.py`: disposable synthetic search workload with 100,000 documents, identical locale/query catalogue for both candidates, PostgreSQL GIN-backed FTS and OpenSearch index, public/current/Published filtering checks, warm latency samples and a bounded concurrency smoke using independent PostgreSQL connections.
- `.github/workflows/package-05-search-benchmark.yml`: isolated GitHub Actions services (PostgreSQL 17 and OpenSearch 2.19.1), synthetic-only data, machine-readable result artifact. No production database, credentials, HLA physical schema or real user data are used.
- Initial workflow run: [50429297662](https://github.com/shubinlabs/human-life-architecture/actions/runs/50429297662), exact head `cebe3ccc9d9028cea775aae00c00d018da67d0e4`. Outcome and artifact must be read back before any measurements are treated as evidence.

Initial harness boundary:
- This first execution is a 100k-document adapter/operability smoke with 100 sequential warm samples and 100 requests across 20 workers. It is deliberately below the approved later target of 100 sustained / 500 burst concurrency and five cold + five warm repetitions.
- Synthetic search text is generated deterministically and is not representative editorial/scientific content. The PostgreSQL configuration is `simple`; Russian morphology, language relevance, synonyms, typo tolerance and production ranking quality are not evaluated.
- ACL checks verify the harness's explicit public/current filters only. They do not exercise the real owner-module authorization boundary, revocation propagation, or production IAM adapters.
- Numeric SLOs remain unset. Results are environment-specific and cannot by themselves select an engine.

Next benchmark increments, conditional on the smoke passing:
1. Preserve the same corpus/query catalogue and capture full run metadata, explain plans, index sizes and resource observations.
2. Add representative multilingual relevance fixtures and owner-approved relevance judgments before scoring language quality.
3. Expand to the approved 100 sustained / 500 burst profile, five cold + five warm repeats, with per-engine resource and error reporting.
4. Add write/update/delete/rebuild and revocation/freshness scenarios; require zero ACL leakage as a hard correctness gate.
5. Keep all measurements synthetic and disposable. No production DDL, migration, provisioning, physical-model acceptance or engine selection is authorized by this benchmark approval.

### First verified PostgreSQL FTS + OpenSearch smoke — 2026-12-19

- The first container-success run [50429510829](https://github.com/shubinlabs/human-life-architecture/actions/runs/50429510829) uploaded artifact 17284478872, but its initial synthetic generator coupled locale and publication state; its measurements are superseded and must not be used for comparative conclusions.
- Corrected the generator to vary locale, publication state and visibility independently. Added fail-fast checks for OpenSearch bulk-item errors, exact 100,000-document counts in both engines, and non-empty eligible query results for all six queries across en/ru/de.
- Corrected exact-head run [50433215982](https://github.com/shubinlabs/human-life-architecture/actions/runs/50433215982) completed/success on `34a5ba8c43504d28c8f432024790f83d737ffbb2`; both PostgreSQL 17 and OpenSearch 2.19.1 containers initialized successfully, benchmark and artifact upload steps passed.
- Verified result artifact [p07-search-engine-benchmark-001 / 17286931994](https://github.com/shubinlabs/human-life-architecture/actions/runs/50433215982/artifacts/17286931994), 932 bytes; uploaded ZIP SHA-256 `d6ddaec6989954a6991fb1702d39a12e17c99d60fab7150c15998806ba5b20f1`.
- Result: 100,000 documents loaded in each engine; all six locale/query cases returned 20 eligible hits from each engine; 0 observed public/current/Published filter leaks. Exact result-set parity is not asserted.
- Warm 100-request latency (ms): PostgreSQL FTS p50 1.159 / p95 1.313 / p99 1.490; OpenSearch p50 5.377 / p95 9.119 / p99 11.078. 20-worker / 100-request concurrency smoke elapsed: PostgreSQL 0.134 s; OpenSearch 0.213 s.
- This is a small, environment-specific synthetic smoke only. It does not test the approved 100 sustained / 500 burst profile, five cold + five warm repeats, representative relevance, Russian morphology, EXPLAIN/resource behavior, production ACL adapters, write/revocation freshness or SLOs; it does not select an engine.
- P07-G04 remains OPEN. The next benchmark increment must build on this corrected baseline and add the remaining approved dimensions; no production SQL/DDL/migrations, physical-model acceptance, merge or deployment is authorized.

### Expanded engine-backed benchmark harness — approved 100/500 profile

The corrected smoke harness has been extended to implement the approved next measurement profile:
- Five cold repeats: restart both disposable service containers before each repeat, wait for health checks, reconnect PostgreSQL, and record the first request latency for each of the six locale/query cases. This resets engine process caches but does not explicitly purge the host page cache; results must be labelled service-restart cold, not hardware-cold.
- Five warm repeats: after each cold sample, execute 100 sequential requests per engine; report aggregate p50/p95/p99, mean, min and max across 500 requests per engine.
- Sustained profile: 100 concurrent workers × 10 requests each (1,000 requests per engine).
- Burst profile: 500 concurrent workers × 1 request each (500 requests per engine). PostgreSQL disposable CI service is initialized with capacity for 600 connections; the CI job timeout is extended to 90 minutes.
- Per-profile metrics: successful requests, errors and representative error samples, elapsed time, throughput and p50/p95/p99 latency.
- Additional diagnostics: PostgreSQL table/GIN index size and EXPLAIN ANALYZE BUFFERS plan; OpenSearch document/store/search/indexing counters and node JVM/CPU/thread-pool observations; one-second Docker CPU/memory sampling.
- Corpus remains 100,000 synthetic search documents with the same query/filter contract. No production data, credentials, schema, ACL adapter, or deployment is used.
- Caveats: container restarts do not purge the host page cache; PostgreSQL uses `simple` text configuration; no relevance judgments, Russian morphology, production IAM/ACL adapter, write/revocation freshness or numeric SLO is implied. Engine choice remains open.
- The harness status reports PASS only when all concurrency requests complete without errors; PARTIAL reports observed load errors without inventing an SLO. P07-G04 remains open pending review of the actual artifact and remaining correctness/relevance work.

### PostgreSQL connection-capacity implementation note

PostgreSQL `initdb` does not support a `--max-connections` argument. The benchmark now sets `max_connections=600` with `ALTER SYSTEM` in autocommit mode, then restarts the disposable PostgreSQL service and waits for health before loading the benchmark corpus. This setting is CI-only and is not a production recommendation.

### First full 100/500 benchmark profile passed — 2026-12-19

- Full-profile run [50434689005](https://github.com/shubinlabs/human-life-architecture/actions/runs/50434689005) completed/success on exact benchmark code head `32af0b3966ace906744a9645ecaad9d88dc8b75e`; JSON artifact [p07-search-engine-benchmark-001 / 17286724883](https://github.com/shubinlabs/human-life-architecture/actions/runs/50434689005/artifacts/17286724883), 2,676 bytes; ZIP SHA-256 `a2524018e6f57c9859b8ccb93f211d904ea136b601c62bc058b6944d6821c940`.
- Both engines indexed 100,000 documents. Six en/ru/de queries returned 20 eligible hits each in both engines; 0 observed public/current/Published filter leaks; document counts remained stable.
- Five service-restart cold repeats (30 first-query samples per engine): PostgreSQL p50/p95/p99 2.748/3.744/3.837 ms; OpenSearch 15.352/51.137/51.187 ms. Host page cache was not purged.
- Five warm repeats (500 requests per engine): PostgreSQL p50/p95/p99 1.375/2.121/2.276 ms; OpenSearch 6.222/10.984/12.710 ms.
- Sustained 100 workers × 10 requests (1,000 per engine): PostgreSQL 1,000/1,000 successes, 0 errors, 1,066.62 req/s, p50/p95/p99 40.757/93.979/112.461 ms; OpenSearch 1,000/1,000, 0 errors, 567.73 req/s, 161.338/272.730/339.572 ms.
- Burst 500 workers × 1 request (500 per engine): PostgreSQL 500/500, 0 errors, 208.94 req/s, p50/p95/p99 313.861/626.248/851.733 ms; OpenSearch 500/500, 0 errors, 600.20 req/s, 419.164/688.544/723.288 ms.
- Diagnostics: PostgreSQL table 21,741,568 bytes and GIN index 10,608,640 bytes; EXPLAIN ANALYZE used the GIN bitmap index scan (1.82 ms in this sample). OpenSearch index store 7,279,900 bytes; JVM heap used 292,623,216 / 1,073,741,824 bytes; search thread-pool rejected=0. Docker samples: max CPU 345.69% OpenSearch / 6.96% PostgreSQL; max memory percent 9.44% / 0.26%; no sampling errors.
- Interpretation boundary: run 002 is a successful full-profile operability result, not an engine decision. It used urllib request connections for OpenSearch and reused PostgreSQL connections, so per-request latency is not perfectly apples-to-apples; the burst throughput also includes client connection setup. The host page cache was not purged.
- A refinement series followed: run [50435285303](https://github.com/shubinlabs/human-life-architecture/actions/runs/50435285303) exposed a namespace collision in the persistent HTTP client; run [50435495021](https://github.com/shubinlabs/human-life-architecture/actions/runs/50435495021) exposed stale keep-alive sockets as BrokenPipe. The client was updated to retry a stale socket once and artifact naming/version advanced to 005.
- Latest refinement run [50435895365](https://github.com/shubinlabs/human-life-architecture/actions/runs/50435895365) was in progress at last read-back; no 005 result is claimed. Use run 002 as the verified full-profile evidence until 005 is read back.
- P07-G04 remains OPEN. Synthetic-only scope; no production ACL adapters, write/revocation freshness, representative relevance judgments, Russian morphology, full entity/relation/revision/actor load, or numeric SLO. No engine selection, production DDL, physical-model acceptance, merge or deployment.

## Package 5 — refinement run 005 verified — 2026-12-19

- Refinement run [50435895365](https://github.com/shubinlabs/human-life-architecture/actions/runs/50435895365) completed/success on benchmark commit `96da374ec2ad86cb9a60b1196e73f885e2360907`. Both PostgreSQL 17 and OpenSearch 2.19.1 service containers initialized; benchmark, JSON generation and artifact upload steps passed.
- Artifact [p07-search-engine-benchmark-005 / 17288616592](https://github.com/shubinlabs/human-life-architecture/actions/runs/50435895365/artifacts/17288616592), 2,671 bytes; ZIP SHA-256 `3b4c7ec04a2695e0fac6d8425956bbedb71f87b1a5d1ccd0a8cdaed30c252f07`. Artifact API confirms it exists, is unexpired and belongs to this run.
- Corpus: 100,000 documents indexed in each engine; six en/ru/de locale/query cases returned 20 hits per engine; document counts stable; result-set parity deliberately not asserted.
- Cold service-restart first-query samples (5 restarts × 6 queries = 30 samples/engine), p50/p95/p99 ms: PostgreSQL 2.609/3.688/3.957; OpenSearch 15.240/41.448/41.781. Host page cache was not purged.
- Warm (5 × 100 = 500 requests/engine), p50/p95/p99 ms: PostgreSQL 1.216/1.826/2.193; OpenSearch 6.077/10.409/13.068.
- Sustained 100 workers × 10 requests: PostgreSQL 1,000/1,000 success, 0 errors, 1,159.15 req/s, p50/p95/p99 25.395/93.121/291.450 ms; OpenSearch 1,000/1,000, 0 errors, 885.71 req/s, p50/p95/p99 45.270/444.634/793.109 ms.
- Burst 500 workers × 1 request: PostgreSQL 500/500 success, 0 errors, 224.40 req/s, p50/p95/p99 187.032/491.601/623.456 ms; OpenSearch 500/500, 0 errors, 529.66 req/s, p50/p95/p99 399.217/669.102/731.604 ms.
- Compared with the earlier run, OpenSearch now uses a persistent per-thread HTTPConnection and retries a stale socket once after OSError; PostgreSQL uses persistent psycopg connections per worker for concurrent runs and a reused connection for sequential runs. The prior urllib-per-request path is removed from the query hot path. This improves connection-lifecycle symmetry, but driver/protocol differences remain; these measurements are still directional and not an engine decision.
- The benchmark harness does not expose a retry counter, so zero benchmark errors does not prove zero internal reconnect attempts. No failed requests were recorded; no claim is made about exact retry frequency.
- P07-G04 remains OPEN. Synthetic 100k search-only corpus; no representative relevance judgments, Russian morphology, production ACL adapters, revocation/write freshness, complete entity/relation/revision/actor integrated load, host page-cache control or numeric SLO. No engine selection, production DDL, physical-model acceptance, merge or deployment.

## Package 5 — connection instrumentation refinement and measured rerun

The benchmark harness now uses an eager, persistent client connection per worker for both engines:
- PostgreSQL: one psycopg connection per worker, reused for that worker's request batch.
- OpenSearch: one persistent HTTPConnection per worker, explicitly connected before the synchronized request phase and reused for that worker's request batch.
- Sequential cold/warm phases reuse one connection per engine. Cold service restarts explicitly close/re-establish the clients before measuring the next first-query sample.
- Client connection establishment is measured separately from query execution. Query timers start only after the corresponding client connection is established. Recovery/retry time remains part of the affected request latency.
- Machine-readable counters report connection attempts, successful connections, reconnects, retries, timeouts and connection errors per engine; connection setup latency is summarized separately.
- The stale OpenSearch keep-alive socket path retains a single bounded retry. PostgreSQL operational/interface failures during concurrent requests trigger one reconnect and retry.
- The script has one entry point; the earlier duplicate main() invocation was removed so a workflow run cannot silently execute the full benchmark twice.

Comparability boundary: both engines now use the same per-worker connection ownership and eager-connect-before-measurement pattern, but their native drivers, protocols and connection semantics are not identical. The figures remain directional. The instrumented rerun is recorded below by its exact GitHub Actions run and artifact. The artifact's internal harness label and upload name remain 005; run ID and commit SHA uniquely identify this execution.

### Instrumented full-profile rerun — 2026-12-19

- GitHub Actions [run 50518311629](https://github.com/shubinlabs/human-life-architecture/actions/runs/50518311629) completed/success on exact benchmark code head `6d793e824d99977873deda9bd997490528268268`. Both disposable service containers initialized; benchmark execution and artifact upload passed.
- Machine-readable artifact [p07-search-engine-benchmark-005 / 17321039996](https://github.com/shubinlabs/human-life-architecture/actions/runs/50518311629/artifacts/17321039996), 3,043 bytes; ZIP SHA-256 `0fdd529b09ee67697d2fa87884f633817968383471b874f9206b7db3ca6c6a60`; artifact API confirms it is available and unexpired. The JSON payload SHA-256 is `1b9dba4c6d46b1af56dbd6369941d09f0b45b346ebd3b262b7d276fa0e615fb6`.
- Profile completed: 100,000 documents indexed in each engine; six en/ru/de query cases each returned 20 eligible hits per engine; 0 observed public/current/Published filter leaks; document counts stable; result-set parity not asserted.
- Cold service-restart first-query samples (5 restarts × 6 queries = 30 samples/engine), p50/p95/p99 ms: PostgreSQL 1.818/2.968/3.026; OpenSearch 9.027/32.939/35.650.
- Warm repeats (5 × 100 = 500 requests/engine), p50/p95/p99 ms: PostgreSQL 1.008/1.206/1.643; OpenSearch 4.081/6.675/8.100.
- Sustained 100 workers × 10 requests: PostgreSQL 1,000/1,000 success, 0 errors, 1,474.07 req/s, p50/p95/p99 35.530/79.982/99.052 ms; OpenSearch 1,000/1,000, 0 errors, 891.34 req/s, p50/p95/p99 88.756/184.696/242.476 ms.
- Burst 500 workers × 1 request: PostgreSQL 500/500 success, 0 errors, 294.59 req/s, p50/p95/p99 312.677/491.434/517.317 ms; OpenSearch 500/500, 0 errors, 719.52 req/s, p50/p95/p99 319.821/408.948/436.735 ms.
- Connection counters — PostgreSQL: 607 attempts, 607 successful, 6 reconnects, 0 retries, 0 timeouts, 0 connection errors. OpenSearch: 606 attempts, 606 successful, 5 reconnects, 0 retries, 0 timeouts, 0 connection errors.
- Connection setup latency p50/p95/p99 ms — PostgreSQL 31.491/52.901/61.105; OpenSearch 0.326/1.107/1.887. These setup timings are explicitly outside query latency. The PostgreSQL driver establishes/authenticates a database session while the OpenSearch HTTP client establishes a TCP connection; this protocol-level asymmetry remains and prevents treating setup-time comparison as fully equivalent.
- Diagnostics: PostgreSQL table 21,741,568 bytes; GIN index 10,608,640 bytes; EXPLAIN ANALYZE execution 1.402 ms with a GIN bitmap index scan. OpenSearch index store 7,270,532 bytes; JVM heap 229,730,608 / 1,073,741,824 bytes; search thread-pool rejected=0. Resource sampler: 27 samples/container, no sampling errors; max CPU 336.04% OpenSearch / 199.76% PostgreSQL; max memory 1.45 GiB / 40.91 MiB.
- Interpretation: query latency excludes client setup; request latency includes a recovery/retry if one occurs. The observed run had no retries, timeouts or connection errors. Persistent per-worker connection ownership is aligned, but driver/protocol differences remain. Results are directional, environment-specific and not an engine selection.
- Limitations remain: host page cache not purged; 100k search-only synthetic corpus rather than integrated entity/relation/revision/actor growth data; PostgreSQL `simple` text configuration; no Russian morphology/relevance judgments, production ACL adapter, write/revocation propagation or numeric SLO.
- P07-G04 remains OPEN. No production DDL, migrations, physical-model acceptance, engine selection, main synchronization, merge or deployment.

## Package 5 — comparable transport and protocol readiness measurements (revision 007)

The next refinement separates two different setup layers without pretending PostgreSQL and OpenSearch share the same application protocol:

1. **Comparable transport baseline:** before opening each actual persistent client, the harness performs a standalone TCP connect probe to the same engine endpoint using the same Python `socket.create_connection` implementation, records its latency and probe attempt/success/timeout/error counters, then closes the probe socket. This is a separate endpoint measurement, not a claim that the probe socket is the client's query socket.
2. **Protocol-specific client readiness:** PostgreSQL measures `psycopg.connect` through PostgreSQL startup and authentication. OpenSearch measures persistent `HTTPConnection.connect()` followed by a successful `GET /` response. These readiness timings remain protocol-specific and must not be ranked as equivalent operations.
3. **Query timing:** continues only after the persistent client is ready. TCP probe and client readiness timings are excluded from search-query latency.
4. **Existing counters:** connection attempts, successful connections, reconnects, retries, timeouts and connection errors are preserved. New transport probe counters and latency distributions are separate. The legacy `connection_setup_latency` field remains as an alias for protocol-specific client readiness to avoid breaking older artifact readers.
5. **Workload:** unchanged approved profile — 100,000 synthetic documents per engine, 5 cold service restarts, 5 warm repeats (500 requests/engine), 100×10 sustained and 500×1 burst.


### Revision 007 — verified TCP baseline and client readiness results

GitHub Actions run [50519257528](https://github.com/shubinlabs/human-life-architecture/actions/runs/50519257528) completed **SUCCESS** on exact harness commit `772cd870cdf6ebf7e39528dce9410b4b5c0de928`. Benchmark, artifact upload and container shutdown steps all succeeded. The uploaded artifact is named `p07-search-engine-benchmark-005` (legacy workflow artifact name), ID `17322805513`; its ZIP SHA-256 is `a9e8d2b9a4a51d9c264ddb7df860db6c4927e37e57dd8ee484de6f467a552dda`. The contained JSON labels the run `P07-SEARCH-ENGINE-BENCHMARK-007`, status `PASS`; JSON SHA-256 `dfdb9f957a21ee1c289ceab4be34eb95cead0ccaf2227dc07721e3913a929135`.

**Transport TCP connect latency, ms (same standalone socket probe implementation):**

| Engine | Samples | p50 | p95 | p99 | Mean | Max |
|---|---:|---:|---:|---:|---:|---:|
| PostgreSQL | 607 | 1.317 | 15.978 | 23.412 | 3.957 | 33.574 |
| OpenSearch | 606 | 0.860 | 4.578 | 6.627 | 1.360 | 11.120 |

**Protocol-specific client readiness latency, ms (not directly equivalent operations):**

| Engine | Samples | p50 | p95 | p99 | Mean | Max |
|---|---:|---:|---:|---:|---:|---:|
| PostgreSQL `psycopg.connect` incl. startup/authentication | 607 | 75.907 | 137.517 | 162.888 | 80.653 | 216.277 |
| OpenSearch persistent HTTP connection + successful `GET /` | 606 | 5.235 | 37.190 | 43.997 | 11.195 | 51.700 |

The legacy `connection_setup_latency` values exactly alias `client_ready_latency`. Existing connection counters are preserved: PostgreSQL 607 attempts / 607 successful / 6 reconnects / 0 retries / 0 timeouts / 0 connection errors; OpenSearch 606 / 606 / 5 / 0 / 0 / 0. Transport probes: PostgreSQL 607/607 successes; OpenSearch 606/606; both engines had 0 probe timeouts and 0 probe errors.

**Approved workload and outcome:** 100,000 synthetic documents indexed per engine; 5 cold restarts (30 first-query samples/engine); 5 warm repeats (500 requests/engine); sustained 100×10 (1,000 requests/engine); burst 500×1 (500 requests/engine). All six en/ru/de query cases returned 20 hits per engine; zero observed returned-result ACL leakage; stable document counts; result-set parity not asserted. Concurrency requests: PostgreSQL 1,500/1,500 successful and OpenSearch 1,500/1,500 successful; zero request errors.

Query latency remains separate from both setup layers. Cold p50/p95/p99 ms: PostgreSQL 2.813/4.166/4.476; OpenSearch 15.679/63.938/66.606. Warm p50/p95/p99 ms: PostgreSQL 1.533/2.242/2.332; OpenSearch 5.398/9.383/13.178. Sustained 100×10: PostgreSQL 920.72 req/s, p50/p95/p99 46.461/126.810/193.815 ms; OpenSearch 695.50 req/s, 114.537/175.662/209.700 ms. Burst 500×1: PostgreSQL 177.56 req/s, 501.996/869.975/910.873 ms; OpenSearch 369.18 req/s, 369.775/524.530/569.540 ms.

**Interpretation and boundary:** the standalone TCP probe is the comparable transport baseline. Client readiness remains protocol-specific (PostgreSQL session startup/authentication vs OpenSearch HTTP readiness) and is directional, not a like-for-like application operation. Results are environment-specific and do not select an engine. Host page cache was not explicitly purged; corpus remains synthetic search-only; Russian morphology/relevance, production ACL adapter, write/revocation propagation, integrated entity/relation/revision/actor growth corpus and numeric SLO are not tested. P07-G04 remains OPEN; P07-G10 remains NOT PASSED. No production DDL/migrations, physical-model acceptance, engine selection, merge or deployment.


## P-07 revision 007 — artifact label correction verified and repeat execution (2026-12-19)

**Execution:** [GitHub Actions run 50520131702](https://github.com/shubinlabs/human-life-architecture/actions/runs/50520131702) completed SUCCESS on workflow-only commit `860be755d8d4b588a2cd9e79c08e4d8f7de933d7`. Job `disposable-search-benchmark`, benchmark step, artifact upload and container shutdown all succeeded. Workflow artifact is now correctly named `p07-search-engine-benchmark-007`, ID `17321914164`, 3,342 bytes, ZIP SHA-256 `7a9c84bfa1780931722369166cd1f03d179474214c5d29671fa4bfb87d4a3739`. Artifact was downloaded and inspected. It contains `p07-search-benchmark-result.json` (13,159 bytes), JSON SHA-256 `148b7d0225b1ea2b09334a592ab78c1bdde7ee429fa7d57d9e321566af949c56`; payload run label `P07-SEARCH-ENGINE-BENCHMARK-007`, status `PASS`.

**Profile verification:** unchanged: 100,000 synthetic search documents per engine; five service-restart cold repeats; five warm repeats / 500 requests per engine; sustained 100 workers × 10 requests; burst 500 workers × 1 request; six en/ru/de query cases. Both engines indexed 100,000 documents; each of the six query cases returned 20 hits per engine; 0 observed returned-result ACL leakage; stable document counts; result-set parity not asserted. Concurrency: 3,000/3,000 successful requests across sustained and burst phases; zero errors. The workflow edit changed only the artifact upload name; benchmark script and approved workload parameters were not changed.

**Repeat-run measurements (ms unless noted):**
- Cold service-restart first query, 30 samples/engine — PostgreSQL p50/p95/p99 1.880/2.803/2.934; OpenSearch 9.417/35.394/38.200.
- Warm, 500 requests/engine — PostgreSQL 1.013/1.549/1.632; OpenSearch 3.981/6.696/9.084.
- Sustained 100×10 — PostgreSQL 1,397.47 req/s, p50/p95/p99 29.000/96.153/120.718; OpenSearch 890.98 req/s, 80.561/165.410/217.167.
- Burst 500×1 — PostgreSQL 284.82 req/s, 319.668/498.092/517.765; OpenSearch 492.50 req/s, 290.016/390.690/414.100.

**Connection evidence:**
- Comparable standalone TCP connect probe — PostgreSQL 607 samples, p50/p95/p99 0.631/9.064/13.621; OpenSearch 606 samples, 0.589/2.788/4.494. All probes succeeded; zero probe timeouts/errors.
- Protocol-specific readiness (not equivalent operations) — PostgreSQL psycopg startup/authentication, 607 samples, p50/p95/p99 38.237/65.417/73.013; OpenSearch persistent HTTP connection + successful GET /, 606 samples, 4.261/13.777/17.036.
- Counters — PostgreSQL 607 attempts / 607 successful / 6 reconnects / 0 retries / 0 timeouts / 0 connection errors; OpenSearch 606 / 606 / 5 / 0 / 0 / 0.

**Interpretation:** this is a second successful execution of the same approved profile, not a change to the profile. Its latency and throughput values differ from the prior successful run, as expected for separate environment-specific executions; retain both runs as independent evidence rather than averaging them or silently replacing the prior result. The artifact label mismatch is resolved. The standalone TCP probe remains the comparable transport baseline; protocol-specific readiness remains directional only. No engine is selected.

**Limitations:** host page cache is not explicitly purged; the corpus is synthetic search-only; PostgreSQL simple text configuration is used; no Russian morphology or relevance judgments, production ACL adapter, write/revocation propagation, integrated entities/relations/revisions/actors growth workload or numeric SLO is tested. No production DDL/migrations, physical-model acceptance, engine selection, merge or deployment follows from this run.

**Package decision:** owner approved P-07 Integrated Closure Package in hybrid-priority mode: compare PostgreSQL FTS, OpenSearch and a PostgreSQL-source-of-truth + OpenSearch-search-projection hybrid, treating hybrid as the leading hypothesis but not a predetermined decision. Work on the integrated package may begin now that run 50520131702 and artifact 17321914164 are verified. P07-G04 remains OPEN; P07-G10 remains NOT PASSED.


## P-07 Integrated Closure Package — P07-A initial cross-run consistency review

The two successful revision-007 executions are retained as independent run-level observations:
- Earlier run [50519257528](https://github.com/shubinlabs/human-life-architecture/actions/runs/50519257528), artifact 17322805513 (legacy upload label 005; JSON label 007).
- Label-correction rerun [50520131702](https://github.com/shubinlabs/human-life-architecture/actions/runs/50520131702), artifact 17321914164 (upload and JSON label 007).

The approved workload parameters match. However, aggregate p50 and throughput values differ materially between the two executions:
- Cold p50 decreased in the second run by 33.2% for PostgreSQL and 39.9% for OpenSearch.
- Warm p50 decreased by 33.9% and 26.3%, respectively.
- Sustained throughput increased by 51.8% and 28.1%.
- Burst throughput increased by 60.4% and 33.4%.
- TCP-connect p50 decreased by 52.1% and 31.5%; protocol-specific readiness p50 decreased by 49.6% and 18.6%.

**Interpretation:** both engines moved in the same general direction between runs, which is consistent with run-environment/cache/load variation affecting both candidates. The current evidence does not isolate the cause. In particular, service-restart cold runs do not purge the host page cache; environment/runner resource manifests and controlled host-level conditions are insufficient to attribute the differences. Five within-run cold repeats and 500 warm requests do not equal five independent runner-level replications.

**P07-A finding:** profile integrity and artifact provenance are verified, but cross-run reproducibility is not yet characterized. Do not average the two run aggregates, claim stable absolute latency, or select an engine from these two runs. Preserve per-run values separately. Before any further measurement, define a minimal run-environment manifest and a run-level comparison method; preserve the same workload profile unless the owner separately approves a profile change. The next P07-A deliverable is a benchmark-integrity note defining required environment metadata, per-run reporting and treatment of repeat variability.


## P07-A reproducibility specification

The normative environment-manifest, measurement semantics, cache-state, independent-run comparison, evidence-retention and conclusion rules are defined in [`P07_BENCHMARK_REPRODUCIBILITY_SPECIFICATION.md`](P07_BENCHMARK_REPRODUCIBILITY_SPECIFICATION.md). This specification does not alter the approved workload profile or authorize additional runs. Existing revision-007 executions remain separate observations; cross-run absolute performance comparison is conditionally comparable because exact runner/hardware/cache metadata is incomplete. See P07-A §6 for the run identities and comparison limits.


## P07-B integrated representative workload specification

The logical HLA entity model, deterministic synthetic fixture, en/ru/de language coverage, query and read/write lifecycle catalogue, candidate execution paths, correctness gates and fixture-manifest requirements are defined in [`P07_B_REPRESENTATIVE_WORKLOAD_SPECIFICATION.md`](P07_B_REPRESENTATIVE_WORKLOAD_SPECIFICATION.md). This is a design specification only: it does not alter the approved revision-007 profile or authorize expanded workload execution, production schema, DDL or migrations. P07-C will define ACL and consistency acceptance tests against this workload.

## P07-C — ACL and Consistency Specification

The integrated ACL, search/derived-data authorization, revocation, projection propagation, freshness, replay/recovery, convergence and zero-leak correctness contract is specified in [`P07_C_ACL_AND_CONSISTENCY_SPECIFICATION.md`](./P07_C_ACL_AND_CONSISTENCY_SPECIFICATION.md) (v1.0.0). It is a design specification only: no production IAM adapter, numeric freshness SLO, engine choice, schema/DDL/migration, or expanded benchmark run is approved. P07-G04 remains OPEN and P07-G10 remains NOT PASSED.


## P07-D — architecture comparison specification

The three-candidate comparison contract for PostgreSQL FTS, OpenSearch with authoritative authorization, and PostgreSQL-source-of-truth + OpenSearch-projection hybrid is defined in [`P07_D_ARCHITECTURE_COMPARISON_SPECIFICATION.md`](./P07_D_ARCHITECTURE_COMPARISON_SPECIFICATION.md) (v1.0.0). It applies P07-A reproducibility, P07-B representative workload and P07-C ACL/consistency/recovery requirements as one shared contract. It requires equivalent logical fixtures, authorization semantics, lifecycle scenarios, correctness gates and end-to-end measurement boundaries; security failures are hard failures and invalidate performance ranking. Numeric `W_public`, RPO/RTO, relevance thresholds, decision weights and final engine selection remain unapproved/owner-controlled. This is a design specification only: revision-007 profile is unchanged, and no expanded three-candidate workload implementation or execution, production DDL/migrations, provisioning, deployment or merge is authorized. P07-G04 remains OPEN and P07-G10 remains NOT PASSED.


## P07-E — integrated evaluation and closure package

The remaining P-07 work is consolidated into one coordinated execution campaign defined by [`P07_E_INTEGRATED_EVALUATION_AND_CLOSURE_PACKAGE.md`](./P07_E_INTEGRATED_EVALUATION_AND_CLOSURE_PACKAGE.md) (v1.0.0). It combines readiness and profile freeze, integrated test matrix, harness/evidence integration, three-candidate execution (PostgreSQL FTS, OpenSearch with authoritative authorization, Hybrid), comparative analysis, architecture ADR and P-07 closure bundle. This is the final planned P-07 package; no separate P07-F stage is required. The document is specification-ready only: expanded profile implementation/execution requires explicit approval of this exact package and its unresolved entry decisions. Revision-007 remains unchanged. No production IAM, DDL/migrations, provisioning, deployment, engine selection or merge is authorized. P07-G04 remains OPEN; P07-G10 remains NOT PASSED; PR #42 remains unmerged.


## P07-E owner approval and versioned execution profile

- Owner approved P07-E Integrated Evaluation and Closure Package v1.0.0 and the one-campaign/no-P07-F approach on 2026-12-19.
- Added the controlled companion profile [P07-E Versioned Integrated Execution Profile v1.0.0](./P07_E_VERSIONED_INTEGRATED_EXECUTION_PROFILE.md) in commit `54e9bcb4d2c4d391360fca24286253e495639809`.
- The profile fixes the three-candidate comparison scope (PostgreSQL FTS; OpenSearch with authoritative ACL; PostgreSQL source of truth + OpenSearch projection Hybrid), P07-B Q01–Q18 workload families, and the 65-test P07-E matrix. Hybrid remains a prioritized hypothesis, not a predetermined winner.
- The profile explicitly records all unresolved owner inputs as TBD/NOT APPROVED rather than inheriting revision-007 parameters or inventing values: fixture cardinalities/distributions, concrete query assertions, load/concurrency/repetition/cache model, candidate versions/configurations, authoritative IAM contract, `W_public`, relevance labels, recovery/retention/RPO/RTO assumptions, environment, resource/cost envelope and evidence retention.
- **Authorization boundary:** P07-E package approval and profile preparation do not authorize expanded benchmark execution. The integrated campaign is not execution-ready until the readiness checklist is evidenced and a separate explicit owner authorization starts the campaign. Revision-007 remains frozen and unchanged. No production DDL/schema/migrations/ORM, production IAM/RLS, provisioning/deployment, engine selection or PR #42 merge is authorized. P07-G04 remains OPEN; P07-G10 remains NOT PASSED.


## P07-E final campaign manifest and readiness snapshot

- Added [P07-E Final Integrated Campaign Manifest v1.0.0](./P07_E_FINAL_CAMPAIGN_MANIFEST_v1.0.0.md) in commit `27da93260172f62d979fb4a9b6ff9dfb47b6e3e8`.
- The manifest pins exact P07-A/B/C/D/E and execution-profile source commits plus Git blob IDs; records the already approved Package 5 synthetic baseline (100k entities, 1m relations, 250k revisions, 100k search documents, 10k actors; intended later engine-backed shape 100 sustained / 500 burst / five cold and five warm repeats); separates existing corpus/ACL correctness evidence from P07-E benchmark evidence; defines the three candidates and one-campaign identity/evidence schema.
- Evidence-backed readiness checklist: **4 PASS / 5 PARTIAL / 11 OPEN**. Main blockers: concrete Q01–Q18 catalogue and expected results; P07-E fixture/parity manifest; candidate revisions/configs/topology; authoritative ACL contract; `W_public`; relevance disposition; recovery/retention/RPO/RTO; candidate-comparable environment; resource/cost ceilings; durable evidence retention; integrated harness/self-test. P07-E-EP v1.0.0 is prepared but separate approval as the exact executable profile is not yet recorded.
- Existing 100/500 and five cold/warm repeats are approved intended targets, not evidence that concurrency/latency runs were executed. Existing Package 5 generator/ACL artifacts are not P07-E three-candidate benchmark results.
- **Execution remains blocked and unauthorized.** No expanded benchmark was started; revision-007 unchanged; no production DDL/migrations/IAM/RLS, provisioning/deployment, engine selection or PR #42 merge. P07-G04 OPEN; P07-G10 NOT PASSED.


### Owner approval — exact P07-E executable profile
- Owner explicitly approved the exact `P07-E-EP v1.0.0` as the final executable profile with the confirmation: “Подтверждаю”. The approval is tied to the profile already pinned in the protocol source lock: HLA commit `54e9bcb4d2c4d391360fca24286253e495639809`, profile blob `ffc844e45e427696256acaa96a6b6bcf42319aaf`.
- This closes readiness item R-03 only. It does **not** authorize campaign start, harness implementation, candidate provisioning, or any expanded benchmark. A separate explicit authorization to start the entire P07-E campaign remains mandatory after all other readiness blockers are resolved.
- Readiness changes from 4 PASS / 5 PARTIAL / 11 OPEN to **5 PASS / 4 PARTIAL / 11 OPEN**. All other checklist statuses and execution boundaries remain unchanged.


### P07-E readiness closure bundle
- Consolidated the 15 remaining readiness items R-05–R-19 into `P07_E_READINESS_CLOSURE_BUNDLE_v1.0.0.md` (commit `7416dd56af68cb87407dabb950b841d7025a394e`). The bundle groups all work into six coordinated workstreams and one owner-decision batch OD-01–OD-08.
- The bundle is not a campaign-start authorization. No expanded benchmark, candidate provisioning, production DDL/migrations/IAM/RLS or engine selection is authorized. Readiness remains 5 PASS / 4 PARTIAL / 11 OPEN until each item has its required evidence.
