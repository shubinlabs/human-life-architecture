# HLA — P07-E Final Integrated Campaign Manifest

**Manifest ID:** P07-E-CAMPAIGN-MANIFEST  
**Version:** 1.0.0  
**Date:** 2026-12-19  
**Status:** PREPARED — READINESS INCOMPLETE — OWNER DECISIONS RECORDED — EXECUTION NOT AUTHORIZED  
**Governing package:** P07-E Integrated Evaluation and Closure Package v1.0.0  
**Execution profile:** P07-E-EP v1.0.0  
**Repository:** `shubinlabs/human-life-architecture`  
**Branch snapshot:** `stage-03/p07-integrated-closure-2026-12-19-v2`  
**Branch head at manifest preparation:** `c0265777827ace810956185ced624a0a6ea1a2e2`  
**Campaign ID:** NOT ASSIGNED — assign only after separate campaign-start authorization  
**Run IDs:** NONE — no P07-E integrated campaign run has been started

## 1. Purpose and status

This is the consolidated control manifest for the single P07-E campaign. It joins the approved package, versioned execution profile, pinned normative specifications, known synthetic-fixture evidence, readiness decisions, candidate definitions, evidence requirements and explicit execution boundaries.

The owner approved P07-E v1.0.0 and the one-package/no-P07-F approach. The execution profile v1.0.0 has been prepared and committed. This manifest records the current readiness evidence and remaining owner decisions; it does not convert missing inputs into defaults.

**Current decision: DO NOT START THE INTEGRATED CAMPAIGN.** Several mandatory entry conditions remain unresolved. The profile is not execution-ready. OD-07 authorizes only a disposable synthetic-fixture validator and known-answer self-test; this bounded test-only work is underway. No expanded three-candidate benchmark, candidate provisioning or production change is authorized by this manifest.

## 2. Normative source lock

All source files below were read from the same HLA branch snapshot. Commit IDs identify the source-file commits; Git blob IDs pin the exact file contents.

| Source | Version | Source commit | Content blob |
|---|---|---|---|
| P07-A Benchmark Reproducibility Specification | 1.0.0 | `dbbf73e9250340f93b4f1ef602fef95ea1dbb716` | `c79014184d07c51c93b3e95b23ca3db5cea07c30` |
| P07-B Representative Workload Specification | 1.0.0 | `2d7ecdb26daee02fdb56da529d3628087413425a` | `eadf8579a1c8b539ae5d8551fc49699e26977243` |
| P07-C ACL and Consistency Specification | 1.0.0 | `cacde273ffa2bcd2e19d98b98604534863e34da0` | `e169c2f025f6aa21b671e07afab1c4ed87d37953` |
| P07-D Architecture Comparison Specification | 1.0.0 | `06887fb2aaf53007eb87c2fa6b979f46a68f5970` | `54a9d1aaa74c2a5bd843213989097c75c8dfd2f7` |
| P07-E Integrated Evaluation and Closure Package | 1.0.0 | `3eda93c0130bc61bdd98579939afa6fab6fdeaa1` | `be49eb1553fe52d77b44d7bcdf10c680150312ae` |
| P07-E Versioned Integrated Execution Profile | 1.0.0 | `54e9bcb4d2c4d391360fca24286253e495639809` | `ffc844e45e427696256acaa96a6b6bcf42319aaf` |
| P-07 workload/ACL protocol with P07-E approval/profile link | 0.2.0 | `c0265777827ace810956185ced624a0a6ea1a2e2` | `b0497b7a285e494e5b07c750ba1638e3ff87d5b7` |

The manifest is prepared against branch head `c0265777827ace810956185ced624a0a6ea1a2e2`. Any source change after this snapshot requires re-locking the source set and checking whether a manifest/profile version increment is needed.

## 3. Owner-approved baseline inputs and existing evidence

### 3.1 Approved synthetic growth-profile parameters

The existing Package 5 synthetic growth profile records the following owner-approved dimensions:

| Parameter | Approved value | Evidence boundary |
|---|---:|---|
| Canonical entities | 100,000 | Synthetic corpus only |
| Relations | 1,000,000 | Synthetic corpus only |
| Content revisions | 250,000 | Synthetic corpus only |
| Search documents | 100,000 | Synthetic corpus only |
| Synthetic actors/users | 10,000 | Synthetic corpus only |
| Sustained concurrency target | 100 | Approved intended engine-backed test shape; not exercised by corpus/ACL runs |
| Burst concurrency target | 500 | Approved intended engine-backed test shape; not exercised by corpus/ACL runs |
| Repeats per cold/warm phase | 5 | Approved intended later engine-backed test shape; not exercised by corpus/ACL runs |
| Generator seed used by recorded growth runs | 20261219 | Explicit in the corpus and ACL workflow commands |

These are recorded as an existing approved Package 5 baseline. They are **not silently treated as a complete P07-E workload specification**. The P07-E campaign must still freeze its query catalogue, operation mix, lifecycle proportions, concurrency ramp/arrival model, phase duration, cache controls, and exact mapping of this baseline to all three candidate loads.

