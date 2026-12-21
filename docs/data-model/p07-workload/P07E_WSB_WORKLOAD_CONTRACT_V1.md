# P-07-E WS-B — Workload Contract v1.0.0

**Contract ID:** `P07E-WSB-WORKLOAD-CONTRACT-1.0`  
**Owner approval:** 2026-12-20 — operation mix approved; lifecycle transitions approved; phase structure approved with durations open  
**Status:** APPROVED CONTRACT — READINESS INPUT; NOT AN EXECUTION AUTHORIZATION  
**Depends on:** P07-B v1.0.0; P07-E-EP v1.0.0; Synthetic Validation Profile v1.0  
**Machine-readable source:** `tests/p07e_readiness/fixtures/workload_contract.json`

## 1. Scope and interpretation

This contract freezes the request operation mix, lifecycle transition rules/distribution and ordered phase semantics for WS-B. It is a synthetic workload definition only. It does not authorize candidate loading, engine-backed testing, integrated campaign start, provisioning, production changes or engine selection.

The contract preserves the approved Synthetic Validation Profile v1.0, seed `20261219`, its 1.46-million-record composition, all approved distributions and Q01–Q18 identity bindings. Revision-007 remains FROZEN / UNCHANGED.

## 2. Request operation mix

The denominator is 100% of logical request operations in the defined workload. **90% are reads and 10% are writes.**

| Operation family | Share | Q cases |
|---|---:|---|
| Search, filters, multilingual discovery | 25% | Q01–Q05, Q11 |
| Entity and content reads | 25% | Q07–Q08 |
| Graph navigation | 15% | Q06, Q12 |
| Evidence and revision reads | 10% | Q09–Q10 |
| Bulk reads | 15% | Q18 |
| Create and edit | 4% | Q13 |
| Publish / unpublish | 2% | Q14 |
| Access change / revoke | 1% | Q15 |
| Tombstone | 1% | Q17 |
| Projection repair / replay | 2% | Q16 |
| **Total** | **100%** | |

The read families sum to 90%; write families sum to 10%. The operation catalogue links to the existing Q01–Q18 cases; it does not redefine their requests, principals, expected IDs or checksums.

## 3. Lifecycle state and transition model

### 3.1 Initial state

The existing approved initial lifecycle distribution remains Active 70%, Retired 20%, Merged 10%. It is not changed by this contract.

### 3.2 Transition event distribution

A separate deterministic lifecycle overlay contains 10,000 transition events:

| Transition | Share of overlay events |
|---|---:|
| Active → Retired | 60% |
| Active → Merged | 20% |
| Retired → Active | 15% |
| Retired → Merged | 5% |
| **Total** | **100%** |

Merged is terminal. Any transition from Merged, or any transition not listed above, is rejected and recorded as invalid; it is never silently coerced.

**Denominator clarification:** the 10,000-event lifecycle overlay is a separate fixture/state-transition validation input. It is not added to the 100% request-mix denominator and does not define a request rate, concurrency level or extra workload volume. Runtime write requests remain governed by the 10% write mix. The overlay validates allowed transitions and deterministic state evolution; it does not rewrite the canonical baseline corpus or its hash.

## 4. Ordered phases

| Phase | Purpose | Fixed parameters |
|---|---|---|
| P0 — Fixture validation | Verify corpus, manifest, checksums and Q01–Q18 bindings | All required validators must pass |
| P1 — Cold start | Capture cold-state initialization/readiness | 5 cold repeats |
| P2 — Warm-up | Prepare and record comparable warm state | Procedure remains to be specified |
| P3 — Sustained | Sustained load | Target concurrency 100 |
| P4 — Burst | Burst load | Target concurrency 500 |
| P5 — Mutation | Exercise writes, lifecycle, authorization and projection changes | Account for commits, propagation and convergence |
| P6 — Recovery | Exercise permitted replay/repair/recovery scenarios | Verify convergence |
| P7 — Warm repeats | Warm-state measurements | 5 warm repeats |
| P8 — Evidence closure | Reconcile results, failures, raw evidence and hashes | No implied acceptance |

Phases execute in the listed order. A phase may start only after its entry gate is met. A correctness, ACL, fixture-integrity or evidence-integrity hard-gate failure stops progression for the affected candidate/path; performance results cannot override a failed hard gate. P5 mutation accounting must reconcile accepted, rejected, retried and failed writes, plus propagation and convergence outcomes.

## 5. Explicitly open parameters

The owner approved the phase structure **with durations open**. The following remain intentionally unspecified and must not be inferred:
- phase durations and hold intervals;
- ramp-up and request-arrival model;
- warm-up procedure and cache-state preparation/verification;
- timeout, retry, cancellation, error-accounting and stop thresholds.

The previously approved concurrency targets (100 sustained / 500 burst) and five cold / five warm repeats are preserved. Their approval does not determine phase duration, throughput, arrival rate or numeric SLO.

## 6. Compatibility and boundaries

The machine-readable contract is checked against:
- Synthetic Validation Profile v1.0, seed 20261219;
- 100,000 entities, 1,000,000 relations, 250,000 revisions, 100,000 search documents and 10,000 actors;
- existing Q01–Q18 catalogue and language coverage en/ru/de;
- candidate comparison set PG-FTS, OS-AUTH and HYBRID.

No engine candidate is selected. No candidate has been loaded or benchmarked by this contract. Revision-007 is unchanged. No production DDL, migrations, IAM/RLS, provisioning or physical-model approval is created. Campaign start remains separately gated and unauthorized.

## 7. Evidence and readiness disposition

WS-B operation mix, lifecycle transition distribution and ordered phase semantics are now owner-approved and structurally validated. **R-08 may move from OPEN to PASS for its defined scope.** R-09 remains PARTIAL because ramp/arrival model, durations and cache procedure remain open. R-10, R-14, R-17 and R-18 remain OPEN. This contract does not close P07-G04 or pass P07-G10.
