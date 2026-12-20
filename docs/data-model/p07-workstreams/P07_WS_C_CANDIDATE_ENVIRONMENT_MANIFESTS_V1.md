# P-07.5 — WS-C Candidate Configuration & Environment Manifests

**Document ID:** P07-WS-C-MANIFESTS  
**Version:** 1.0.0  
**Status:** READINESS ARTIFACT — OWNER VALUES REQUIRED — NO PROVISIONING  
**Baseline:** P07-E-EP v1.0.0; Synthetic Validation Profile v1.0; WS-B Workload Contract v1.0.0  
**Parent snapshot:** 66226ba32099c252b4ade24fbaad01ebb758a82a

## 1. Purpose and boundary

This document instantiates the WS-C manifest structure already required by the P07-E Readiness Closure Bundle. It does not select an engine, start a candidate service, provision infrastructure, or authorize an engine-backed test.

The candidate set remains PG-FTS, OS-AUTH and HYBRID. Hybrid remains a leading hypothesis only. PostgreSQL is the authoritative record/policy source in all candidates; OpenSearch is a derived search projection wherever present.

Values are classified as PINNED, PROPOSED, UNKNOWN, OWNER REQUIRED or NOT APPLICABLE. UNKNOWN must not be guessed.

## 2. Shared source and parity invariants

| Field | Contract |
|---|---|
| Logical fixture | P07E-SYNTHETIC-VALIDATION-PROFILE-1.0 |
| Generator seed | 20261219 |
| Entities / relations / revisions / search docs / actors | 100,000 / 1,000,000 / 250,000 / 100,000 / 10,000 |
| Logical source identity | Preserve canonical logical corpus hash and record IDs |
| Candidate transformation | Deterministic, versioned and recorded separately from logical source |
| Load receipt | Required per candidate; source hash, transform hash, counts, rejected rows and completion state |
| Reconciliation | Exact logical counts and stable IDs; source-to-projection version linkage; no unexplained mismatch |
| Q01–Q18 | Same logical request and expected-result contract; adapter translation cannot change semantics |
| Revision-007 | FROZEN / UNCHANGED |

A candidate-specific serialization hash is not interchangeable with the common logical source hash. Candidate load receipts and engine parity evidence do not yet exist.

## 3. Candidate manifests

### 3.1 PG-FTS

| Field | Current value / status |
|---|---|
| Candidate ID | PG-FTS — PINNED |
| Architecture | PostgreSQL authoritative records, relations, revisions, policy inputs and full-text search — PINNED |
| Engine family/version | PostgreSQL 17 — OWNER-APPROVED DISPOSABLE SYNTHETIC-VALIDATION BASELINE (2026-12-20); immutable image digest still OWNER REQUIRED |
| Image reference/digest | UNKNOWN — exact immutable image digest required |
| Extensions and versions | No additional PostgreSQL extensions — OWNER-APPROVED; PostgreSQL 17 built-in capabilities only |
| Runtime/driver/client versions | Shared Python 3.13.18 runtime; `psycopg==3.3.10`; `psycopg_pool==3.3.4`; common ARM64 base image and `libpq5` pins in §10 — owner-ratified; mandatory Debian dependency closure metadata verified |
| Schema/index/config revision | UNKNOWN — candidate-specific configuration hash required |
| Topology, replicas, failover | Candidate logical topology recorded in §7.1; physical node/cluster/replica/failover topology remains UNKNOWN / NOT APPROVED |
| Connection/pool limits | Balanced client-side caps recorded in §7.1; actual engine/server limits and observed connections remain UNKNOWN |
| CPU/memory/storage/network allocation | OWNER REQUIRED |
| Secrets | Never store values; record secret reference and redaction proof only |
| Load receipt/parity | NOT RUN |

### 3.2 OS-AUTH

| Field | Current value / status |
|---|---|
| Candidate ID | OS-AUTH — PINNED |
| Architecture | OpenSearch search projection; authoritative authorization and record hydration outside OpenSearch — PINNED |
| Engine family/version | OpenSearch 2.19.1 — OWNER-APPROVED DISPOSABLE SYNTHETIC-VALIDATION BASELINE (2026-12-20); immutable image digest still OWNER REQUIRED |
| Image reference/digest | UNKNOWN — exact immutable image digest required |
| Plugins and versions | No separately installed OpenSearch plugins — OWNER-APPROVED; standard OpenSearch 2.19.1 distribution only |
| Runtime/client versions | Shared Python 3.13.18 runtime; `opensearch-py==3.2.0`; `psycopg==3.3.10`; `psycopg_pool==3.3.4`; common ARM64 base image and `libpq5` pins in §10 — owner-ratified; mandatory Debian dependency closure metadata verified |
| Index mappings/analyzers/settings hash | UNKNOWN |
| Nodes, shards, replicas and topology | Sequential isolated candidate runs approved; physical node/cluster/shard/replica topology remains UNKNOWN / NOT APPROVED |
| Refresh/replication/consistency settings | UNKNOWN |
| PostgreSQL authority source/version | PostgreSQL 17 disposable synthetic-validation baseline; immutable image digest remains OWNER REQUIRED |
| Authorization/hydration adapter revision | UNKNOWN; synthetic-only adapter contract, no production adapter |
| CPU/memory/storage/network allocation | OWNER REQUIRED |
| Secrets | Never store values; record secret reference and redaction proof only |
| Load receipt/parity | NOT RUN |