### 3.2 Existing synthetic corpus and ACL evidence

| Evidence | Recorded result | What it proves | What it does not prove |
|---|---|---|---|
| Growth corpus run 50426057069; head `35258d4814940d5d8379fc71ce2ec734a6ea6e06` | 1,460,000 records; 100k entities, 1m relations, 250k revisions, 100k search docs, 10k actors; deterministic JSONL.GZ | Deterministic synthetic corpus generation | Candidate parity, live DB/search performance, concurrent request behavior, query plans, relevance, production ACL |
| Corpus logical JSONL SHA-256 | `ec74df05b47bf1f2f3b68412dfcfeb32ca857f69ba2786d2247ec3afd7c72461` | Identity of that recorded logical corpus | Identity of a separately transformed candidate-specific load |
| Corpus artifact | `hla-growing-public-profile-001`, artifact 17284425060; digest `sha256:f7bff83c77fae84bfca20f5d2feae9e363fc060758d391cca77a0f48686e6f46` | Retrievable historical generator artifact while retained | Long-term evidence retention; the workflow configured 14-day retention |
| ACL correctness run 50426314265; head `86ce3a5afeb058e503b1e1603fe23565a36f48a8` | 22/22 assertions passed; seed 20261219; corpus SHA-256 `c3288afe4eede9c5160a75350f0d02db7a5b7ff8f6728876722fb1c26e733aec` | Bounded synthetic public/protected predicate correctness | Complete IAM action/resource/context matrix or authoritative production authorization |
| Latest branch Package 5 workflow run 50524148248 | SUCCESS; artifact `hla-p07-approved-growth-profile-47`, artifact 17323812965, digest `sha256:f69b111fa1d0bb8a68fcb16d5d19622ec02714832e2ab01fefcb428f3fc016fa` | The approved synthetic growth-profile workflow completed on the current branch commit | P07-E three-candidate benchmark; artifact is the Package 5 ACL correctness output, not integrated campaign evidence |

The generator and ACL runs are correctness/fixture evidence only. They do not count as P07-E test-matrix execution and do not close P07-G04.

### 3.3 Previously approved intended load shape

The 100 sustained / 500 burst targets and five cold / five warm repeats are recorded as approved intended later engine-backed test shape. No run in the evidence above exercised those concurrency/repetition conditions. Before campaign execution, the final load manifest must still specify:
- ramp-up and arrival model for sustained and burst phases;
- duration and transition/hold intervals;
- whether the five repeats apply independently to each candidate and each phase;
- exact cold-cache preparation and warm-up procedure;
- cache state verification and whether any candidate-specific cache state is comparable;
- error, timeout, retry, cancellation and dropped-work accounting.

No such details are inferred here.

## 4. Integrated candidate set

The candidate set is fixed for evaluation, not selection:

| Candidate ID | Architecture | Required authority boundary | Current execution configuration |
|---|---|---|---|
| `PG-FTS` | PostgreSQL full-text search | PostgreSQL holds authoritative records, relationships, revisions and policy inputs | NOT PINNED |
| `OS-AUTH` | OpenSearch search with authoritative authorization and record hydration | OpenSearch is a search projection only; authorization and authoritative hydration occur outside it | NOT PINNED |
| `HYBRID` | PostgreSQL source of truth + OpenSearch derived search projection | PostgreSQL remains authoritative; projection events, authorization, hydration, replay and reconciliation are required | NOT PINNED |

Hybrid remains the prioritized hypothesis only. No candidate is selected. No candidate may be ranked for performance until it passes applicable hard correctness/security gates.

## 5. Readiness checklist — evidence-backed status

Legend: **PASS** = the required entry evidence exists; **PARTIAL** = a relevant baseline exists but the P07-E-specific requirement is incomplete; **OPEN** = mandatory input/evidence is absent; **N/A** = not applicable. A PARTIAL or OPEN mandatory item blocks execution.

