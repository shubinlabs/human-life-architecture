# P-07.5 — WS-E Recovery, Replay, Rebuild & Retention Contract

**Document ID:** P07-WS-E-RECOVERY  
**Version:** 1.0.0  
**Status:** READINESS CONTRACT — SYNTHETIC VALIDATION ONLY — OWNER VALUES REQUIRED  
**Governing sources:** P07-C v1.0.0; P07-E v1.0.0; OD-06 approved  
**Execution boundary:** No production backup, restore, broker, index rebuild or deployment is authorized.

## 1. Purpose

This contract consolidates the recovery scenarios already required by P07-C and WS-E. It distinguishes authoritative-source durability from derived-index rebuildability and defines observable evidence for replay, reconciliation and recovery. It does not select an event broker, prescribe a production implementation, or invent RPO/RTO targets.

## 2. Data authority classes

| Data class | Authority | Recovery rule |
|---|---|---|
| Canonical entities, relations, content revisions and publication state | PostgreSQL authoritative store | Recover from an approved authoritative backup/log strategy; cannot be reconstructed from search index |
| Authorization/policy inputs and revocation state | Authoritative policy store | Recover consistently with source records; fail closed if policy state is unavailable or stale |
| Search documents/indexes | Derived projection | Rebuild from authoritative source plus retained ordered change history or deterministic full reindex |
| Projection checkpoints/watermarks | Derived operational metadata | Durable enough to detect gaps; invalid/missing checkpoint triggers conservative reconciliation or rebuild |
| Synthetic campaign fixtures and evidence | Test artifacts | Integrity-protected and retained per approved evidence policy; never production backup |

A successful search-index rebuild does not prove source-of-truth durability. A source restore does not prove that a derived projection has converged.

## 3. Event identity, ordering and idempotency

Every projection-affecting event must expose these logical fields before an engine-backed adapter can be evaluated:

- event_id: globally unique immutable event identity.
- aggregate_id: authoritative entity/resource identity.
- aggregate_sequence: monotonically increasing sequence within the aggregate.
- event_type and schema_version.
- occurred_at and recorded_at timestamps, with clock source/precision documented.
- source_revision or authoritative source version.
- correlation_id / causation_id where available.
- payload_hash and a reference to the authoritative payload; secrets and personal data must not be copied into diagnostic logs.

Rules:
1. Re-delivery of the same event_id is idempotent: it must not apply the same state transition twice.
2. A duplicate ID with a different payload hash is an integrity conflict and must be quarantined, not silently accepted.
3. Per-aggregate sequence gaps are detectable. Later events may be buffered or quarantined, but must not be represented as a complete projection while a gap remains.
4. Out-of-order delivery cannot regress the projection version.
5. An event with an unsupported schema version is quarantined and reported.
6. A tombstone/revocation is a security-sensitive transition; the system must fail closed for affected content until authoritative policy and projection state are reconciled.
7. Merged/tombstoned terminal semantics follow the relevant source contract; replay cannot resurrect a terminal object by coercion.

The exact transport, broker, delivery guarantee and global ordering mechanism are intentionally unspecified.

## 4. Replay contract

Replay is defined over a bounded, explicitly identified event range:

- Replay request records candidate/projection ID, source snapshot identity, start/end checkpoint, event count, schema versions, operator identity and reason.
- Replay is idempotent and repeatable for the same immutable input range.
- Replay never mutates the authoritative source.
- A replay run records processed, duplicate, rejected, quarantined and missing events separately.
- Completion requires no unexplained sequence gaps, no unaccounted events, and a projection watermark demonstrably at or beyond the requested end checkpoint.
- A failed replay is resumable from the last verified checkpoint; the checkpoint is content-addressed and linked to evidence.
- Replay windows, event retention duration and maximum backlog are OWNER REQUIRED; no duration is inferred.

## 5. Poison-event quarantine and gap handling

An event is poison if malformed, schema-incompatible, hash-conflicting, invariant-violating, unsafe to authorize, or repeatedly failing deterministic processing.

Required behavior:
- preserve event identity, schema version, payload hash, failure category, attempt count and first/last failure time;
- redact secret and personal data from diagnostic output;
- isolate the event from the normal replay stream;
- continue only where ordering and security invariants permit;
- block aggregate convergence where the quarantined event creates a sequence gap or could affect authorization/revocation;
- support explicit reprocess or documented disposition, with actor/reason and evidence;
- never silently drop, rewrite or skip an event.

Quarantine retention and operator access are OWNER REQUIRED.

## 6. Rebuild and reconciliation

Two rebuild modes are recognized:
- Incremental replay: apply an ordered event range from a verified source/projection checkpoint.
- Full rebuild: generate the derived projection from an identified authoritative source snapshot, then apply changes after that snapshot.

Required reconciliation dimensions:
- authoritative source snapshot/version and projection checkpoint;
- expected versus actual document/entity counts;
- stable source IDs and source-revision linkage;
- deleted/tombstoned/revoked object handling;
- per-aggregate sequence gaps and duplicate/conflict counts;
- schema/analyzer/mapping/configuration hashes;
- sampled or complete deterministic known-answer checks;
- final watermark and convergence timestamp.

