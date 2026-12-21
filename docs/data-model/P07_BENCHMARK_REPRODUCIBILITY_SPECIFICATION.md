# HLA — P07-A benchmark reproducibility specification

**Document ID:** P07-A  
**Version:** 1.0.0  
**Date:** 2026-12-19  
**Status:** Owner-authorized specification; implementation of additional capture fields and any new benchmark execution requires a separate work item/approval  
**Scope:** Synthetic PostgreSQL FTS vs OpenSearch benchmark evidence in HLA Stage 3  
**Related:** P-07 Integrated Closure Package, P07-G04, P07-G10, ADR-009, ADR-011, `P07_WORKLOAD_ACL_BENCHMARK_PROTOCOL.md`

## 1. Purpose and decision boundary

This specification defines the minimum evidence needed to describe, reproduce, and compare P-07 benchmark executions. It covers environment identity, workload identity, measurement semantics, cache treatment, independent-run comparison, raw evidence retention, and the limits of architectural conclusions.

It does **not** change the owner-approved workload profile, benchmark query catalogue, candidate engines, container versions, or execution topology. It does not authorize a new run, production provisioning, production schema/DDL, migrations, numeric SLOs, engine selection, or closure of P07-G04/P07-G10.

The current approved profile remains exactly as recorded in the benchmark protocol: 100,000 synthetic search documents per engine; five cold restarts; five warm repeats / 500 warm requests; sustained 100 workers × 10 requests; burst 500 workers × 1 request; six en/ru/de query cases. Any future profile change is a separately approved decision and must receive a new profile identifier.

## 2. Evidence model and identity

Every execution is an immutable run-level observation. Never overwrite a prior result or treat repeated samples within one run as independent infrastructure replications.

Each run must be identified by:
- workflow run ID and attempt number;
- repository, branch/ref, exact commit SHA, workflow file path and workflow revision;
- benchmark profile ID/version and harness SHA-256;
- artifact name, artifact ID, creation/expiry timestamps, ZIP SHA-256;
- every payload filename, byte size and SHA-256;
- machine-readable result run label, status, seed and timestamp;
- database/search service image references, preferably immutable digests as well as tags.

A rerun of the same workflow commit is a new run identity. It must produce a separate artifact and remain separately addressable.

## 3. Environment manifest

### 3.1 Required manifest fields

Each future benchmark artifact should contain an `environment-manifest.json` (or an equivalently versioned embedded object) with the following fields. Unknown values must be recorded as `unknown`/null with a reason; they must never be guessed.

| Area | Required fields |
|---|---|
| Execution identity | UTC start/end, workflow run ID/attempt, job ID, runner name/OS/architecture, runner image/version, region if exposed |
| CPU | logical CPU count, architecture/model if exposed, allocated quota/cgroup CPU limit, benchmark process affinity if constrained |
| Memory | total/available memory, cgroup memory limit, swap availability/limit |
| Storage | filesystem type, volume/device class if exposed, free/total capacity, mount options, container writable-layer/volume arrangement |
| OS/runtime | OS distribution/version/kernel, Python version, benchmark dependency lock/version, locale/timezone |
| Container runtime | Docker client/server versions, Compose version if used, storage driver, cgroup version |
| Database | exact PostgreSQL image tag and digest, server version, effective non-secret configuration, extensions, database encoding/collation, connection limits |
| Search engine | exact OpenSearch image tag and digest, server version, JVM version/options, effective non-secret cluster/index settings, shard/replica counts |
| Workload | profile ID, harness commit/hash, corpus/query fixture identity, seed, exact dataset/query counts, locale mix |
| Execution controls | service health timestamps, startup/restart procedure, warm-up procedure, timeout/retry policy, worker/pool limits |
| Contention | other benchmark jobs/processes if observable, runner co-tenancy limitations, background load observations |
| Cache controls | restart scope, page-cache state/control, engine buffer/cache state, index refresh/merge state, warm-up sequence |
| Evidence integrity | raw result, logs, plans, manifest and artifact checksums |

Credentials, passwords, tokens, connection strings containing secrets, personal data and other sensitive values must never be stored in the manifest. Record redacted effective configuration or a stable hash plus a safe allow-listed configuration export.

### 3.2 Current known environment versus unknowns

The currently verified workflow declares:
- GitHub-hosted `ubuntu-latest` runner;
- Python 3.13;
- `psycopg[binary]==3.2.9`;
- PostgreSQL service image `postgres:17`;
- OpenSearch service image `opensearchproject/opensearch:2.19.1`;
- OpenSearch single-node mode, security plugin disabled for this disposable synthetic benchmark, 1 GiB JVM heap;
- benchmark-only local service credentials and ports.

These declarations are not a complete hardware/environment manifest. The exact runner image revision, CPU model/quota, RAM, disk/device characteristics, kernel, Docker server version/storage driver, service image digests, effective PostgreSQL settings, and observed co-tenancy are not established by the current artifacts. Record these as **unknown for the existing runs**. Do not retrospectively infer them from the `ubuntu-latest` label.