| ID | Readiness requirement | Current evidence / disposition | Status |
|---|---|---|---|
| R-01 | P07-A/B/C/D exact source versions and hashes pinned | All four source commits and Git blob IDs recorded in §2 | PASS |
| R-02 | P07-E v1.0.0 owner approval and one-campaign rule | Explicit owner approval recorded in protocol; no P07-F stage | PASS |
| R-03 | Exact executable profile approval | Owner explicitly confirmed: “Подтверждаю” in response to the request to approve the exact P07-E-EP v1.0.0 as the final executable profile. Profile file/blob remain pinned as recorded in §2; approval does not authorize campaign start or any benchmark run | PASS |
| R-04 | Fixture dimensions and approved scale | Existing approved 100k/1m/250k/100k/10k synthetic baseline recorded | PASS |
| R-05 | P07-E shared fixture manifest and candidate parity contract | Added approved Synthetic Validation Profile v1.0, full deterministic 1.46m-record corpus generator, realized-distribution manifest and CI artifact (run 50530115978); candidate load receipts and actual three-candidate parity remain absent | PARTIAL |
| R-06 | Generator revision and seed | Versioned P07-E generator and seed 20261219 pinned; exact distribution assertions passed in run 50530115978 and logical corpus SHA-256 recorded; candidate-specific transformation/load receipts remain absent | PARTIAL |
| R-07 | Concrete Q01–Q18 query/operation catalogue | Preserved logical expected IDs and added positional stable corpus IDs; full validator scanned 1,460,000 records and found all 22 unique bindings for 18 cases in run 50531589317; binding-map SHA-256 `6010ef3b0b61e7d3ed58c43d739e5b5e522030a47e29a23d9cee8ef17450b244` | PARTIAL |
| R-08 | Workload mix and lifecycle proportions | Owner-approved WS-B v1.0.0 freezes the 90/10 read/write mix, operation families, 10,000-event lifecycle transition overlay and ordered P0–P8 phase semantics; phase durations/ramp/arrival/cache details remain separately open under R-09 | PASS |
| R-09 | Concurrency and repetitions | Owner-approved intended shape: 100 sustained, 500 burst, five cold and five warm repeats; ramp/arrival model, durations and cache procedure remain unspecified | PARTIAL |
| R-10 | Candidate source revisions, engine/runtime versions, topology and configuration | No common P07-E pinned candidate manifests or three-candidate environment configurations | OPEN |
| R-11 | Authoritative ACL/IAM contract and synthetic principal/policy matrix | Added bounded synthetic public/restricted/closed matrix with five principals, ACL-01–10 and REV-01–06 known answers and deny-by-default oracle; production policy ownership/adapter and full P07-E ACL/race/facet/graph coverage remain unresolved | PARTIAL |
| R-12 | Public freshness disposition (`W_public`) | Owner approved NOT EVALUABLE under OD-05; security freshness/revocation hard gate remains mandatory | NOT EVALUABLE |
| R-13 | Search relevance labels and acceptance method | Owner approved NOT EVALUABLE under OD-05; no relevance pass/fail claim is made | NOT EVALUABLE |
| R-14 | Recovery, retention, replay, rebuild and backup/restore contract | P07-C defines scenarios; retention assumptions and acceptance/operational contract are not approved | OPEN |
| R-15 | RPO/RTO, availability/durability and operational targets | Owner approved NOT EVALUABLE for these numeric target dimensions under OD-06; recovery contract remains R-14 | NOT EVALUABLE |
| R-16 | P07-A candidate-comparable execution environment | Existing CI evidence identifies Ubuntu-hosted runners and Python 3.13.x for synthetic checks only; candidate runtime versions, topology, storage, network and cache environment are not pinned | PARTIAL |
| R-17 | Resource/cost envelope and stop limits | No approved CPU, memory, storage, network, duration or spend ceilings | OPEN |
| R-18 | Evidence storage, integrity, access and retention | GitHub Actions artifacts are available, but existing workflows use finite 14/30-day retention; no approved durable campaign evidence location/retention policy is recorded | OPEN |
| R-19 | P07-E disposable harness and known-answer self-test | Latest validator-inclusive run 50530016161 completed SUCCESS on head 001b3dbd206de90ddca9ef5b64e78773d412417e; fixture validator passed and 18 synthetic tests passed; full 65-test harness remains incomplete | PARTIAL |
| R-20 | Revision-007 freeze and protected boundaries reconfirmed | Profile explicitly forbids changing revision-007; this manifest preserves no-run/no-production/no-merge boundaries | PASS |

**Readiness result:** 5 PASS, 7 PARTIAL, 5 OPEN, 3 NOT EVALUABLE. R-03 remains PASS. Owner-approved NOT EVALUABLE dispositions apply only to R-12 (`W_public`), R-13 (relevance) and R-15 (numeric operational targets); they are not PASS and do not waive security, correctness, recovery-contract or evidence requirements. Execution remains blocked by all PARTIAL/OPEN mandatory entries.

## 6. Frozen campaign contract

The following are fixed by the approved P07-E package and profile:

- One P07-E campaign, with one campaign ID assigned only after start authorization.
- Three candidates: PG-FTS, OS-AUTH and HYBRID.
- P07-B workload families Q01–Q18; P07-C ACL/consistency contract; P07-D comparison contract; P07-A reproducibility/evidence contract.
- P07-E v1.0.0 test matrix: 65 tests — DATA 6, SRCH 10, ACL 10, REV 6, CONS 13, REC 8, PERF 8, OPS 4.
- Hard-gate sequence: fixture/data integrity → functional correctness → ACL/zero leakage and revocation → consistency/recovery → performance/operations → comparison/ADR → closure.
- Allowed outcomes: PASS, FAIL, BLOCKED, NOT EVALUABLE, NOT RUN, UNKNOWN/NOT CAPTURED.
- Candidate dispositions: ELIGIBLE, INELIGIBLE, CONDITIONAL, NOT ASSESSED.
- No arbitrary composite score or invented threshold.
- No performance ranking for a candidate that fails an applicable hard gate.
- Missing evidence is never PASS.