### 3.3 HYBRID

| Field | Current value / status |
|---|---|
| Candidate ID | HYBRID — PINNED |
| Architecture | PostgreSQL source of truth + OpenSearch derived projection — PINNED |
| PostgreSQL version | PostgreSQL 17 — OWNER-APPROVED DISPOSABLE SYNTHETIC-VALIDATION BASELINE (2026-12-20) |
| OpenSearch version | OpenSearch 2.19.1 — OWNER-APPROVED DISPOSABLE SYNTHETIC-VALIDATION BASELINE (2026-12-20) |
| Both image references/digests | UNKNOWN |
| PostgreSQL extensions/client versions | No additional extensions; psycopg 3.3.10 / psycopg_pool 3.3.4 — OWNER-APPROVED; lock and ARM64 binary install verified in §9 |
| OpenSearch plugins/analyzers/client versions | No additional plugins; opensearch-py 3.2.0 — OWNER-APPROVED; analyzer/mapping configuration remains UNKNOWN; lock and ARM64 binary install verified in §9 |
| Projection event schema/version | UNKNOWN — must be versioned before adapter test |
| Outbox/change capture mechanism | UNKNOWN — no mechanism selected |
| Event broker/transport | UNKNOWN — do not infer Kafka or another broker |
| Ordering/idempotency/replay implementation | Contract defined in WS-E; implementation UNKNOWN |
| PostgreSQL/OpenSearch logical topology and client caps | Approved logical components and Balanced caps in §7.1; physical resource split and node topology remain OWNER REQUIRED / UNKNOWN |
| Authorization/hydration path | Authoritative PostgreSQL policy decision and record hydration — invariant |
| Load receipt/parity | NOT RUN |

## 4. Common disposable environment manifest

| Field | Current declaration | Evidence/status |
|---|---|---|
| Execution boundary | Disposable CI/test only | PINNED by OD-07/OD-08 |
| CI runner family | GitHub-hosted Ubuntu runner | Earlier workflow declaration; exact image revision UNKNOWN |
| Runner OS image/architecture | Future candidate runner image: OWNER REQUIRED; architecture `linux/arm64` approved | Capture exact runner image revision and hardware metadata per run; do not infer from the dependency/audit runner |
| Shared runtime base image | `docker.io/library/python:3.13.18-slim-trixie@sha256:fef1bf0551bb3484ded65b80d46c43ac63aad610c92c162baccf0350554ece72` (`linux/arm64/v8`) | Owner-ratified for disposable synthetic validation; metadata verified; no image layers pulled |
| Runtime OS / Python | Debian 13 Trixie / Python 3.13.18 | Exact official ARM64 base manifest verified; shared across PG-FTS, OS-AUTH and HYBRID |
| PostgreSQL client system library | `libpq5=17.12-0+deb13u1` (`arm64`); package SHA-256 `bd9032e803a1513fa85aea93e9b239cf4ecbebf9ec0f87b5ecd70448f9c1c3bb` | Package metadata and SHA-256 verified; complete mandatory dependency closure pinned to Debian snapshot `20261219T084158Z` in `WS_C_DEBIAN_ARM64_LIBPQ5_DEPENDENCY_CLOSURE_V1.md` |
| Derived runtime image digest | UNKNOWN | Not built; build requires separate authorization |
| PostgreSQL | 17 | OWNER-APPROVED DISPOSABLE SYNTHETIC-VALIDATION BASELINE (2026-12-20); not immutable image pin |
| OpenSearch | 2.19.1 | OWNER-APPROVED DISPOSABLE SYNTHETIC-VALIDATION BASELINE (2026-12-20); not immutable image pin |
| Container runtime/kernel | UNKNOWN | Capture only from actual disposable run |
| CPU model/allocated cores | UNKNOWN | Do not infer from runner class |
| RAM limit/available memory | UNKNOWN | Do not infer |
| Storage type/size/IOPS | UNKNOWN | Do not infer |
| Network path/throughput/latency | UNKNOWN | UNKNOWN until measured and scoped |
| Region/co-tenancy | UNKNOWN | Do not infer |
| Cache preparation/control | OPEN under R-09 | Not part of this manifest's approval |
| Time/cost budget | OWNER REQUIRED | No numeric ceiling approved |
| Credentials/network access | Disposable synthetic only; no production credentials or production network dependency | PINNED boundary |

