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
| Extensions and versions | UNKNOWN — enumerate exact installed extensions and versions |
| Runtime/driver/client versions | UNKNOWN — pin exact versions before execution |
| Schema/index/config revision | UNKNOWN — candidate-specific configuration hash required |
| Topology, replicas, failover | UNKNOWN |
| Connection/pool limits | UNKNOWN |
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
| Plugins and versions | UNKNOWN |
| Runtime/client versions | UNKNOWN |
| Index mappings/analyzers/settings hash | UNKNOWN |
| Nodes, shards, replicas and topology | UNKNOWN |
| Refresh/replication/consistency settings | UNKNOWN |
| PostgreSQL authority source/version | UNKNOWN |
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
| PostgreSQL extensions/client versions | UNKNOWN |
| OpenSearch plugins/analyzers/client versions | UNKNOWN |
| Projection event schema/version | UNKNOWN — must be versioned before adapter test |
| Outbox/change capture mechanism | UNKNOWN — no mechanism selected |
| Event broker/transport | UNKNOWN — do not infer Kafka or another broker |
| Ordering/idempotency/replay implementation | Contract defined in WS-E; implementation UNKNOWN |
| PostgreSQL/OpenSearch topology and resource split | OWNER REQUIRED |
| Authorization/hydration path | Authoritative PostgreSQL policy decision and record hydration — invariant |
| Load receipt/parity | NOT RUN |

## 4. Common disposable environment manifest

| Field | Current declaration | Evidence/status |
|---|---|---|
| Execution boundary | Disposable CI/test only | PINNED by OD-07/OD-08 |
| CI runner family | GitHub-hosted Ubuntu runner | Earlier workflow declaration; exact image revision UNKNOWN |
| Runner OS image/architecture | ubuntu-latest; architecture UNKNOWN | Mutable label; capture actual run metadata |
| Python | 3.13 in current self-test workflows | PINNED for those workflows only; not candidate runtime |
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

The previous Ubuntu/Python/PostgreSQL/OpenSearch declarations are not proof of immutable images, actual hardware or metric comparability.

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
| Connection/pool limits | U | U | U | Report engine connections and client workers separately |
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

The approval does not select PG-FTS, OS-AUTH or HYBRID as the final architecture and does not authorize provisioning, candidate loading, engine-backed tests or campaign start.

The following remain explicitly **OWNER REQUIRED** until the manifests are refined:
- Exact immutable image references and digests for each engine/container.
- PostgreSQL extensions and versions; OpenSearch plugins and versions.
- Runtime, driver and client versions for each candidate.

No values may be inferred or silently defaulted. Exact image digests remain a hard pre-provisioning gate.

## 8. Owner decisions still required

1. Approve candidate topology and connection/pool limits, including the client-connection comparability rule.
2. Approve the common disposable runner class or explicitly accept metric-specific conditional comparability where hardware cannot be equalized.
3. Set numeric CPU, memory, storage, network, wall-clock and spend ceilings.
4. Approve the stop/cleanup policy and whether candidate containers may be run in parallel or must be isolated/sequential.

Silence does not approve a proposal. UNKNOWN remains UNKNOWN. No provisioning or engine-backed tests are authorized by this document.

## 9. Readiness mapping

- R-10: OPEN until all three candidate manifests contain immutable image/source/runtime/configuration/topology pins; approved engine family versions alone do not close this requirement.
- R-16: PARTIAL until the actual disposable environment is captured and comparability is classified per metric.
- R-17: OPEN until numeric owner resource/cost ceilings and stop limits are approved and validated.
- P07-G04 remains OPEN; P07-G10 remains NOT PASSED.
- P07-E campaign remains NOT STARTED; no candidate has been loaded.