Convergence is PASS only when all mandatory reconciliation checks pass and no security-sensitive gap remains. Count equality alone is insufficient. Search visibility for revoked/unauthorized objects must remain zero after the authoritative commit boundary; if this cannot be demonstrated, the affected path remains BLOCKED.

## 7. Backup and restore contract

This is a testable contract template, not a selected production backup design.

### Authoritative source

A backup/restore evidence record must identify:
- source system and exact version/configuration;
- backup type and consistency boundary;
- snapshot/backup ID and content hash;
- transaction-log/WAL or equivalent recovery range, if applicable;
- encryption/key reference (never key material);
- creation/completion/verification timestamps;
- restore target identity and isolation boundary;
- restored source checkpoint and integrity results;
- missing/corrupt object count and reconciliation outcome.

### Derived search projection

A projection backup is optional only if deterministic rebuild from authoritative source and retained change history is proven within an owner-approved recovery envelope. Otherwise projection backup requirements must be separately specified.

Restore validation must prove:
1. source data integrity and referential invariants;
2. policy/revocation state consistency;
3. projection rebuild/replay completion;
4. source/projection watermark convergence;
5. applicable Q01–Q18 known-answer results;
6. zero unauthorized disclosure throughout recovery and after cutover.

No actual backup/restore operation is authorized by this document.

## 8. Cutover and recovery completion

A recovery attempt must have explicit states: REQUESTED → ISOLATED → RESTORING_SOURCE (if required) → REBUILDING/REPLAYING → RECONCILING → SECURITY_CHECK → READY_FOR_CUTOVER → COMPLETED, or FAILED/BLOCKED.

Cutover requires:
- authoritative source health and integrity PASS;
- policy/revocation checks PASS;
- no unexplained event gaps/conflicts;
- projection watermark convergence;
- known-answer checks PASS;
- evidence manifest complete;
- identified operator/approver and recorded cutover decision.

Rollback/abort must retain the previous known-good state until the new state passes. The exact cutover/rollback mechanism remains implementation-specific and must be pinned per candidate.

## 9. Retention matrix — unresolved owner values

| Object | Minimum logical requirement | Duration / value |
|---|---|---|
| Authoritative source backups | Recoverable, integrity-verified, encrypted, access-controlled | OWNER REQUIRED |
| Transaction/change log | Continuous range sufficient for approved recovery model | OWNER REQUIRED |
| Projection events | Sufficient to replay from oldest supported checkpoint | OWNER REQUIRED |
| Poison-event quarantine | Until explicit disposition plus approved audit period | OWNER REQUIRED |
| Projection checkpoints/watermarks | While any replay/rebuild depends on them | OWNER REQUIRED |
| Campaign manifests and test results | Durable, immutable/content-addressed, linked to exact source/fixture/candidate/environment | OWNER REQUIRED |
| Raw logs and diagnostics | Redacted, access-controlled, bounded; preserve incident evidence | OWNER REQUIRED |
| Synthetic fixture artifacts | While any result depends on them and for independent audit | OWNER REQUIRED |

Retention must not be shorter than the longest supported replay/recovery dependency. Expiry must never silently remove the only copy of required evidence.

## 10. Required recovery test evidence

Each recovery test record must contain:
- scenario ID and contract version;
- source snapshot, event range and projection checkpoint;
- candidate/config/environment manifest IDs;
- start/end timestamps and operator identity;
- event counts: received, applied, duplicate, quarantined, missing, rejected;
- source/projection hashes and watermarks before/after;
- reconciliation and security-oracle results;
- failures, retries, stop conditions and partial outputs;
- evidence object references and hashes;
- outcome: PASS / FAIL / BLOCKED / NOT EVALUABLE / NOT RUN / UNKNOWN.

No missing field may be silently treated as success.

## 11. Owner decisions still required

1. Event retention and maximum replay window.
2. Quarantine retention, access roles and disposition authority.
3. Backup cadence/type and authoritative-source restore model.
4. Whether derived indexes must be backed up or rebuilt, based on a measured/approved recovery envelope.
5. Retention periods for campaign evidence, raw diagnostics and synthetic fixtures.
6. Cutover/rollback approval role and candidate-specific mechanism.

RPO, RTO, availability and durability remain owner-approved NOT EVALUABLE under OD-06 until numeric targets are supplied. These dispositions do not waive the need to define recovery correctness and evidence custody.

## 12. Readiness mapping

- R-14: PARTIAL after this candidate-neutral contract is reviewed; becomes PASS only when recovery scenarios, retention dependencies, backup/restore assumptions, reconciliation evidence schema and required owner decisions are resolved and validated.
- R-15: NOT EVALUABLE (owner-approved); not PASS.
- R-18: OPEN until durable evidence location, access, retention, backup/export and expiry controls are owner-approved and testable.
- P07-G04 remains OPEN; P07-G10 remains NOT PASSED.
- No candidate engine, production backup, restore, broker, index rebuild or deployment was run.
