# P-07.5 — WS-E Evidence Custody & Integrity Policy

**Document ID:** P07-WS-E-EVIDENCE-CUSTODY  
**Version:** 1.0.0  
**Status:** POLICY TEMPLATE — OWNER LOCATION/RETENTION APPROVAL REQUIRED  
**Governing package:** P07-E v1.0.0; OD-06 approved  
**Execution boundary:** No evidence-store service or external bucket is provisioned by this policy.

## 1. Policy objective

Every P07-E result must remain independently verifiable after transient CI artifacts expire. GitHub Actions artifacts may be used for temporary transport and CI review, but finite-retention artifacts are not the canonical long-term evidence store.

## 2. Evidence identity

Every evidence object receives:
- immutable evidence_id;
- campaign_id (NOT ASSIGNED until campaign authorization);
- workstream, readiness item and test/scenario IDs;
- fixture/profile/query-catalogue versions and hashes;
- candidate and environment manifest IDs where applicable;
- producing repository commit and workflow/run ID;
- media type, byte length and SHA-256 digest;
- created timestamp, producer identity and tool/version;
- classification, redaction status and retention class;
- canonical object URI and access-policy reference once approved.

Object names are content-addressed by digest or include a digest. Replacing an object in place is prohibited; corrections create a new object and link the superseded object.

## 3. Integrity and provenance

1. Compute SHA-256 before upload and verify it after retrieval/export.
2. Store a signed or otherwise independently attributable manifest linking each object to its producer, source commit and run identity. Signing mechanism remains OWNER REQUIRED.
3. Preserve raw machine-readable output separately from human summaries.
4. Record validator version and validation outcome; never overwrite FAIL/BLOCKED with a later summary.
5. Use immutable versioned manifests; corrections append a new version and retain the prior reference.
6. Evidence must be reproducible from source inputs where feasible; derived summaries link to raw evidence.
7. If integrity verification fails, mark the evidence object INVALID and block dependent readiness claims.

## 4. Access and data minimization

Access roles must be least-privilege and separated:
- Evidence writer: may append new objects/manifests, cannot replace prior evidence.
- Evidence reader/auditor: read-only access to approved campaign evidence.
- Custodian/admin: manage access and retention; all changes audited.
- Campaign operator: may write run outputs but cannot alter immutable source artifacts.

Secrets, access tokens, credentials, private keys and unnecessary personal data must never be stored. Logs must be redacted before canonical retention. If redaction changes bytes, retain the raw secret-bearing output only in a separately approved secure incident path; otherwise discard it safely and record the redaction event without reproducing the secret.

## 5. Retention, backup and export

The following periods and location are deliberately not guessed:

| Evidence class | Required retention behavior | Owner value |
|---|---|---|
| Campaign source locks, manifests and approvals | Full audit/lifecycle of campaign and dependent decisions | OWNER REQUIRED |
| Raw test outputs and machine-readable results | Long enough to reproduce and independently review every claim | OWNER REQUIRED |
| CI logs/artifacts | Temporary staging only; export/verify before platform expiry | OWNER REQUIRED |
| Security/recovery incident evidence | Preserve under approved incident/legal-hold process | OWNER REQUIRED |
| Synthetic corpus and generator receipts | At least while any result depends on them | OWNER REQUIRED |
| Derived reports | Retain with links/hashes to raw evidence | OWNER REQUIRED |

The custodian must approve:
- canonical storage location and jurisdiction/region;
- access roles and audit logging;
- retention periods per evidence class;
- backup frequency and independent restore test;
- export format and offline recovery copy;
- expiry notification and deletion authorization;
- incident/legal-hold exception.

## 6. Evidence index

A campaign evidence index must be machine-readable and include:
evidence_id, campaign_id, test_id, scenario_id, workstream, readiness_id, candidate_id, fixture_id, query_catalogue_hash, environment_manifest_id, source_commit, workflow_run_id, artifact_uri, sha256, byte_length, created_at, producer, validator, outcome, retention_class, expires_at, access_policy_ref, redaction_status, and supersedes.

No campaign evidence row may omit the object hash, source identity, outcome or retention class. A missing URI/expiry remains BLOCKED until the owner approves the canonical store and retention policy.

## 7. CI artifact expiry handling

GitHub Actions artifact expiry must be monitored as an explicit dependency:
1. Capture run ID, artifact ID, digest, retention-days and expiry metadata.
2. Export required objects to the canonical evidence store before expiry.
3. Re-fetch and verify SHA-256 after export.
4. Update the evidence index with canonical URI and export verification.
5. If export fails or expiry has passed, mark the object MISSING/EXPIRED and block any readiness claim that depends on it.

Current P07-E artifacts with 14-day retention are temporary. They are not evidence of durable custody.

## 8. Owner decisions and readiness

Owner decisions required: canonical location/provider, jurisdiction, access roles, retention periods, backup/export cadence, independent restore verification, signing/attestation mechanism and expiry/deletion controls.

- R-18 remains OPEN until those decisions are approved and a custody/restore self-test passes.
- R-15 remains NOT EVALUABLE under OD-06; it is not PASS.
- No provider, bucket, region, retention period, signing technology or budget is selected by this document.