The previous Ubuntu/Python/PostgreSQL/OpenSearch declarations are not proof of immutable images, actual hardware or metric comparability. The shared runtime base and `libpq5` metadata are recorded in §10; the final derived runtime image is not built.

## 5. Metric-specific comparability matrix

Legend: C = comparable by contract once exact pins are captured; CC = conditionally comparable; NC = not comparable until redesigned; U = unknown.

| Dimension | PG-FTS vs OS-AUTH | PG-FTS vs HYBRID | OS-AUTH vs HYBRID | Required treatment |
|---|---:|---:|---:|---|
| Logical source corpus and expected IDs | C | C | C | Same canonical fixture and hashes |
| Query semantics / Q01–Q18 | CC | CC | CC | Adapter-level known-answer checks first |
| Authorization correctness | CC | CC | CC | Same authoritative policy oracle; measure end-to-end path |
| Engine version/configuration | U | U | U | Immutable candidate manifests required |
| CPU/memory allocation | U | U | U | Owner-approved and observed allocations |
| Storage and network | U | U | U | Capture and classify per metric |
| Connection/pool limits | CC | CC | CC | Balanced client-side caps are owner-approved; actual engine connections and client-boundary comparability require capture |
| Projection freshness | NC/CC | CC | CC | Different architecture; report source-to-visible delay separately |
| Query latency | CC | CC | CC | Same request set and client boundary; explain architectural path |
| Throughput | CC | CC | CC | Same offered-load model and resource envelope |
| Recovery/rebuild duration | NC/CC | CC | CC | Compare only equivalent recovery objectives and data scope |
| Cost | U | U | U | Requires approved accounting boundary and spend data |

No single global comparable label is permitted. Each reported metric must carry its own classification and explanatory note.

## 6. Resource envelope and fail-safe stop contract

No numeric limits are approved yet. The following fields must be owner-set before any candidate provisioning or engine-backed run:

| Resource | Required owner value | Stop behavior |
|---|---|---|
| CPU | Maximum cores or quota per candidate and total | Stop new load; terminate disposable candidate safely |
| Memory | Maximum per process/container and total | Stop before OOM; preserve diagnostics |
| Storage | Capacity and growth ceiling | Stop writes before exhaustion; preserve manifests |
| Network | Egress/ingress or bandwidth ceiling if billable | Stop traffic before limit |
| Wall-clock | Maximum phase and total campaign duration | Cancel run; preserve partial evidence |
| Spend | Maximum absolute budget and accounting unit | Hard stop on ceiling |
| Retry/cleanup | Maximum cleanup interval | Mark incomplete; never claim successful cleanup without evidence |

Stop conditions also include unauthorized network access, production credential discovery, secret leakage, fixture mismatch, data-integrity failure, unexpected external dependency and evidence-write failure. A stop must be fail-safe and preserve the partial run identity/logs without continuing load.

## 7. Owner decisions recorded — 2026-12-20

The owner approved the following disposable-validation engine-version baseline:

| Candidate component | Approved baseline | Scope / limitation |
|---|---|---|
| PostgreSQL | **17** | Disposable synthetic validation only; not an immutable image pin |
| OpenSearch | **2.19.1** | Disposable synthetic validation only; not an immutable image pin |

The owner subsequently approved the WS-C execution topology and Balanced client-connection profile below. These are manifest-level configuration decisions only; they do not authorize provisioning, candidate loading, engine-backed tests or campaign start.

### 7.1 Approved execution topology and Balanced connection profile

**Execution mode:** sequential, isolated candidate runs. PG-FTS, OS-AUTH and HYBRID must not run concurrently against shared candidate infrastructure. Each candidate run uses its own disposable environment and is torn down/isolated before the next candidate is run. This is a sequencing/isolation rule, not authorization to create those environments.

