# WS-C — B-05 Build Context Manifest and Build Receipt Contracts

**Document ID:** P07-WS-C-B05-CONTEXT-RECEIPT-SCHEMAS  
**Version:** 1.0.0  
**Status:** SCHEMA CONTRACTS DEFINED — MANIFEST INSTANCE AND BUILD RECEIPT NOT CREATED  
**Date:** 2026-12-22

## 1. Boundary

B-05 defines deterministic, versioned contracts for the future build context and future derived-image receipt. It creates no claim that a build context has been sealed for execution, that an image exists, or that a receipt has been emitted. No download, installation, build, provisioning or runtime operation is authorized.

## 2. Build-context manifest schema

The manifest is a JSON document with schema version `1.0.0`. It must contain:

| Section | Required content |
|---|---|
| `repository` | Canonical repository `shubinlabs/human-life-architecture` |
| `source` | Exact 40-character commit SHA and `clean_tree: true` |
| `target` | `linux/arm64/v8` |
| `base_image` | Immutable index digest and exact ARM64 child digest |
| `recipe` | Dockerfile path/hash, Dockerfile-specific ignore path/hash, frontend reference and immutable frontend digest |
| `inputs[]` | Every admitted file: normalized path, byte size, raw-byte SHA-256 and Git blob SHA |
| `external_inputs[]` | Immutable URL/reference and SHA-256 for uv and other external artifacts |
| `secret_inputs[]` | Secret ID, mount target, expected SHA-256, primary fingerprint and ephemeral read-only delivery mode; never secret bytes |
| `context_policy` | Allow-list only, no secret bytes, lexicographically sorted paths |

The exact admitted files must include the Dockerfile, Dockerfile-specific ignore file, project metadata, lockfile, RT-02 source evidence, package manifest and checksum sidecar, and every build script/schema that affects the build. Any additional file copied or read by the Dockerfile must be added to the manifest allow-list.

## 3. Deterministic hash rules

1. SHA-256 is computed over raw file bytes, not decoded or normalized text.
2. Paths are repository-relative, use forward slashes, and must not be absolute, contain `..`, escape through symlinks, or occur more than once.
3. Reject dirty worktrees and untracked files that could enter the context.
4. Sort file entries lexicographically by normalized path.
5. Record byte length, SHA-256 and Git blob SHA separately; Git blob SHA is not a SHA-256 substitute.
6. Exclude the manifest output from its own file list to avoid recursion. Hash the final manifest bytes separately and bind that digest in the build invocation record/receipt.
7. Record the manifest generator and schema version as inputs.
8. External inputs are identified by immutable reference and digest; they are not silently copied into the repository context.
9. Secret material is provided only through ephemeral read-only mounts. The manifest records expected identity and digest, never bytes.

## 4. Build-receipt schema

The receipt is a separate immutable JSON artifact emitted only after a separately authorized build. Required fields:

- schema version and outcome (`success` or `failure`);
- source repository and commit;
- build-context manifest path and SHA-256;
- builder identity/version, frontend reference and immutable frontend digest, exact command and options;
- target platform and base index/ARM64 child digests;
- Debian snapshot, suites, key fingerprints and hashes, RT-02 manifest hash, actual installed package inventory and inventory hash;
- Python version, uv version, archive/sidecar hashes, lock hash, installed distribution inventory and inventory hash;
- OCI index digest and ARM64 image digest;
- SBOM and provenance references plus SHA-256;
- build logs/evidence references plus SHA-256;
- start/completion timestamps.

A success receipt is invalid if any required output digest, inventory, SBOM, provenance or evidence hash is missing. Failed/interrupted builds must be represented as failures, never as successful receipts.

## 5. Cross-field semantic validation

JSON Schema structural validation is necessary but not sufficient. The future verifier must additionally confirm:
- receipt source commit equals manifest source commit;
- receipt manifest hash matches the exact manifest bytes;
- all input hashes match the selected Git tree;
- base child digest and target platform match the approved B-01 values;
- key digests match their fingerprint bindings;
- package inventory matches the approved RT-02 package delta and base inventory;
- installed Python distributions match the locked dependency set and wheel-only/hash policy;
- output digests resolve to the emitted OCI artifacts;
- SBOM, provenance and logs match their recorded hashes.

## 6. Closure boundary

B-05 is **CLOSED at the contract/policy level** when the manifest and receipt JSON Schemas are committed and structurally validated. Actual manifest generation belongs to the pre-build gate; receipt generation belongs to future RT07-C and requires separate build authorization. B-05 does not make the runtime recipe build-ready and does not close RT-07.

Revision-007 remains FROZEN / UNCHANGED.
