# P07-E — Owner Approval and Workstream Closure Record

**Record ID:** P07-E-OD-WSC  
**Version:** 1.0.0  
**Date:** 2026-12-19  
**Branch:** `stage-03/p07-integrated-closure-2026-12-19-v2`  
**Governing profile:** P07-E-EP v1.0.0  
**Campaign:** NOT STARTED — separate start authorization still required

## 1. Owner approval record

The owner explicitly approved the complete consolidated decision batch OD-01–OD-08 with the response **“Утверждаю.”** This record captures that approval against the exact OD-01–OD-08 definitions in [P07-E Readiness Closure Bundle v1.0.0](./P07_E_READINESS_CLOSURE_BUNDLE_v1.0.0.md).

| Decision | Recorded approval and permitted scope |
|---|---|
| OD-01 | Reuse the already-approved synthetic baseline: 100,000 entities; 1,000,000 relations; 250,000 revisions; 100,000 search documents; 10,000 synthetic actors; seed 20261219. Deterministic documentary fixture/parity validation is permitted. Undocumented distributions remain UNKNOWN/TBD. |
| OD-02 | Create the concrete Q01–Q18 known-answer catalogue and synthetic request/lifecycle mix, preserving P07-B semantics and leaving revision-007 unchanged. |
| OD-03 | Define phase semantics for the already-approved intended shape of 100 sustained / 500 burst and five cold/five warm repeats. Definition work only; actual execution remains reserved. |
| OD-04 | Prepare disposable-only candidate configuration and synthetic authorization contracts. Production IAM/RLS and production adapters remain prohibited. |
| OD-05 | Accept NOT EVALUABLE for W_public absent an owner-approved numeric target, and NOT EVALUABLE for relevance absent adjudicated labels/method. Security freshness, revocation and zero-leak hard gates remain mandatory. |
| OD-06 | Prepare synthetic-only recovery/replay/rebuild and evidence-custody contracts. RPO, RTO, availability and durability are NOT EVALUABLE absent numeric owner targets. |
| OD-07 | Implement and run deterministic known-answer self-tests on synthetic fixtures only. No engine-backed benchmark, candidate service, production integration or provisioning. |
| OD-08 | Prepare a common disposable-environment/resource-stop manifest. Pin only observable facts; hardware/cost values not evidenced remain UNKNOWN. No provisioning. |

This approval authorizes readiness-closure work within the boundaries above. It does **not** authorize the P07-E campaign, expanded benchmark, candidate provisioning/deployment, production DDL/schema/ORM/migrations, production IAM/RLS, final engine selection, or PR #42 merge.

## 2. Normative inputs rechecked

- P07-A/B/C/D/E v1.0.0 and P07-E-EP v1.0.0 remain the governing source set.
- P07-B Q01–Q18 are workload families; concrete request payloads and expected-result assertions must be explicitly frozen in the closure artefact.
- Existing synthetic growth corpus: 100k/1m/250k/100k/10k, seed 20261219, logical JSONL SHA-256 `ec74df05b47bf1f2f3b68412dfcfeb32ca857f69ba2786d2247ec3afd7c72461`.
- Existing bounded ACL evidence: run 50426314265, 22/22 assertions; it is not the full P07-E ACL matrix.
- The owner subsequently approved Synthetic Validation Profile v1.0 on 2026-12-20, including graph variant B and all proposed distributions. The exact profile and realized distributions are recorded in `P07E_SYNTHETIC_VALIDATION_PROFILE_V1.md`; Q01–Q18 expected-ID and case checksums are now explicit. Candidate-specific transformations/load receipts and engine parity are still absent.

## 3. Workstream execution record