## 4. Measurement semantics

All durations are milliseconds unless stated otherwise. Preserve raw samples where available; percentiles alone are insufficient for later re-analysis.

### 4.1 Transport TCP connect

The comparable transport metric is a standalone TCP handshake measured by the same `socket.create_connection` probe against each engine endpoint. Report:
- sample count, success count, timeout/error count;
- p50/p95/p99, mean, min/max;
- host/port endpoint identity (without credentials);
- probe timeout and sampling context.

This measures TCP connection establishment only. It excludes database authentication, PostgreSQL startup, HTTP request processing and query execution.

### 4.2 Protocol-specific client readiness

Report separately and label the actual operation:
- PostgreSQL: `psycopg.connect`, including PostgreSQL startup/authentication;
- OpenSearch: persistent HTTP connection establishment plus successful `GET /` readiness request.

These are not equivalent protocol operations. Do not rank them as a like-for-like connection benchmark or combine them with TCP latency. They are useful operational readiness observations only.

The legacy `connection_setup_latency` field is an alias of client readiness where present; it must not be counted as an additional independent metric.

### 4.3 Query latency and throughput

Keep query latency distinct from setup/readiness. Report cold and warm phases separately, and sustained and burst phases separately. For each engine and phase include:
- target requests, successes, failures and retries;
- p50/p95/p99 and raw sample count;
- elapsed wall time and throughput definition;
- worker count, requests per worker and barrier/start semantics;
- timeout/error classification;
- CPU, memory and I/O observations with sampling interval and sampling gaps.

Throughput is successful completed requests divided by the declared phase wall time. Do not compare throughput values if request counts, worker topology, timing boundaries or error treatment differ.

### 4.4 Correctness gates

Performance results are interpretable only when preconditions pass:
- expected document/index counts match;
- the same logical corpus and query catalogue are used for both engines;
- each query returns eligible results and respects declared filters;
- no bulk indexing failures or hidden request errors;
- no observed unauthorized result leakage in the tested scenario;
- all requested load operations are accounted for as success or explicit error.

A pass in the current synthetic public/current filter check is not evidence that production IAM, revocation propagation, or the owner-module authorization boundary is correct.

## 5. Cold, warm and cache-state protocol

The terms cold and warm must describe the exact reset boundary, not imply a stronger cache guarantee than the test provides.

For each phase, record:
1. which containers/processes were restarted and when;
2. whether database and search-engine process memory was reset;
3. whether the host page cache was purged (yes/no/not available);
4. whether database shared buffers, OpenSearch/JVM caches, filesystem cache and index state were reset or retained;
5. whether index refresh/segment merge completed;
6. exact warm-up requests and whether their measurements were excluded;
7. time between restart, health readiness, indexing/refresh and measurement.

A container restart does not prove that the host page cache was cleared. If the runner does not expose safe page-cache controls, explicitly record page-cache state as uncontrolled. In that case label the phase **service-restart cold / host-cache uncontrolled**, not fully cold. Do not compare it to a run with different cache controls as an equivalent cold-cache experiment.

Warm runs must use the same declared warm-up sequence and must state whether cache state is carried over from prior phases. Do not silently discard outliers; preserve raw samples and state any exclusion rule before analysis.

## 6. Independent-run comparison method

### 6.1 Unit of analysis

The independent comparison unit is the complete workflow execution (run ID + attempt), not an individual query, TCP probe, worker request, cold repeat, or warm repeat. Samples inside one run are nested observations and share runner, service, cache and load conditions.

### 6.2 Required comparison procedure

For every pair/group of runs:
1. Verify profile ID/version, harness hash, query/corpus identity, service versions and execution topology.
2. Verify artifact integrity and parse each result independently.
3. Compare environment manifests field-by-field; classify each field as equal, different, or unknown.
4. Compare correctness outcomes before comparing performance.
5. Compare per-run distributions and phase metrics without pooling raw samples across runs by default.
6. Report absolute values for each run, absolute deltas and relative percentage deltas using a declared denominator.
7. Describe direction consistency across engines and phases; flag common-mode shifts.
8. Examine resource, cache and runner differences before attributing a shift to an engine.
9. Preserve contradictory or anomalous runs; exclude a run only for a documented predeclared validity failure, never because its result is inconvenient.
10. State whether evidence supports repeatability, environment comparability, or only profile-level consistency.

Do not average run-level p50/p95/p99 or throughput values to manufacture a pooled result. If a pooled estimate is later required, define the statistical method first, retain raw samples, account for run-level clustering, and obtain approval for the analysis plan. With too few independent runs, report descriptive variation only.

### 6.3 Run comparability classes

Assign one of these labels:
- **Comparable:** profile, harness, service versions, topology and material environment controls match; no material unknowns affecting the metric.
- **Conditionally comparable:** workload identity matches, but one or more environment/cache variables differ or are unknown; directional comparison only with explicit caveats.
- **Not comparable:** workload/profile, correctness, service version, measurement semantics or execution topology materially differ.

