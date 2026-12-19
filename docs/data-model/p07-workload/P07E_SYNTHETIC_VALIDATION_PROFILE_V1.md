# P-07-E — Synthetic Validation Profile v1.0

**Profile ID:** `P07E-SYNTHETIC-VALIDATION-PROFILE-1.0`  
**Owner approval:** 2026-12-20 — graph variant B and all other proposed distributions approved  
**Scope:** deterministic synthetic corpus generation and structural validation only  
**Revision-007:** unchanged  
**Benchmark authorization:** not granted by this profile

## 1. Fixed corpus scale

| Dataset | Records |
|---|---:|
| Canonical entities | 100,000 |
| Relations | 1,000,000 |
| Content revisions | 250,000 |
| Search documents | 100,000 |
| Synthetic actors | 10,000 |
| **Total** | **1,460,000** |

Seed: `20261219`.

## 2. Approved distributions

### Entity and graph shape

- Entity types `K-01..K-09`: equal quotas; maximum count difference 1.
- Lifecycle: Active 70%, Retired 20%, Merged 10%.
- **Graph B:** 80,000 entities have 4 outgoing edges; 15,000 have 12; 5,000 have 100. This produces exactly 1,000,000 relations.
- Relation types `REL-001..REL-030`: equal quotas; maximum count difference 1.
- Revisions per entity: 50,000 × 1; 30,000 × 2; 15,000 × 4; 5,000 × 16. Total: 250,000.
- Aliases: 60% none; 30% have 1–3; 10% have 4–12.

### Search documents

- Languages en/ru/de: equal quotas per dataset; maximum count difference 1.
- Text length: short 50–200 characters (50%); medium 201–2,000 (35%); long 2,001–12,000 (15%).
- Publication state: Published 70%; Draft 20%; Retracted 10%.
- Visibility: Public 70%; Restricted 20%; Private 10%.
- Projection freshness: current 90%; stale 10%.
- Source kinds: 20,000 each — knowledge_entity, content_revision, relation, learning_path, publication_event.

### Existing load-profile parameters retained for later work

- Sustained target: 100; burst target: 500.
- Five cold and five warm repeats.
- These values are retained as future benchmark targets; this generator does not issue concurrent requests or measure performance.

## 3. Deterministic generation and validation

Implementation: `docs/data-model/p07-workload/p07e_synthetic_validation_profile_v1.py`.

The generator:
- streams canonical UTF-8 JSONL records into gzip with a fixed gzip timestamp;
- serializes JSON with sorted keys and compact separators;
- computes a logical JSONL SHA-256 independently of gzip metadata;
- emits actual realized distribution counts in a machine-readable manifest;
- fails closed on dataset-count or distribution mismatches;
- validates a deterministic reduced fixture, exact Graph B degree quotas, and revision quotas before the full generation;
- writes no database, search-engine, or production artifacts.

## 4. GitHub Actions execution — PASS

- Workflow run: [50530115978](https://github.com/shubinlabs/human-life-architecture/actions/runs/50530115978).
- Exact head: `6b0c36aeda982f4b0daaf0de8700818c5d1df65f`.
- Runtime: CPython 3.13.18.
- Job: `generate-approved-synthetic-profile` — completed/success.
- Result: **1,460,000 records** generated; all count and distribution assertions passed.
- Logical JSONL SHA-256: `5f038954f35ce5ad88a6230ae6edd4377d57df663a4ea7d482653dca4a7875a5`.
- Compressed corpus size: 12,071,364 bytes.
- Artifact: `hla-p07e-synthetic-validation-profile-v1`, ID `17325924502`, digest `sha256:25d6fe32116c21987f6899e0ea798d2d4f0329cce0857fa8bb1c721ea6df9796`, configured retention 14 days.

Realized distributions from the run:
- Graph B: 80,000 / 15,000 / 5,000 entities at out-degrees 4 / 12 / 100.
- Revisions: 50,000 / 30,000 / 15,000 / 5,000 entities at 1 / 2 / 4 / 16 revisions.
- Text bands: 50,000 short / 35,000 medium / 15,000 long.
- Alias buckets: 60,000 none / 30,000 with 1–3 / 10,000 with 4–12.
- Lifecycle: 70,000 Active / 20,000 Retired / 10,000 Merged.
- Search source kinds: 20,000 per kind.
- Publication and visibility: 70,000 / 20,000 / 10,000 for each approved three-way split.
- Projection freshness: 90,000 current / 10,000 stale.
- Entity, revision and search-document language quotas are en/ru/de equalized per dataset, with maximum count difference 1.

The artifact is a synthetic corpus and manifest only. The run does not exercise candidate engines, concurrent requests, performance, production IAM, or campaign readiness.

## 5. Q01–Q18 known-answer checksums

The existing 18 synthetic query cases remain the source of known-answer IDs and invariants. A SHA-256 is recorded for each canonical expected-ID list and for each case descriptor. These checksums establish fixture integrity only. They are not relevance labels, search-quality scores, or engine-parity evidence.

## 6. Explicit evidence boundary

This profile does **not**:
- change Revision-007's approved six-query benchmark profile;
- authorize PostgreSQL/OpenSearch/Hybrid candidate loading or expanded engine-backed runs;
- prove candidate parity or supply candidate load receipts;
- establish relevance labels, production traffic distributions, latency/throughput, capacity, or SLOs;
- implement production IAM/RLS, module-owner adapters, production DDL, migrations, provisioning, or physical schema;
- select a search engine or close P07-G04/P07-G10.

Candidate parity remains a later separately authorized activity: all candidates must receive the same canonical logical corpus, seed and source watermark, with candidate-specific load receipts recorded independently.