| Workstream | Work completed in this record | Evidence-backed disposition | Remaining closure condition |
|---|---|---|---|
| WS-A — Fixture/generator/parity (R-05/R-06) | Added the owner-approved Synthetic Validation Profile v1.0, full deterministic streaming generator, exact distribution checks, realized-distribution manifest and successful 1.46m-record CI artifact (run 50530115978). | R-05/R-06: PARTIAL | Candidate-specific transformations, three candidate load receipts, source/projection watermark reconciliation and actual parity remain absent; no engine was loaded. |
| WS-B — Q01–Q18/workload (R-07/R-08) | Added stable `expected_corpus_ids` for every logical Q01–Q18 expected ID; validator scanned the full 1.46m-record corpus and confirmed all 22 unique bindings in run 50531589317. | R-07: PARTIAL; R-08: OPEN | Identity binding is complete, but candidate query semantics/execution, request/read-write mix, lifecycle transitions and phase schedule remain unfrozen. The bindings are corpus anchors, not search relevance labels or candidate results. |
| WS-C — Candidates/environment/resources (R-10/R-16/R-17) | Fixed candidate IDs and authority boundaries; approved immutable engine image pins and Python runtime/client profile; generated reproducible dependency lock and passed native ARM64 binary-only installation check. | OPEN / PARTIAL | Physical topology, complete environment comparability and numeric owner resource ceilings remain unresolved. Application-level module initialization/libpq checks and engine tests have not run. No provisioning is allowed. |
| WS-D — Synthetic ACL/freshness/relevance (R-11/R-12/R-13) | Added synthetic public/restricted/closed principals/resources, ACL-01–10 and REV-01–06 known-answer cases, deny-by-default oracle and post-commit zero-leak contract assertions. | R-11: PARTIAL; R-12/R-13: NOT EVALUABLE (owner-approved) | Matrix is a bounded synthetic contract, not a production policy-owner approval or full P07-E ACL/graph/facet/race suite. No production IAM/RLS. |
| WS-E — Recovery/operations/evidence (R-14/R-15/R-18) | Recorded OD-06 dispositions: RPO/RTO/availability/durability NOT EVALUABLE; defined the recovery/evidence contract fields required. | R-15: NOT EVALUABLE (owner-approved); R-14/R-18: OPEN | Concrete replay/rebuild/reconciliation contract and durable evidence location/retention/export policy remain unresolved. |
| WS-F — Disposable harness/self-test (R-19) | Added fixture validator, machine-readable query/ACL fixtures and expanded standard-library self-tests; first expanded workflow run completed SUCCESS on commit e560198bb377de1f3fad3785a06efa6e00dd31d8. | PARTIAL | Validator-inclusive workflow run 50527451342 completed SUCCESS on commit d4501f60a0313f5a9d53940eb3ac47b3184f3f01; full 65-test matrix, durable evidence export and engine adapters remain out of scope/not authorized. |

## 4. Phase-definition constraints (OD-03)

The approved intended shape remains 100 sustained workers, 500 burst workers, five cold and five warm repeats. The following are mandatory explicit fields in the phase manifest and must not be guessed: ramp/arrival model, hold duration, phase transition, warm-up, cold-cache reset and verification, repeat-to-candidate mapping, timeout/retry policy, cancellation and dropped-work accounting. Until those values are approved and pinned, R-09 remains PARTIAL and no phase is executed.

## 5. Environment and resource stop policy (OD-08)

- Use a disposable CI/test environment only; no production credentials, data, services or network dependencies.
- Record runner image/OS/architecture, runtime and dependency versions only when observable from the actual run.
- Unknown CPU model, memory ceiling, storage throughput, network characteristics, region, co-tenancy and spend remain UNKNOWN; do not substitute generic GitHub-hosted runner assumptions for observed facts.
- The self-test must be bounded by an explicit wall-clock timeout and terminate on malformed input, fixture mismatch, secret leakage or unexpected external access.
- No candidate services are started and no infrastructure is provisioned by this closure record.

## 6. Current readiness disposition

Owner-approved NOT EVALUABLE dispositions are recorded only for R-12, R-13 and R-15. They are **not PASS** and do not waive any security/correctness gate. R-05/R-06/R-07/R-09/R-11/R-16/R-19 remain PARTIAL. R-08/R-10/R-14/R-17/R-18 remain OPEN. R-07 remains PARTIAL because stable corpus identity bindings are verified, but candidate query semantics and execution are not.