A run can be comparable for one metric and conditionally comparable for another. For example, TCP transport can be comparable while protocol readiness is inherently non-equivalent.

### 6.4 Current revision-007 executions

The two currently verified executions are:
- run `50519257528`, artifact `17322805513` (legacy upload name `p07-search-engine-benchmark-005`; JSON identifies revision 007);
- run `50520131702`, artifact `17321914164` (upload name `p07-search-engine-benchmark-007`).

Both use the same approved workload profile and the same declared workflow service versions. Their aggregate metrics move materially between runs, with both engines generally shifting in the same direction. The existing artifacts do not contain enough exact runner/hardware/cache metadata to attribute the shifts causally.

Therefore:
- retain both as separate valid run observations;
- treat profile identity as verified;
- classify cross-run absolute performance comparison as **conditionally comparable**;
- do not average or pool their aggregate metrics;
- do not claim stable absolute latency, causal engine superiority, or final engine selection from these two runs.

## 7. Variability and reporting

Every report must show:
- run-level metrics side by side;
- per-run sample counts and error counts;
- absolute and relative deltas;
- environment-difference/unknown table;
- cache-control classification;
- limitations and any validity exclusions;
- conclusions separated into observed fact, plausible explanation and unverified hypothesis.

Where raw samples exist, preserve them. If the artifact contains only aggregates, explicitly mark that the distribution cannot be independently recomputed. Do not invent confidence intervals or significance claims from aggregate percentiles.

No numeric reproducibility tolerance is set by this specification. A future tolerance requires an owner-approved decision tied to a specific metric, phase, environment class and number of independent runs. Until then, report descriptive variation and avoid pass/fail claims about performance stability.

## 8. Evidence packaging and retention

Each run evidence package should contain:
- machine-readable benchmark result JSON;
- environment manifest;
- complete workflow/job logs or stable GitHub run references;
- benchmark harness source revision and SHA-256;
- profile/query/corpus fixture identity and seed;
- service configuration export with secrets removed;
- raw metric samples where available;
- query plans and resource samples where the harness captures them;
- artifact metadata and SHA-256 for ZIP and each payload file;
- concise human-readable run report.

Use immutable run-specific artifact names, never reuse a name that obscures a new execution. Retain the exact artifact ID and expiry date in the evidence register. Copy long-lived evidence into the repository/approved evidence store only after checking repository policy and excluding secrets. A URL alone is not a substitute for preserving the payload when long-term retention is required.

## 9. Reproducibility acceptance checklist

A run is **evidence-complete** only when:
- [ ] exact commit, workflow run/attempt and benchmark profile are identified;
- [ ] workload and service versions are recorded;
- [ ] required environment fields are populated or explicitly marked unknown with reasons;
- [ ] cold/warm reset and cache boundaries are stated;
- [ ] transport and protocol readiness are separate;
- [ ] all requested operations reconcile to successes/errors;
- [ ] correctness checks pass before performance interpretation;
- [ ] raw samples or an explicit aggregate-only limitation are retained;
- [ ] artifact and payload hashes are independently verified;
- [ ] run-level comparisons follow §6 without unapproved pooling;
- [ ] conclusions state limits and do not overclaim.

A **reproducible performance comparison** additionally requires enough independent executions in a declared comparable environment class to evaluate run-to-run variation. This specification deliberately sets no arbitrary number or numeric tolerance; both must be approved in a separate analysis plan before a stability gate is introduced.

## 10. Permitted conclusions and non-goals

Permitted now:
- describe what the two exact runs measured;
- state that profile identity and artifact provenance were verified;
- report per-run results and descriptive cross-run deltas;
- state that shared environmental/cache variation is a plausible but unproven explanation;
- identify missing environment metadata as an evidence gap.

Not permitted from current evidence alone:
- declare either engine the winner;
- infer production capacity or numeric SLO compliance;
- treat protocol-specific readiness as a like-for-like comparison;
- claim fully cold cache when host page-cache state is uncontrolled;
- claim production ACL/revocation correctness;
- select or approve the final hybrid design;
- close P07-G04 or P07-G10;
- authorize production DDL, migrations, provisioning or deployment.

The hybrid architecture remains the owner-approved leading hypothesis for the later three-way comparison, not a predetermined outcome.

## 11. Change control

This document specifies evidence and reporting requirements. It does not itself modify the benchmark harness or approved workload profile. Any implementation that adds manifest capture, raw-sample retention, cache controls, new test phases, thresholds, or workload changes must:
1. identify whether it changes measurement semantics or profile;
2. preserve compatibility or version the result schema;
3. include tests for manifest completeness and secret redaction;
4. be reviewed against this specification;
5. receive explicit owner approval if it changes the approved profile or adds resource/operational commitments.

P07-G04 remains OPEN and P07-G10 remains NOT PASSED until their separately defined criteria and evidence are satisfied.