## 7. Campaign identity and evidence manifest template

The following values must be populated only after readiness closure and before the first run:

| Field | Required value |
|---|---|
| `campaign_id` | Unique P07-E campaign ID; allocate after start authorization |
| `manifest_version` | `1.0.0` or later approved revision |
| `profile_id` / `profile_version` | `P07-E-EP` / `1.0.0` unless superseded by approved version |
| `package_version` | `P07-E` / `1.0.0` |
| `source_lock` | Exact P07-A/B/C/D/E commits and content hashes from §2 |
| `fixture_id` | Frozen shared logical fixture ID |
| `fixture_generator` | Commit, file hash, seed, command and environment |
| `fixture_hashes` | Logical dataset and per-candidate load/expected-result hashes |
| `query_catalogue` | Version/hash of concrete Q01–Q18 definitions |
| `workload_profile` | Version/hash including operation mix, rate, concurrency, duration, phases and cache protocol |
| `candidate_manifests` | Exact source revision, engine/runtime versions, topology, settings and resource limits for PG-FTS, OS-AUTH and HYBRID |
| `acl_contract` | Approved policy contract revision and synthetic principal/action/resource/context matrix |
| `freshness_disposition` | Numeric `W_public` or explicit owner-approved NOT EVALUABLE |
| `relevance_disposition` | Approved labels/method or explicit owner-approved NOT EVALUABLE |
| `recovery_contract` | Retention, replay, rebuild, backup/restore and operational assumptions |
| `environment_manifest` | P07-A environment and comparability classification |
| `resource_envelope` | CPU/memory/storage/network/cost ceilings and stop thresholds |
| `evidence_store` | Durable location, access policy, integrity mechanism and retention period |
| `harness_manifest` | Harness commit, dependencies, known-answer self-test and evidence schema |
| `authorization_record` | Link/commit recording separate owner authorization to start the entire campaign |

Every test result must refer to this exact identity set. Candidate-specific transformed fixtures must retain a common logical source hash and produce parity evidence.

## 8. Stop conditions and execution boundary

Until the readiness table is fully resolved and separate owner authorization is recorded:

- do not run the expanded P07-E benchmark;
- do not change, extend or relabel revision-007;
- do not launch P07-E performance, concurrency, cold/warm or three-candidate test runs;
- do not provision or deploy production infrastructure;
- do not create production DDL, schema, ORM mappings or migrations;
- do not implement production IAM/RLS or production adapters;
- do not select PostgreSQL, OpenSearch or Hybrid as the final architecture;
- do not merge PR #42.

The owner has explicitly approved OD-01–OD-08. Permitted continuation includes documentary closure and the OD-07 disposable synthetic-only known-answer harness/self-test. No engine-backed candidate test, benchmark, provisioning, production integration or production change is authorized.

Stop the affected path immediately on confirmed unauthorized disclosure, data corruption, fixture mismatch, missing authoritative authorization, unbounded resource/cost use or loss of trustworthy evidence.

## 9. Gate and repository status

- P07-G04: OPEN.
- P07-G10: NOT PASSED.
- P-07 closure: NOT COMPLETE.
- Physical model: Draft; no production physical-model acceptance.
- Revision-007: FROZEN / UNCHANGED.
- P07-E integrated campaign: NOT STARTED.
- PR #42: remains Open / Unmerged.
- No engine selected.

## 10. Next controlled action

Complete only the outstanding readiness items, preserving the current scope. Record owner decisions and source evidence in versioned documents. When all mandatory rows are PASS or have an explicitly permitted owner-approved NOT EVALUABLE disposition, produce a final readiness delta and request **one separate explicit authorization** to start the complete P07-E campaign.

No implicit authorization is created by completing this manifest, updating the checklist, a successful CI run, or the existing Package 5 synthetic evidence.


## Readiness closure bundle — R-05–R-19

The remaining readiness items are consolidated in [P07-E Readiness Closure Bundle v1.0.0](./P07_E_READINESS_CLOSURE_BUNDLE_v1.0.0.md). OD-01–OD-08 are approved and recorded. Current checklist: **5 PASS / 7 PARTIAL / 5 OPEN / 3 NOT EVALUABLE**. NOT EVALUABLE is not PASS. Technical evidence and remaining WS-A–WS-F gaps are recorded in the approval/workstream closure record. The bundle does not authorize campaign start or expanded measurements.


## Owner approval and workstream disposition — 2026-12-19

OD-01–OD-08 were explicitly approved by the owner (“Утверждаю”). The approval record is [P07-E-OD-WSC v1.0.0](./P07_E_OD_APPROVAL_AND_WORKSTREAM_CLOSURE_RECORD_v1.0.0.md). R-12, R-13 and R-15 are now recorded as owner-approved NOT EVALUABLE dispositions, not PASS. WS-A–WS-F status and remaining evidence are detailed in that record. Campaign execution remains unauthorized.