## 7. Protected boundaries

- Revision-007: FROZEN / UNCHANGED.
- P07-E expanded campaign: NOT STARTED; campaign ID and run IDs unassigned.
- No engine-backed candidate test, load, concurrency, cold/warm measurement or performance comparison.
- No candidate provisioning/deployment.
- No production DDL/schema/ORM/migrations or production IAM/RLS/adapters.
- No final engine selection.
- PR #42 remains Open/Draft/Unmerged unless separately authorized.
- P07-G04 remains OPEN; P07-G10 remains NOT PASSED; P-07 closure remains incomplete.

## 8. Next action

Next: freeze the separate WS-B workload contract—request/read-write mix, lifecycle transition rates and phase schedule—without changing the approved corpus scale or invoking candidate engines. Keep candidate loading, engine-backed parity and campaign execution out of scope until separately authorized.


## 9. Synthetic self-test result — 2026-12-19

- Test source: `tests/p07e_readiness/test_contract.py`; workflow: `.github/workflows/p07e-readiness-selftest.yml`.
- GitHub Actions run: [50527039426](https://github.com/shubinlabs/human-life-architecture/actions/runs/50527039426), exact head `7f9c78b108331208b4df7baf6508d2e93a5e271d`.
- Result: **SUCCESS**. Job `synthetic-contract` completed successfully; the `Run synthetic-only contract tests` step succeeded. Seven unittest cases are present in the suite.
- Scope: synthetic metadata/contract smoke tests only (approved baseline constants, candidate IDs, canonical hash, idempotency/order, outcome semantics and owner-approved NOT EVALUABLE boundaries). This does not establish full Q01–Q18 coverage, three-candidate fixture parity, complete ACL matrix, recovery correctness, engine-backed behavior or full P07-E harness readiness.
- Accordingly R-19 remains OPEN pending the complete bounded harness/evidence contract; no readiness item is promoted to PASS by this smoke test alone.


## 9. WS-A/WS-B/WS-D implementation delta — 2026-12-20

Added the following bounded synthetic-only artifacts:
- `tests/p07e_readiness/fixtures/fixture_manifest.json` — approved baseline metadata plus a small sample graph; full-corpus distributions remain UNKNOWN and candidate load receipts are absent.
- `tests/p07e_readiness/fixtures/query_catalog.json` — concrete Q01–Q18 synthetic request/expected-ID catalogue, with en/ru/de language tags and principal references.
- `tests/p07e_readiness/fixtures/acl_matrix.json` — public/restricted/closed synthetic resources, five principals, ACL-01–10 and REV-01–06 cases, plus the zero-post-commit disclosure invariant.
- `tests/p07e_readiness/validate_contract.py` — standalone fixture/query/ACL structural validator; explicitly reports engine-backed parity as NOT EVALUABLE without candidate receipts.
- `tests/p07e_readiness/test_contract.py` — expanded deterministic tests for fixture integrity, Q01–Q18 completeness, ACL/revocation oracle, fail-closed behavior, logical parity receipt validation, idempotency and outcome semantics.
- `.github/workflows/p07e-readiness-selftest.yml` now runs the validator before unittest discovery.

A prior expanded suite run 50527425876 succeeded on test-code commit `e560198bb377de1f3fad3785a06efa6e00dd31d8`. The final run including the validator was queued as run 50527439168 on head `76ffad4b1b0bf206a891059026cdd147e611059a` at last check; its terminal result must be verified before treating the complete validator+test workflow as successful. No candidate engine or benchmark was contacted.


### CI evidence update — 2026-12-20

P07-E readiness workflow run `50527451342` completed SUCCESS on `d4501f60a0313f5a9d53940eb3ac47b3184f3f01`. The fixture validator and synthetic unittest steps both passed. The subsequent Package 2 workflow run `50527493739` also completed SUCCESS on `02eae0985e396f2d8c86c43dba1d8af755320d50`. These are branch-level checks, not full CI-green evidence for PR #42; Mermaid validation status must be checked separately. R-19 remains PARTIAL.


## 10. Owner-approved Synthetic Validation Profile v1.0 — 2026-12-20

The owner approved graph variant B and all other proposed distributions. The full generator and CI execution are now implemented:
- Profile: `P07E-SYNTHETIC-VALIDATION-PROFILE-1.0`; seed 20261219.
- Workflow run [50530115978](https://github.com/shubinlabs/human-life-architecture/actions/runs/50530115978) completed SUCCESS on exact head `6b0c36aeda982f4b0daaf0de8700818c5d1df65f`.
- 1,460,000 records; logical JSONL SHA-256 `5f038954f35ce5ad88a6230ae6edd4377d57df663a4ea7d482653dca4a7875a5`.
- Artifact `hla-p07e-synthetic-validation-profile-v1`, ID 17325924502, digest `sha256:25d6fe32116c21987f6899e0ea798d2d4f0329cce0857fa8bb1c721ea6df9796`.
- Exact Graph B, revision, alias, text-length, locale, lifecycle, relation-type, publication, visibility, freshness and source-kind distributions were checked against the approved profile and reported in the machine manifest.
- Q01–Q18 ID-list and case-descriptor SHA-256 values are now validated by `validate_contract.py` and the unit suite.

Disposition remains bounded: R-05/R-06 PARTIAL because no candidate-specific load receipts or actual three-candidate parity exist; R-07 PARTIAL because known-answer groups are not yet bound to full-corpus generated IDs/engine query execution; R-08 OPEN because operation mix, lifecycle transitions and phase semantics are not frozen. No candidate engine, expanded benchmark, production adapter, provisioning, production DDL/migrations or revision-007 change occurred.


## 11. P-07.5 Q01–Q18 full-corpus identity binding — 2026-12-20

The next controlled WS-B task was implemented without expanding benchmark scope:
- `query_catalog.json` preserves all original Q01–Q18 logical expected IDs and adds positional `expected_corpus_ids` stable record anchors.
- `validate_corpus_bindings.py` scans the generated JSONL.GZ stream, verifies every binding exists exactly once in the expected dataset namespace, and emits a machine-readable report.
- `validate_contract.py` and `test_contract.py` check mapping cardinality, namespace format, stable one-to-one mapping and consistency across repeated logical IDs.
- Package workflow now runs the full-corpus binding validator and uploads the binding report with the corpus and manifest.

Evidence:
- [Run 50531589317](https://github.com/shubinlabs/human-life-architecture/actions/runs/50531589317) SUCCESS on exact head `73c5a434bfb89a2a3c90580f14f6063e4f10c9ee`.
- 1,460,000 records scanned; all 18 cases; 22 unique logical IDs; 22 unique corpus IDs found exactly once.
- Canonical logical-to-corpus map SHA-256: `6010ef3b0b61e7d3ed58c43d739e5b5e522030a47e29a23d9cee8ef17450b244`.
- Artifact ID `17326838451`, digest `sha256:1175f9a05121e8252982bb15b12b7374b440f02703c487a96c1d131d1a65b9df`.

This closes the identity-binding subtask only. It does not turn the anchors into engine search results or relevance labels. R-07 remains PARTIAL; R-08 remains OPEN. No candidate engine, performance run, expanded campaign, production integration or Revision-007 change occurred.


## 12. WS-B Workload Contract v1.0.0 — owner approval and implementation — 2026-12-20

The owner explicitly approved the proposed request mix, lifecycle transitions and phase structure with durations left open.

- Read/write operation mix: 90% reads / 10% writes. Operation-family shares are recorded in the machine-readable contract and total exactly 100%.
- Initial lifecycle state distribution remains the previously approved Active 70% / Retired 20% / Merged 10%.
- A separate deterministic 10,000-event lifecycle overlay is fixed at Active→Retired 60%, Active→Merged 20%, Retired→Active 15%, Retired→Merged 5%. Merged is terminal. The overlay is a fixture/state-transition validation input, not an additional request stream or part of the request-mix denominator.
- Ordered phases P0–P8 are approved. Existing targets remain 100 sustained / 500 burst and five cold / five warm repeats. Phase durations, ramp/arrival model, hold intervals and cache preparation/verification remain explicitly OPEN.
- Normative document: `docs/data-model/p07-workload/P07E_WSB_WORKLOAD_CONTRACT_V1.md`.
- Machine-readable contract: `tests/p07e_readiness/fixtures/workload_contract.json`.
- Structural validator and unit tests now cover operation-share totals, lifecycle transition totals and terminal state, phase order, target/repeat preservation, open durations and Revision-007 freeze.

R-08 moves OPEN→PASS for the defined mix/lifecycle/phase-semantics scope. R-09 remains PARTIAL; WS-C and WS-E remain to be completed. Current readiness is 6 PASS / 6 PARTIAL / 5 OPEN / 3 NOT EVALUABLE. P07-G04 remains OPEN; P07-G10 remains NOT PASSED. No candidate loading, engine-backed run, campaign start, provisioning, production DDL/migrations/IAM/RLS, engine selection, Revision-007 change or PR #42 merge is authorized.


## 13. WS-C / WS-E documentary implementation — 2026-12-20

Added three versioned artifacts under docs/data-model/p07-workstreams/:

- P07_WS_C_CANDIDATE_ENVIRONMENT_MANIFESTS_V1.md — three candidate configuration manifests, common disposable environment manifest, metric-specific comparability matrix and resource/stop envelope.
- P07_WS_E_RECOVERY_RETENTION_CONTRACT_V1.md — candidate-neutral source-vs-projection recovery contract, event identity/order/idempotency, replay, poison-event quarantine, gap detection, rebuild/reconciliation, backup/restore and cutover evidence.
- P07_WS_E_EVIDENCE_CUSTODY_POLICY_V1.md — immutable evidence identity, provenance/integrity, access roles, redaction, retention/export/expiry controls and machine-readable evidence index.

### Disposition
- WS-C: documentary manifests are present; R-10 OPEN, R-16 PARTIAL, R-17 OPEN.
- WS-E: recovery contract moves R-14 OPEN → PARTIAL; R-15 remains owner-approved NOT EVALUABLE; R-18 remains OPEN.
- Current readiness: 6 PASS / 7 PARTIAL / 4 OPEN / 3 NOT EVALUABLE.
- Owner decisions still required: exact candidate versions and image digests; extension/plugin/client versions; topology and connection limits; runner comparability; numeric resource/cost ceilings; replay/event/quarantine and backup/restore retention; evidence location, access, retention and export/restore policy.
- The PostgreSQL 17 and OpenSearch 2.19.1 declarations are proposals only, not pinned execution versions.
- No candidate provisioning/loading, engine-backed run, production backup/restore, broker, index rebuild, production DDL/migrations/IAM/RLS, engine selection or campaign start occurred. Revision-007 remains frozen. P07-G04 OPEN; P07-G10 NOT PASSED.

## 14. WS-C engine-version baseline — owner decision — 2026-12-20

The owner approved PostgreSQL **17** and OpenSearch **2.19.1** as the baseline versions for disposable synthetic validation only.

The earlier PROPOSED version status is superseded. The approval does not pin immutable images, select a final candidate architecture, or authorize provisioning, candidate loading, engine-backed tests or campaign start.

The following remain OWNER REQUIRED:
- Exact immutable image references/digests.
- PostgreSQL extensions and versions.
- OpenSearch plugins and versions.
- Runtime, driver and client versions for each candidate.

R-10 remains OPEN pending complete image/source/runtime/configuration/topology pins. Readiness remains **6 PASS / 7 PARTIAL / 4 OPEN / 3 NOT EVALUABLE**. P07-G04 remains OPEN; P07-G10 remains NOT PASSED. Revision-007 remains FROZEN / UNCHANGED.


## 15. WS-C owner decision — sequential isolation and Balanced connection profile — 2026-12-20

The owner approved sequential, isolated candidate runs and the Balanced client-side caps:

| Candidate | PostgreSQL client pool | OpenSearch HTTP client pool | Projection workers |
|---|---:|---:|---:|
| PG-FTS | 50 | N/A | N/A |
| OS-AUTH | 50 | 50 | N/A |
| HYBRID | 50 | 50 | 10 |

The three candidates must not run concurrently against shared candidate infrastructure. Pool/worker values are aggregate ceilings across adapter/client processes for each candidate run. PostgreSQL 50 is not server max_connections; OpenSearch HTTP 50 is not search-execution concurrency; projection workers 10 is not a queue-depth or delivery guarantee. The approved 100 sustained / 500 burst values remain request-concurrency targets and are distinct from connection and worker caps.

This closes the owner-decision subtask for WS-C execution sequencing and client-side caps only. It does not pin physical topology, server settings, images, extensions/plugins, runtime/driver/client versions or resource ceilings. The decision is documentary and does not authorize provisioning, candidate loading, engine-backed tests, benchmark execution or campaign start.

R-10 remains OPEN; R-16 remains PARTIAL; R-17 remains OPEN. Readiness remains **6 PASS / 7 PARTIAL / 4 OPEN / 3 NOT EVALUABLE**. P07-G04 remains OPEN; P07-G10 remains NOT PASSED. Revision-007 remains FROZEN / UNCHANGED.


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

These are owner-approved direct version pins/policies. The reproducible transitive lock and native ARM64 binary-only installation check have since completed successfully; see the WS-C ARM64 dependency verification record below. Application-level module initialization, libpq availability, connectivity and engine-backed validation remain untested. The lock does not approve additional direct dependencies beyond the listed pins.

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

**Interpretation and boundary:** the ARM64 GitHub-hosted runner provides a discoverable and loadable system libpq, and all approved Python client modules initialize successfully in this disposable runner context. The observed libpq 19.0 is a runner-provided system-library fact, not an owner-approved libpq pin, not a PostgreSQL server version, and not yet a guarantee that a future candidate image will contain the same library. Candidate runtime image/system-library parity remains to be specified. No image was pulled; no container or engine was started; no candidate data or benchmark was run.


## WS-C common ARM64 adapter runtime base — verification record — 2026-12-20

**Owner decision:** the principle of one common pinned ARM64 runtime base for PG-FTS, OS-AUTH and HYBRID is approved. Exact technical pins below are selected and verified, pending owner ratification.

- Python base: `docker.io/library/python:3.13.18-slim-trixie@sha256:fef1bf0551bb3484ded65b80d46c43ac63aad610c92c162baccf0350554ece72`.
- Platform: `linux/arm64/v8`; OCI index digest `sha256:608ead88b4be5e5f73e861b3fc7cc07076c9565a907051140a252e4d7be36534`.
- Base OS / Python: Debian 13 Trixie / Python `3.13.18`.
- PostgreSQL client system library: Debian `libpq5=17.12-0+deb13u1`, architecture `arm64`.
- Debian package SHA-256: `bd9032e803a1513fa85aea93e9b239cf4ecbebf9ec0f87b5ecd70448f9c1c3bb`.

**Verification:** [GitHub Actions run 50540014455](https://github.com/shubinlabs/human-life-architecture/actions/runs/50540014455), source commit `989334aca37c3ecc731e96627faa441f4cce982a`, SUCCESS. Raw OCI index and child-manifest digests were checked; platform and Python config were checked; Debian package bytes and metadata were checked without installation. Full record: `docs/data-model/p07-workstreams/WS_C_ARM64_RUNTIME_PARITY_AUDIT.md`.

**Closure disposition:** the shared base and libpq package candidate are technically pinned, but runtime parity is not fully closed. The Debian snapshot and transitive OS package closure remain unresolved; the derived runtime image has not been built and its digest is UNKNOWN; owner ratification of the exact base/package pins is pending.

No image layers were pulled, no derived image built, no package installed, no containers or engines started, no candidate data loaded, and no benchmark/campaign run. No provisioning or engine-backed validation is authorized. Revision-007 remains FROZEN / UNCHANGED.


## WS-C runner/container topology — documentary proposal — 2026-12-20

The manifest now contains an owner-reviewable proposal (§11): one ephemeral `ubuntu-24.04-arm` runner for the sequential candidate sequence; candidate-local adapter/engine containers; unique private networks and volumes; no public service ports, production endpoints/credentials or general service-container egress during measurement; verified teardown before the next candidate; and capture of actual runner/hardware/runtime/network metadata.

**Disposition:** proposal only; not owner-approved. The runner class, Docker Engine/runtime pin policy, egress boundary, cache protocol, physical resource ceilings and operational limits remain OWNER REQUIRED. The proposal does not authorize image pulls, image builds, provisioning, container creation, candidate loading, engine-backed tests or campaign start.


## WS-C owner decision — common ARM64 runtime pins — 2026-12-20

The owner explicitly ratified both exact runtime inputs for **disposable synthetic validation only**:

1. Python base: `docker.io/library/python:3.13.18-slim-trixie@sha256:fef1bf0551bb3484ded65b80d46c43ac63aad610c92c162baccf0350554ece72`, platform `linux/arm64/v8`.
2. Debian PostgreSQL client package: `libpq5=17.12-0+deb13u1`, architecture `arm64`, SHA-256 `bd9032e803a1513fa85aea93e9b239cf4ecbebf9ec0f87b5ecd70448f9c1c3bb`.

The exact pins were previously verified by metadata-only workflow evidence and explicitly ratified by the owner. The mandatory ARM64 binary dependency closure is now metadata-verified from Debian snapshot `20261219T084158Z`; the derived image digest remains UNKNOWN.

The runner/container/network topology remains a proposal, not approved. Numeric CPU/memory/storage/network/time/spend ceilings remain OWNER REQUIRED. No image layers were pulled, no package installed, no derived image built, no provisioning or engine-backed validation occurred or is authorized. Revision-007 remains FROZEN / UNCHANGED.


## WS-C Debian ARM64 system dependency closure — closure record — 2026-12-20

**Disposition:** the fixed Debian snapshot and mandatory `libpq5` binary dependency closure are METADATA VERIFIED.

- Snapshot: `20261219T084158Z`; Debian `trixie` and `trixie-security`, component `main`.
- Target: owner-ratified `libpq5=17.12-0+deb13u1`, ARM64, SHA-256 `bd9032e803a1513fa85aea93e9b239cf4ecbebf9ec0f87b5ecd70448f9c1c3bb`.
- APT empty-status simulation resolved 18 mandatory ARM64 packages, total archive size 7,740,800 bytes; exact metadata is recorded in `WS_C_DEBIAN_ARM64_LIBPQ5_DEPENDENCY_CLOSURE_V1.md`.
- Debian archive and security key files were SHA-256 and fingerprint checked; APT signed-index refresh and dependency simulation succeeded.
- `Recommends` were excluded; optional `ca-certificates` and other recommendations are recorded separately.
- Workflow [50574899857](https://github.com/shubinlabs/human-life-architecture/actions/runs/50574899857), source `5963846a94c2582c0d029123b5b4863cf60d3989`, job `156054968531`, SUCCESS.

This is metadata/documentary verification only. No `.deb` payload downloaded or installed; no OCI image pulled or built; no container, engine, candidate data or benchmark. The actual incremental package delta against the Python base image, final runtime recipe/hardening and derived image digest remain open. Separate explicit authorization is still required for any image pull/build, installation or provisioning.