| Candidate | Logical components for a future disposable run | PostgreSQL client pool cap | OpenSearch HTTP client pool cap | Projection workers |
|---|---|---:|---:|---:|
| PG-FTS | PostgreSQL authoritative records, relations, revisions, policy inputs and FTS | **50** | N/A | N/A |
| OS-AUTH | PostgreSQL authoritative policy/record source + OpenSearch derived search projection; authorization and hydration remain outside OpenSearch | **50** | **50** | N/A |
| HYBRID | PostgreSQL source of truth + OpenSearch derived projection; event transport remains unselected | **50** | **50** | **10** |

**Interpretation and guardrails**
- The values are maximum client-side pool/worker caps for the entire candidate run, aggregated across its adapter/client processes; they are not per-replica allowances.
- PostgreSQL 50 means a maximum of 50 pooled client connections from the candidate adapter boundary. It is not a setting for PostgreSQL server max_connections.
- OpenSearch 50 means a maximum of 50 pooled HTTP client connections at the adapter boundary. It is not a claim of 50 simultaneous search executions or an OpenSearch server-side concurrency limit.
- HYBRID's 10 projection workers is a maximum worker concurrency, not an event-broker, queue-depth, throughput or delivery guarantee. Queue bounds, transport, retry policy and replay behavior remain governed by unresolved WS-E implementation decisions.
- The approved 100 sustained / 500 burst workload values remain request-concurrency targets; they are not database connections, HTTP connections or projection-worker counts. Backpressure/queueing and request admission must be measured separately.
- These are configured ceilings for a future comparable test boundary, not empirically optimized values. Actual pool occupancy, wait time, engine-side connections and client/runtime behavior must be captured before drawing performance conclusions.
- No physical node count, cluster layout, replicas, shards, failover, CPU/memory/storage/network allocation, server connection setting, extension/plugin/client version, or event transport is selected by this decision.

The approval does not select PG-FTS, OS-AUTH or HYBRID as the final architecture. It authorizes documentation/configuration of these ceilings only. **Provisioning, candidate loading, engine-backed tests and campaign start remain prohibited unless separately authorized.**

The following remain explicitly **OWNER REQUIRED**:
- Exact immutable image references and digests for each engine/container.
- PostgreSQL extensions and versions; OpenSearch plugins and versions.
- Runtime, driver and client versions for each candidate.
- Physical runner/cluster topology and numeric CPU, memory, storage, network, wall-clock and spend ceilings.
- WS-E event transport and implementation details for HYBRID.

No values may be inferred or silently defaulted. Exact image digests remain a hard pre-provisioning gate.

## 8. Owner decisions still required

1. Approve the common disposable runner class or explicitly accept metric-specific conditional comparability where hardware cannot be equalized.
2. Set numeric CPU, memory, storage, network, wall-clock and spend ceilings.
3. Approve the detailed stop/cleanup policy and evidence-preservation limits.
4. Resolve the remaining image, extension/plugin, runtime/driver/client and physical-topology pins.

The execution mode (sequential isolated runs) and Balanced client-side caps (PostgreSQL 50 / OpenSearch 50 / projection workers 10 where applicable) are now OWNER-APPROVED. Silence does not approve any other proposal. UNKNOWN remains UNKNOWN. No provisioning or engine-backed tests are authorized by this document.

## 9. Readiness mapping

- R-10: OPEN until all three candidate manifests contain immutable image/source/runtime/configuration/topology pins; approved engine family versions alone do not close this requirement.
- R-16: PARTIAL until the actual disposable environment is captured and comparability is classified per metric.
- R-17: OPEN until numeric owner resource/cost ceilings and stop limits are approved and validated.
- P07-G04 remains OPEN; P07-G10 remains NOT PASSED.
- P07-E campaign remains NOT STARTED; no candidate has been loaded.


## WS-C owner decision — common runner architecture — 2026-12-20

The owner approved `linux/arm64` as the mandatory runner architecture for all three candidate runs: PG-FTS, OS-AUTH and HYBRID. This is a shared architecture constraint for future disposable synthetic validation; it does not select physical runner hardware, node/cluster topology, CPU/RAM/storage/network allocations, region/co-tenancy, or a final candidate architecture.

The approval does not authorize provisioning, candidate loading, engine-backed tests, benchmark execution or campaign start. Immutable platform-specific image manifest digests must still be verified for `linux/arm64`; PostgreSQL extensions, OpenSearch plugins, runtime/driver/client versions, and numerical resource/time/spend ceilings remain OWNER REQUIRED. No other previously unknown parameter is approved by this decision.

Readiness remains R-10 OPEN, R-16 PARTIAL and R-17 OPEN. P07-G04 remains OPEN; P07-G10 remains NOT PASSED. Revision-007 remains FROZEN / UNCHANGED.


## WS-C owner decision — immutable platform image digests — 2026-12-20