### R-19 evidence note — synthetic smoke test

GitHub Actions run [50527039426](https://github.com/shubinlabs/human-life-architecture/actions/runs/50527039426) completed SUCCESS on the exact self-test workflow head. It validates only synthetic metadata/contract invariants. R-19 remains OPEN until the full disposable harness, known-answer catalogue, ACL/zero-leak and recovery evidence are implemented and validated. The run does not authorize or represent an engine-backed campaign.


## WS-A/WS-B/WS-D implementation evidence — 2026-12-20

- **WS-A:** in addition to the original small contract fixture, added the owner-approved Synthetic Validation Profile v1.0 and full deterministic generator `docs/data-model/p07-workload/p07e_synthetic_validation_profile_v1.py`. CI run 50530115978 generated 1,460,000 records, checked every approved distribution, and uploaded a machine-readable realized-distribution manifest. Candidate receipts and actual three-candidate parity remain absent; R-05/R-06 remain PARTIAL.
- **WS-B:** added positional `expected_corpus_ids` for every logical expected ID in Q01–Q18. The full-corpus validator scanned all 1,460,000 generated records and found all 22 unique bindings for 18 cases (run 50531589317). The catalogue preserves the logical IDs and request semantics; corpus IDs are stable record anchors, not search results or relevance labels. Candidate query execution/semantics and request-rate mix remain open. R-07 remains PARTIAL; R-08 remains OPEN.
- **WS-D:** added `tests/p07e_readiness/fixtures/acl_matrix.json` with public/restricted/closed resources, five synthetic principals, ACL-01–10 and REV-01–06 scenarios, fail-closed rules and zero-post-commit disclosure invariant. This is a synthetic contract only, not production IAM or complete P07-E ACL suite. R-11 is PARTIAL; R-12/R-13 remain owner-approved NOT EVALUABLE.
- **WS-F:** expanded the self-test and added a standalone validator; the validator-inclusive CI result is tracked separately. R-19 is PARTIAL, not PASS.
- No engine-backed candidate test, expanded benchmark, provisioning, production DDL/migration/IAM/RLS or revision-007 change occurred.


### R-19 validator-inclusive CI evidence — 2026-12-20

[Run 50527451342](https://github.com/shubinlabs/human-life-architecture/actions/runs/50527451342) completed SUCCESS on exact head `d4501f60a0313f5a9d53940eb3ac47b3184f3f01`. Both `Validate synthetic fixture contract` and `Run synthetic-only contract tests` succeeded. This confirms structural validation of the bounded fixture, Q01–Q18 catalogue and ACL matrix plus the synthetic contract tests. It does not prove candidate engine parity, full ACL/race coverage, recovery, performance or the 65-test P07-E matrix. R-19 therefore remains PARTIAL.


## P-07-E Synthetic Validation Profile v1.0 — 2026-12-20 owner approval and CI evidence

The owner explicitly approved graph variant B and all other proposed distributions. The approved profile is `P07E-SYNTHETIC-VALIDATION-PROFILE-1.0`, seed `20261219`, and leaves Revision-007 unchanged.

- Generator: `docs/data-model/p07-workload/p07e_synthetic_validation_profile_v1.py`.
- Full corpus workflow [50530115978](https://github.com/shubinlabs/human-life-architecture/actions/runs/50530115978) completed SUCCESS on exact head `6b0c36aeda982f4b0daaf0de8700818c5d1df65f`.
- 1,460,000 records; logical JSONL SHA-256 `5f038954f35ce5ad88a6230ae6edd4377d57df663a4ea7d482653dca4a7875a5`.
- Artifact `hla-p07e-synthetic-validation-profile-v1`, ID 17325924502, digest `sha256:25d6fe32116c21987f6899e0ea798d2d4f0329cce0857fa8bb1c721ea6df9796`, retention 14 days.
- Q01–Q18 checksum validator/self-test [50530016161](https://github.com/shubinlabs/human-life-architecture/actions/runs/50530016161) completed SUCCESS on exact head `001b3dbd206de90ddca9ef5b64e78773d412417e`; validator passed and all 18 unittest cases passed.
- The corpus run is synthetic generation and distribution validation only. It does not load candidate engines, prove parity, run concurrency/performance, establish relevance, or implement production IAM.

Readiness remains **5 PASS / 7 PARTIAL / 5 OPEN / 3 NOT EVALUABLE**. R-05/R-06 remain PARTIAL because candidate-specific transformations, load receipts and actual parity are absent. R-07 remains PARTIAL because Q01–Q18 identity bindings are verified but executable candidate query semantics are not. R-08 remains OPEN because operation mix, lifecycle transition rates and phase semantics remain unfrozen. P07-G04 remains OPEN and P07-G10 remains NOT PASSED.


## P-07.5 Q01–Q18 full-corpus identity binding — 2026-12-20

The Q01–Q18 catalogue now binds every logical expected ID to a stable record ID in the approved generated corpus. Original logical IDs, request strings, case families, languages, principals and assertions remain unchanged.

- Validator: `tests/p07e_readiness/validate_corpus_bindings.py`.
- Workflow [50531589317](https://github.com/shubinlabs/human-life-architecture/actions/runs/50531589317) completed SUCCESS on exact head `73c5a434bfb89a2a3c90580f14f6063e4f10c9ee`.
- Full corpus rows scanned: 1,460,000.
- Q01–Q18 cases: 18.
- Unique logical IDs bound: 22.
- Unique stable corpus record IDs found exactly once in the expected dataset: 22.
- Logical-to-corpus map SHA-256: `6010ef3b0b61e7d3ed58c43d739e5b5e522030a47e29a23d9cee8ef17450b244`.
- Artifact [17326838451](https://github.com/shubinlabs/human-life-architecture/actions/runs/50531589317/artifacts/17326838451), digest `sha256:1175f9a05121e8252982bb15b12b7374b440f02703c487a96c1d131d1a65b9df`, contains the corpus, realized-distribution manifest and binding report.

This is identity/structural evidence only. It does not execute query cases against any candidate, claim search relevance, establish ACL behavior or prove parity. R-07 remains PARTIAL; R-08 remains OPEN. No candidate engine was loaded, no benchmark was started, and Revision-007 remains unchanged.


## WS-B owner approval and implementation — 2026-12-20

The owner approved WS-B Workload Contract v1.0.0:
- Read/write mix: 90% reads / 10% writes, with the ten operation-family shares frozen in the contract.
- Lifecycle: initial Active/Retired/Merged 70/20/10 remains unchanged; a separate deterministic 10,000-event overlay uses Active→Retired 60%, Active→Merged 20%, Retired→Active 15%, Retired→Merged 5%; Merged is terminal.
- Phases P0–P8 approved in order. Sustained/burst targets remain 100/500; cold/warm repeats remain five each. Phase durations remain explicitly OPEN, together with ramp/arrival model, hold intervals and cache preparation/verification.
- The 10,000-event lifecycle overlay is a separate fixture/state-transition validation input, not extra request traffic and not part of the 100% operation-mix denominator.

Implementation:
- Normative document: [P07E_WSB_WORKLOAD_CONTRACT_V1.md](./p07-workload/P07E_WSB_WORKLOAD_CONTRACT_V1.md).
- Machine-readable contract: `tests/p07e_readiness/fixtures/workload_contract.json`.
- `validate_contract.py` and `test_contract.py` now check operation shares, lifecycle transition totals/terminal state, phase order, approved concurrency/repeat values, open durations and Revision-007 freeze.

R-08 is now PASS for its defined workload-mix/lifecycle/phase-semantics scope. R-09 remains PARTIAL because duration, ramp/arrival and cache procedure are not frozen. Current readiness: **6 PASS / 6 PARTIAL / 5 OPEN / 3 NOT EVALUABLE**. P07-G04 remains OPEN; P07-G10 remains NOT PASSED. This approval does not authorize candidate loading, an engine-backed benchmark, campaign start, production changes or PR #42 merge. Revision-007 remains FROZEN / UNCHANGED.


## P-07.5 WS-C / WS-E documentary closure delta — 2026-12-20

The WS-C and WS-E audit has been converted into three concrete, versioned artifacts without creating duplicate top-level specifications:

- [WS-C Candidate Configuration & Environment Manifests v1.0.0](./p07-workstreams/P07_WS_C_CANDIDATE_ENVIRONMENT_MANIFESTS_V1.md)
- [WS-E Recovery, Replay, Rebuild & Retention Contract v1.0.0](./p07-workstreams/P07_WS_E_RECOVERY_RETENTION_CONTRACT_V1.md)
- [WS-E Evidence Custody & Integrity Policy v1.0.0](./p07-workstreams/P07_WS_E_EVIDENCE_CUSTODY_POLICY_V1.md)

### WS-C disposition
The three candidate manifests preserve PG-FTS, OS-AUTH and HYBRID and the authority boundaries. PostgreSQL 17 and OpenSearch 2.19.1 are owner-approved disposable synthetic-validation baselines, not immutable image pins. The owner has approved sequential isolated candidate runs and the Balanced client-side caps: PG-FTS PostgreSQL 50; OS-AUTH PostgreSQL 50 + OpenSearch HTTP 50; HYBRID PostgreSQL 50 + OpenSearch HTTP 50 + 10 projection workers. These caps are aggregate per candidate run, not server-side limits or request-concurrency targets. Image digests, extensions/plugins, client/runtime versions, physical node/cluster topology and actual runtime configuration remain unresolved. The environment manifest preserves unknown runner hardware, storage, network, region and co-tenancy rather than inferring values. The metric-specific comparability matrix and owner resource/stop fields remain in force.

- R-10: OPEN.
- R-16: PARTIAL.
- R-17: OPEN.

### WS-E disposition
The recovery contract separates authoritative-source durability from derived-index rebuildability and specifies event identity/order/idempotency, replay, poison-event quarantine, gap handling, incremental/full rebuild, reconciliation, backup/restore evidence and cutover gates. The evidence policy defines immutable/content-addressed identity, provenance, redaction, access roles, expiry handling, export and an evidence-index schema.

- R-14: PARTIAL — candidate-neutral contract exists; owner retention/replay/backup details and validation remain open.
- R-15: NOT EVALUABLE (owner-approved under OD-06), not PASS.
- R-18: OPEN — canonical evidence location, access, retention periods, backup/export and independent restore approval remain owner decisions.

### Superseding readiness snapshot
**6 PASS / 7 PARTIAL / 4 OPEN / 3 NOT EVALUABLE.** This supersedes earlier readiness snapshots in this versioned record. The change is limited to R-14 OPEN → PARTIAL because a concrete candidate-neutral recovery contract now exists. No other readiness status is promoted.

No candidate was provisioned or loaded. No engine-backed run, production backup/restore, broker, index rebuild, production DDL/migration/IAM/RLS, engine selection or campaign start occurred. Revision-007 remains FROZEN / UNCHANGED. P07-G04 remains OPEN; P07-G10 remains NOT PASSED. PR #42 remains unmerged; this work is proposed separately in Draft PR.

## WS-C owner decision — engine-version baseline — 2026-12-20

The owner approved **PostgreSQL 17** and **OpenSearch 2.19.1** as the engine-version baseline for **disposable synthetic validation only**. These values supersede the earlier PROPOSED status in the WS-C manifests, but they are not immutable image pins and do not select a final architecture.

Still OWNER REQUIRED before any provisioning:
- Exact immutable image references and digests for each engine/container.
- PostgreSQL extensions and versions; OpenSearch plugins and versions.
- Runtime, driver and client versions for each candidate.

R-10 remains OPEN because complete candidate image/source/runtime/configuration/topology pins are absent. The approval does not authorize provisioning, candidate loading, engine-backed tests or campaign start. Candidate set PG-FTS / OS-AUTH / HYBRID remains an evaluation set, not an architecture selection. Readiness remains **6 PASS / 7 PARTIAL / 4 OPEN / 3 NOT EVALUABLE**; P07-G04 remains OPEN and P07-G10 remains NOT PASSED.


## 15. WS-C owner decision — sequential isolation and Balanced connection profile — 2026-12-20

The owner approved the following manifest-level configuration for the three evaluation candidates:

- **Execution mode:** sequential, isolated candidate runs. PG-FTS, OS-AUTH and HYBRID must not execute concurrently against shared candidate infrastructure.
- **PG-FTS:** PostgreSQL client pool cap 50; no OpenSearch pool or projection workers.
- **OS-AUTH:** PostgreSQL client pool cap 50; OpenSearch HTTP client pool cap 50; no projection workers.
- **HYBRID:** PostgreSQL client pool cap 50; OpenSearch HTTP client pool cap 50; projection worker concurrency cap 10.

The caps apply in aggregate across the adapter/client processes for a candidate run. They are client-side ceilings, not PostgreSQL server max_connections, OpenSearch search-execution concurrency or the 100 sustained / 500 burst request-concurrency targets. They are not performance-optimized values; actual occupancy, waits and engine-side connections must be observed before comparison.

This decision does not select a final architecture and does not authorize provisioning, candidate loading, engine-backed tests or campaign start. No candidate environment may be created or run under this decision alone.

Still unresolved: immutable image digests; extensions/plugins and runtime/driver/client versions; physical runner/node/cluster topology; CPU, memory, storage, network, wall-clock and spend ceilings; HYBRID event transport and WS-E implementation details. R-10 remains OPEN, R-16 PARTIAL and R-17 OPEN. Readiness remains **6 PASS / 7 PARTIAL / 4 OPEN / 3 NOT EVALUABLE**. P07-G04 remains OPEN; P07-G10 remains NOT PASSED. Revision-007 remains FROZEN / UNCHANGED.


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


## WS-C common ARM64 adapter runtime base — technical audit — 2026-12-20

The owner approved the principle of one common pinned ARM64 runtime base for PG-FTS, OS-AUTH and HYBRID. The technical audit selected the following base and system-library inputs, pending owner ratification:

| Layer | Candidate pin | Verification |
|---|---|---|
| Python base | `docker.io/library/python:3.13.18-slim-trixie@sha256:fef1bf0551bb3484ded65b80d46c43ac63aad610c92c162baccf0350554ece72` | `linux/arm64/v8` child manifest; OCI index and child digest verified |
| OCI index | `sha256:608ead88b4be5e5f73e861b3fc7cc07076c9565a907051140a252e4d7be36534` | Raw index SHA-256 verified |
| OS / Python | Debian 13 Trixie / Python `3.13.18` | OCI config reports `linux/arm64`; Python config pin checked |
| PostgreSQL client library | `libpq5=17.12-0+deb13u1`, `arm64` | Debian package metadata and bytes verified |
| Package SHA-256 | `bd9032e803a1513fa85aea93e9b239cf4ecbebf9ec0f87b5ecd70448f9c1c3bb` | Download checksum matched; package not installed |

**Evidence:** metadata-only GitHub Actions run [50540014455](https://github.com/shubinlabs/human-life-architecture/actions/runs/50540014455), source commit `989334aca37c3ecc731e96627faa441f4cce982a`, native `ubuntu-24.04-arm` runner. The workflow verifies the raw OCI index digest, resolves and verifies the ARM64 child manifest, checks OCI config architecture and Python version, and downloads/checksums/inspects the Debian ARM64 package without installing it.

Detailed evidence: `docs/data-model/p07-workstreams/WS_C_ARM64_RUNTIME_PARITY_AUDIT.md`.

The prior runner observation of libpq 19.0 is not part of the selected candidate runtime; the candidate system library is libpq 17.12 from Debian Trixie.

**Current disposition (supersedes the earlier pending items):** Debian snapshot `20261219T084158Z` and the complete mandatory ARM64 `libpq5` dependency closure are metadata-verified; the owner has ratified the exact base child digest and `libpq5` package pin for disposable synthetic validation only. The derived runtime image recipe/hardening remains open, and its final digest remains UNKNOWN because it has not been built.

This audit did not pull image layers, build/publish a runtime image, install the package, create containers, start PostgreSQL/OpenSearch, load candidate data or run a benchmark. It does not authorize provisioning or campaign start. Revision-007 remains FROZEN / UNCHANGED.


## WS-C runner/container topology proposal — 2026-12-20

A concrete topology proposal is recorded in `docs/data-model/p07-workstreams/P07_WS_C_CANDIDATE_ENVIRONMENT_MANIFESTS_V1.md` §11 for owner review:

- One ephemeral `ubuntu-24.04-arm` runner job for the full sequential candidate sequence, to reduce between-host variance.
- Candidate-local adapter/engine containers, dedicated private network and volumes for each candidate.
- No public database/search ports, no production credentials/endpoints, no general service-container egress during measurement.
- Full candidate teardown and empty-namespace verification before advancing to the next candidate.
- Capture actual runner image, kernel, Docker Engine, CPU, memory, storage, region and network metadata.

This is **PROPOSED / OWNER REQUIRED**, not an approved physical topology. Runner class acceptance, Docker runtime pin policy, egress allowlist, cache protocol, numeric resource/time/spend ceilings and physical engine topology remain unresolved. No provisioning or candidate run is authorized.


## WS-C owner ratification — common ARM64 runtime pins — 2026-12-20

The owner explicitly ratified the exact Python base child-manifest digest and Debian `libpq5` package pin for **disposable synthetic validation only**:

- `docker.io/library/python:3.13.18-slim-trixie@sha256:fef1bf0551bb3484ded65b80d46c43ac63aad610c92c162baccf0350554ece72` (`linux/arm64/v8`).
- `libpq5=17.12-0+deb13u1`, ARM64; SHA-256 `bd9032e803a1513fa85aea93e9b239cf4ecbebf9ec0f87b5ecd70448f9c1c3bb`.

This supersedes the pending-ratification wording in the preceding technical audit. The Debian snapshot and mandatory ARM64 `libpq5` dependency closure are now metadata-verified at snapshot `20261219T084158Z`; the derived runtime recipe/digest, runner/container/network topology and numeric resource/operational ceilings remain open owner decisions.

This decision does not authorize image pulls/builds, package installation, provisioning, container or engine startup, candidate loading, benchmark execution or campaign start. Revision-007 remains FROZEN / UNCHANGED.


## WS-C Debian ARM64 system dependency closure — verification evidence — 2026-12-20

The owner-ratified `libpq5=17.12-0+deb13u1` ARM64 package has a complete mandatory dependency closure resolved from signed Debian snapshot `20261219T084158Z` (Trixie and Trixie Security, main). APT resolved 18 packages including the target, with aggregate .deb size 7,740,800 bytes from metadata. Exact versions, filenames, sizes, dependencies and SHA-256 values are recorded in `docs/data-model/p07-workstreams/WS_C_DEBIAN_ARM64_LIBPQ5_DEPENDENCY_CLOSURE_V1.md`.

Verification: workflow run [50574899857](https://github.com/shubinlabs/human-life-architecture/actions/runs/50574899857), source commit `5963846a94c2582c0d029123b5b4863cf60d3989`, job `156054968531`. The resolver used an empty installed-package status and `--no-install-recommends`; signed repository metadata was verified. No package payload was downloaded or installed. The derived runtime image remains unbuilt and its digest UNKNOWN; no build or provisioning is authorized.