The owner explicitly approved both exact platform-specific image manifest digests for **disposable synthetic validation only**. These are child-manifest digests for the mandatory `linux/arm64/v8` platform, not multi-platform index digests:

| Component | Immutable image reference | Platform | Approved digest |
|---|---|---|---|
| PostgreSQL 17 | `docker.io/library/postgres:17@sha256:25d7ddff033c235c4b4e88271cbb401ad75d2fc90a9cc5f8a1d65c6421bc7ab7` | `linux/arm64/v8` | `sha256:25d7ddff033c235c4b4e88271cbb401ad75d2fc90a9cc5f8a1d65c6421bc7ab7` |
| OpenSearch 2.19.1 | `docker.io/opensearchproject/opensearch:2.19.1@sha256:a270ae3fadaed7b93ecbc4d1ae6538b51d77ff4528bc3517115583849430fdf4` | `linux/arm64` | `sha256:a270ae3fadaed7b93ecbc4d1ae6538b51d77ff4528bc3517115583849430fdf4` |

PostgreSQL's platform was verified from the owner's Docker Buildx manifest inspection output, which reported `architecture=arm64`, `os=linux`, `variant=v8`. The OpenSearch digest is the previously verified official image's `linux/arm64` child manifest. The approved references are immutable for the selected platform and must be used instead of floating tags in any future disposable synthetic-validation manifest.

**Scope:** these pins apply only to disposable synthetic validation. They do not authorize image pulling as part of provisioning, container creation, candidate loading, engine-backed tests, benchmark execution, or campaign start. No engine has been provisioned or run by this decision.

Still OWNER REQUIRED: PostgreSQL extensions and versions; OpenSearch plugins and versions; runtime, driver and client versions; remaining physical topology and runner details; numeric CPU, memory, storage, network, duration and spend ceilings; and unresolved WS-E retention/evidence decisions. R-10 remains OPEN because complete source/runtime/configuration/topology pins are not yet present. R-16 remains PARTIAL; R-17 remains OPEN. Readiness remains **6 PASS / 7 PARTIAL / 4 OPEN / 3 NOT EVALUABLE**. P07-G04 remains OPEN; P07-G10 remains NOT PASSED. Revision-007 remains FROZEN / UNCHANGED.

No final candidate architecture is selected. No provisioning, candidate loading, engine-backed validation or campaign start is authorized.


## WS-C owner decision — runtime, drivers and extension/plugin scope — 2026-12-20

The owner explicitly approved the following exact profile for **disposable synthetic validation only**:

| Layer | Approved pin / policy | Scope |
|---|---|---|
| Runtime | Python `3.13.18` | Shared application/adapter runtime for PG-FTS, OS-AUTH and HYBRID |
| PostgreSQL driver | `psycopg==3.3.10` | PostgreSQL client adapter |
| PostgreSQL pool | `psycopg_pool==3.3.4` | PostgreSQL client-side pooling |
| OpenSearch client | `opensearch-py==3.2.0` | OpenSearch client adapter |
| PostgreSQL extensions | No additional extensions | Use PostgreSQL 17 built-in capabilities only; no `pg_trgm` or other extension is approved |
| OpenSearch plugins | No additional plugins | Use the selected OpenSearch 2.19.1 distribution as pinned; no separately added plugin is approved |

These are owner-approved direct version pins/policies. The reproducible transitive lock and native ARM64 binary-only installation check have since completed successfully; see §9. Application-level module initialization, libpq availability, connectivity and engine-backed validation remain untested. The lock does not approve additional direct dependencies beyond the listed pins.

This profile applies only to the disposable synthetic-validation candidate environments. It does not authorize pulling images, provisioning or creating containers, installing/running engines, loading candidates, running engine-backed tests, benchmark execution or campaign start. No production runtime, dependency, extension or plugin choice is made by this decision.

The previously approved image pins remain unchanged. Still OWNER REQUIRED: physical runner/topology details; numeric CPU, memory, storage, network, wall-clock and spend ceilings; any additional direct dependencies beyond the exact pins above; and unresolved WS-E retention/replay/backup and evidence-custody decisions. R-10 remains OPEN pending complete source/runtime/configuration/topology evidence; R-16 remains PARTIAL; R-17 remains OPEN. P07-G04 remains OPEN; P07-G10 remains NOT PASSED. Revision-007 remains FROZEN / UNCHANGED. No final candidate architecture is selected.


## WS-C ARM64 dependency lock and binary-wheel verification — 2026-12-20

The owner-approved Python profile now has a reproducible universal dependency lock and a successful native ARM64 binary-install check.

| Item | Verified result |
|---|---|
| Python pin | `3.13.18` in `.python-version` and `pyproject.toml` |
| Direct dependencies | `psycopg==3.3.10`, `psycopg_pool==3.3.4`, `opensearch-py==3.2.0` |
| Resolver | `uv==0.10.0` |
| Lock | `uv.lock`, lock format v1 / revision 3; SHA-256 hashes recorded for resolved distributions |
| Runner used for dependency verification | GitHub-hosted `ubuntu-24.04-arm`; Linux / ARM64 |
| Install verification | `uv sync --locked --no-install-project --no-build` — SUCCESS |
| Direct-version verification | All three installed distribution metadata versions matched the owner-approved pins |
| Source builds | Disabled; the resolved dependency set installed from binary distributions |
| Extensions / plugins | No additional PostgreSQL extensions; no separately installed OpenSearch plugins |

**Evidence:** workflow [50538794527](https://github.com/shubinlabs/human-life-architecture/actions/runs/50538794527), conclusion SUCCESS, run number 1, executed from source commit `51c97d9becdf06fe0c9953ef86edc607a4e159bb`. The generated lock and audit evidence were committed at `8804a1046aa015d162e28f5bdb15b6c27f1a54c4`.

**Files:** `.python-version`, `pyproject.toml`, `uv.lock`, `.github/workflows/p07-wsc-arm64-dependency-lock.yml`, and `docs/data-model/p07-workstreams/WS_C_ARM64_DEPENDENCY_AUDIT.md`.

**Verification boundary:** this proves dependency resolution and successful binary-only installation on the target Python/ARM64 combination. It does not prove application-level module initialization, libpq system-library availability, database/search connectivity, engine behavior, or benchmark performance. No PostgreSQL/OpenSearch images were pulled, no containers or engines were started, and no candidate data was loaded.

Physical topology and numeric CPU/memory/storage/network/time/spend ceilings remain unresolved. R-10 remains OPEN; R-16 PARTIAL; R-17 OPEN. P07-G04 remains OPEN; P07-G10 remains NOT PASSED. Revision-007 remains FROZEN / UNCHANGED. No candidate architecture is selected.


## WS-C ARM64 Python import and libpq smoke check — 2026-12-20

**Result: SUCCESS.** GitHub Actions run [50539148955](https://github.com/shubinlabs/human-life-architecture/actions/runs/50539148955), source commit `f69bb4f610b3e26c37b41d258c10d5e2e56cfaa7`, native `ubuntu-24.04-arm` runner.

Observed on the runner:
- Python `3.13.18`, architecture `aarch64`.
- System `libpq.so.5` resolved at `/lib/aarch64-linux-gnu/libpq.so.5`; `pkg-config --modversion libpq` reported `19.0`; `psycopg.pq.version()` reported `190000`.
- Successful imports: `psycopg`, `psycopg.pq`, `psycopg_pool`, and `opensearchpy.OpenSearch`.
- Installed distributions matched `psycopg==3.3.10`, `psycopg_pool==3.3.4`, and `opensearch-py==3.2.0`.
- No database or search endpoint was contacted; no network/database/search connection was attempted.

**Interpretation and boundary:** the ARM64 GitHub-hosted runner provides a discoverable and loadable system libpq, and all approved Python client modules initialize successfully in this disposable runner context. The observed libpq 19.0 is a runner-provided system-library fact, not an owner-approved libpq pin, not a PostgreSQL server version, and not yet a guarantee that a future candidate image will contain the same library. Candidate runtime image/system-library parity was still unspecified at the time of this earlier smoke check; see §10 for the subsequent pinned base/package audit. No image was pulled; no container or engine was started; no candidate data or benchmark was run.


## 10. WS-C common ARM64 runtime base and libpq parity — technical audit — 2026-12-20

The owner approved the principle of one common pinned ARM64 runtime base for PG-FTS, OS-AUTH and HYBRID. The technical audit selected and verified the following candidate pins, pending owner ratification:

| Layer | Candidate pin | Platform / evidence |
|---|---|---|
| Official Python base | `docker.io/library/python:3.13.18-slim-trixie@sha256:fef1bf0551bb3484ded65b80d46c43ac63aad610c92c162baccf0350554ece72` | `linux/arm64/v8`; immutable child manifest verified |
| OCI index | `sha256:608ead88b4be5e5f73e861b3fc7cc07076c9565a907051140a252e4d7be36534` | Raw index digest verified |
| OS | Debian 13 (Trixie) | Official Python image family |
| Python | `3.13.18` | Matches approved shared runtime |
| PostgreSQL client library | `libpq5=17.12-0+deb13u1` | Debian Trixie, ARM64 |
| Package SHA-256 | `bd9032e803a1513fa85aea93e9b239cf4ecbebf9ec0f87b5ecd70448f9c1c3bb` | Downloaded package bytes verified; package not installed |

**Verification:** metadata-only workflow [50540014455](https://github.com/shubinlabs/human-life-architecture/actions/runs/50540014455), source commit `989334aca37c3ecc731e96627faa441f4cce982a`. It resolved the OCI index, verified the ARM64 child manifest by registry and local SHA-256, checked the OCI config platform, and downloaded/hashed/inspected the Debian package without installing it. Detailed record: `docs/data-model/p07-workstreams/WS_C_ARM64_RUNTIME_PARITY_AUDIT.md`.

The observed runner-provided libpq 19.0 is superseded as a candidate-runtime assumption; it remains only historical runner evidence. The selected candidate package is libpq 17.12 from Debian Trixie.

**Open before derived runtime image creation:** pin a Debian snapshot timestamp and full transitive OS package closure; define the final image recipe and non-root/runtime hardening; owner-ratify the base child digest and libpq package pin. The final derived runtime image digest is UNKNOWN because no image was built. The audit did not pull image layers, install packages, create containers or start engines.

The common base applies identically to PG-FTS, OS-AUTH and HYBRID. It does not select a final candidate architecture or authorize provisioning, candidate loading, engine-backed validation or campaign start.


## 11. Proposed runner, container and network topology — OWNER REVIEW REQUIRED

**Status:** PROPOSED ONLY. This section translates the already approved sequential/isolation principle into a concrete disposable topology for owner review. It does not select physical hardware or authorize provisioning.

### 11.1 Runner proposal

- One ephemeral GitHub-hosted `ubuntu-24.04-arm` runner job for the complete sequential PG-FTS → OS-AUTH → HYBRID comparison.
- Use the same runner instance for all three candidates to reduce host-level hardware variance.
- Run candidates strictly one at a time. Do not use a parallel matrix or shared live candidate services.
- Capture actual runner image version, Ubuntu build, kernel, Docker Engine version, CPU model/core allocation, memory, storage, region and relevant network metadata for every campaign.
- The runner class is a proposal, not an approved physical hardware selection. GitHub-hosted hardware/resource variability remains a comparability risk until measured.

### 11.2 Candidate-local container topology

| Candidate | Disposable containers/processes | Candidate-local storage/network |
|---|---|---|
| PG-FTS | Shared adapter runtime + PostgreSQL 17 | Dedicated project namespace, private network and PostgreSQL volume |
| OS-AUTH | Shared adapter runtime + PostgreSQL 17 authority + OpenSearch 2.19.1 projection | Separate dedicated project namespace, private network and volumes |
| HYBRID | Shared adapter runtime (adapter + up to 10 approved projection workers) + PostgreSQL 17 + OpenSearch 2.19.1 | Separate dedicated project namespace, private network and volumes; event transport remains unselected |

The same immutable runtime base candidate is used for all three. Engine images retain their separately owner-approved ARM64 child-manifest pins. No broker or extra engine is inferred for HYBRID.

### 11.3 Network and isolation boundaries

- One private Docker network per candidate; never reuse a network across candidate runs.
- Do not publish database/search ports to public interfaces. Prefer no host-published ports; the adapter runtime reaches services by private service DNS on its candidate network.
- Candidate containers receive no general internet egress during measurement. Runner-host egress, when separately authorized, is limited to the registries/package sources needed for setup and the approved GitHub evidence-upload path.
- No production endpoints, production credentials or production network dependencies.
- Dedicated candidate volumes only. After each run, tear down that candidate's containers, network and volumes, then verify the namespace is empty before starting the next candidate.
- On integrity, isolation, secret, unexpected-egress or evidence-write failure: stop the sequence, preserve run identity/logs and do not advance to the next candidate.

### 11.4 Comparability and unresolved controls

Using one ephemeral runner for the sequence reduces between-host variance but does not itself guarantee identical cache state, CPU availability, noisy-neighbor conditions, storage performance or network behavior. R-09 cache preparation/control remains OPEN. Capture actual resource observations and classify each metric; do not infer limits from the runner label.

Still OWNER REQUIRED: acceptance of the runner class and single-runner sequence; exact Docker Engine/runtime/kernel pin policy; network egress allowlist and evidence-upload boundary; cache protocol; physical resource ceilings; wall-clock and spend ceilings. Node/cluster/shard/replica/failover choices remain separate and unresolved.

No provisioning, image-layer pull, container creation, candidate loading, engine-backed test, benchmark execution or campaign start is authorized by this proposal.


## 12. WS-C owner decision — common ARM64 runtime pins — 2026-12-20

The owner explicitly ratified the exact common runtime inputs for **disposable synthetic validation only**:

| Layer | Ratified pin | Scope |
|---|---|---|
| Python base | `docker.io/library/python:3.13.18-slim-trixie@sha256:fef1bf0551bb3484ded65b80d46c43ac63aad610c92c162baccf0350554ece72` | `linux/arm64/v8`; common base for PG-FTS, OS-AUTH and HYBRID |
| PostgreSQL client system library | `libpq5=17.12-0+deb13u1`, ARM64; SHA-256 `bd9032e803a1513fa85aea93e9b239cf4ecbebf9ec0f87b5ecd70448f9c1c3bb` | Debian Trixie package; exact package bytes/metadata previously verified |

This ratification supersedes the earlier pending-owner-ratification status for these two pins only. The OCI index digest remains `sha256:608ead88b4be5e5f73e861b3fc7cc07076c9565a907051140a252e4d7be36534`.

Still unresolved: Debian snapshot timestamp and complete transitive OS package closure; derived runtime recipe/hardening and final image digest; runner/container/network topology; cache protocol; physical topology; numeric CPU/memory/storage/network, wall-clock and spend ceilings.

No image pull/build, package installation, provisioning, container/engine start, candidate loading or benchmark execution is authorized by this ratification. Revision-007 remains FROZEN / UNCHANGED.


## 13. WS-C Debian ARM64 system dependency closure — verified — 2026-12-20

The common ARM64 runtime base and exact `libpq5` pin are owner-ratified for disposable synthetic validation only. The complete mandatory binary dependency closure has been resolved against the signed Debian snapshot `20261219T084158Z` (Trixie + Trixie Security, main).

- 18 ARM64 packages including `libpq5`; 7,740,800 bytes aggregate package archive size from metadata.
- Exact package versions, filenames, sizes and SHA-256 values: `WS_C_DEBIAN_ARM64_LIBPQ5_DEPENDENCY_CLOSURE_V1.md`.
- APT resolver ran with an empty installed-package status and `--no-install-recommends`; optional recommendations are separate.
- Audit run [50574899857](https://github.com/shubinlabs/human-life-architecture/actions/runs/50574899857) SUCCESS; source commit `5963846a94c2582c0d029123b5b4863cf60d3989`.

The actual incremental package delta against the Python base image remains UNKNOWN until the base image package inventory is inspected in a separately authorized build/inspection. No package payloads were downloaded or installed, no image pulled/built, and no provisioning or engine-backed validation occurred or is authorized.


## Common ARM64 Python runtime — system CA trust store decision (2026-12-20)

**Owner-approved:** Variant B, include Debian `ca-certificates=20250419+deb13u1` from the fixed Debian snapshot `20261219T084158Z`. The metadata-verified empty-status reference closure with the CA package is 21 packages / 9,511,444 bytes. The three-package delta over the no-CA reference is 1,770,644 bytes; exact versions, sizes and hashes are recorded in `WS_C_DEBIAN_ARM64_CA_CERTIFICATES_OPTIONAL_CLOSURE_V1.md`.

The actual incremental delta relative to the pinned Python base remains UNKNOWN until base package inventory is available. This owner decision does not authorize image pull/build, package download/install, provisioning or container/engine execution.


## Common ARM64 Python runtime — owner-approved UID/GID (2026-12-20)

**Owner-approved:** UID/GID `10001:10001` for the shared Python runtime used by PG-FTS, OS-AUTH and HYBRID. This is the approved non-root runtime identity; it does not imply approval of other proposed container-hardening settings.

No image pull/build, package download/install, provisioning, container/engine startup, candidate load, endpoint test or benchmark is authorized. Image build/install is explicitly NOT AUTHORIZED. Revision-007 remains FROZEN / UNCHANGED.


## Common ARM64 runtime — owner-approved container hardening baseline (2026-12-20)

**Owner-approved baseline for PG-FTS, OS-AUTH and HYBRID disposable synthetic-validation candidates:** read-only root filesystem; all Linux capabilities dropped; `no-new-privileges` enabled; secrets mounted read-only; private candidate network with no public DB/search ports; and no general internet egress during measurement windows.

This is approval of the stated configuration baseline only. It does not authorize provisioning, image pull/build, package download/install, container creation or startup, engine startup, candidate loading, endpoint tests or benchmarks. Image build/install remains explicitly NOT AUTHORIZED. No provisioning or container launch is authorized. Revision-007 remains FROZEN / UNCHANGED.
