# WS-C — RT-07 BuildKit Secret Delivery Static Specification

**Document ID:** P07-WS-C-RT07-BUILDKIT-SECRET-DELIVERY  
**Version:** 1.0.0 · **Date:** 2026-12-22  
**Status:** STATIC DESIGN — NOT PROVISIONED / NOT EXECUTED  
**Accepted target provider:** GitHub Actions Environment secrets

## 1. Purpose and boundary

Define a fail-closed, ephemeral delivery contract for the two owner-verified Debian archive signing-key files used by the RT-07 Dockerfile. This is a future implementation specification only. It does not create a GitHub Environment, add/change a secret, execute a workflow, access a secret value or pass bytes to BuildKit.

The keys are public verification certificates, not private credentials. The controlled channel preserves exact verified bytes, prevents accidental inclusion in build inputs/evidence, and constrains which workflow can deliver them.

No image/frontend/package downloads, installations, Dockerfile frontend/parser invocation, builder bootstrap, build, provisioning, container startup or runtime tests are authorized. No merge or `main` change is authorized. Revision-007 remains FROZEN / UNCHANGED.

## 2. Accepted provider and custody model

- Provider: GitHub Actions **Environment secrets**, in the single protected Environment named `rt07-build-secrets` (proposed canonical name; this specification does not create or configure it).
- Values: Base64-encoded original file bytes, held as two distinct secrets. Base64 is transport encoding only; decoded bytes must match the existing pins exactly.
- Names: `RT07_DEBIAN_ARCHIVE_KEY_B64` and `RT07_DEBIAN_SECURITY_KEY_B64`.
- Scope: exactly two jobs may reference this protected Environment: (1) the dedicated non-build RT-07 secret-preflight job and (2) the separately authorized future RT-07 build job. No other workflow or job may reference it. Static CI, documentation workflows, manifest generation and builder-capture workflows are explicitly excluded. The future build job must complete its same-job, read-only builder identity/configuration capture before exposing Environment secrets; the non-build preflight does not replace that build-job gate.
- Environment protection: restrict deployment branches/tags to the explicitly authorized ref for the relevant consumer workflow. Environment reviewers, if configured, add a gate but do not replace explicit project authorization. The exact allowed ref and protection/reviewer settings remain to be approved before Environment creation.
- Never store values in repository files, ordinary Actions variables, job outputs, summaries, artifacts, caches, PR comments or logs.
- Never pass values through Docker build arguments, `ARG`, `ENV`, `COPY`, or ordinary build-context files.

The Environment and its values are **not** to be provisioned as part of this static task.

## 3. Immutable input bindings

| Purpose | Environment secret | BuildKit ID | In-container target | Bytes | SHA-256 | Primary fingerprint |
|---|---|---|---|---:|---|---|
| Debian archive | `RT07_DEBIAN_ARCHIVE_KEY_B64` | `debian_archive_key` | `/run/secrets/debian-archive.asc` | 11,861 | `6f1d277429dd7ffedcc6f8688a7ad9a458859b1139ffa026d1eeaadcbffb0da7` | `04B54C3CDCA79751B16BC6B5225629DF75B188BD` |
| Debian security | `RT07_DEBIAN_SECURITY_KEY_B64` | `debian_security_key` | `/run/secrets/debian-security.asc` | 11,873 | `844c07d242db37f283afab9d5531270a0550841e90f9f1a9c3bd599722b808b7` | `5E04A1E3223A19A20706E20F9904613D4CCE68C6` |

Existing Dockerfile IDs, targets and hashes remain authoritative; this specification changes none of them.

## 4. Future job preflight contract

Before any frontend retrieval or build-related operation, a separately authorized job must:

1. Confirm the dedicated protected Environment and explicitly authorized ref.
2. Require both values; reject missing, empty, malformed or non-canonical Base64.
3. Decode without printing values, decoded bytes, Base64 strings or source paths. Use unique files under the ephemeral runner's temporary directory.
4. Initially create files owner-only (e.g. `0600`); verify regular-file type, owner, non-symlink status and exact byte length.
5. Compute SHA-256 over decoded bytes and compare with §3.
6. Parse and verify exactly one expected primary OpenPGP fingerprint using an already available trusted verifier. Do not install a verifier or fetch packages. If absent, ambiguous or unsuccessful, stop.
7. Prove files are outside the repository checkout and Docker build context.
8. Confirm no value is written to workflow outputs, summaries, caches, artifacts, logs or command arguments.
9. Set final file permissions to read-only for the owning job context (0444 where required by the existing `_apt` mount contract); do not broaden parent-directory access.
10. Pass each file only as the matching BuildKit secret source. Require the existing Dockerfile secret mounts; never substitute ARG/ENV/COPY.

Any failed or unverifiable precondition stops the job before build invocation. No fallback to repository files, inline literals, artifacts or context files is allowed.

## 5. BuildKit transfer and in-build use

The future transport interface is BuildKit's dedicated secret channel, conceptually:

```sh
docker buildx build \
  --secret id=debian_archive_key,src="$RT07_ARCHIVE_KEY_FILE" \
  --secret id=debian_security_key,src="$RT07_SECURITY_KEY_FILE" \
  ...
```

Illustrative only; not an authorized command. The final invocation must be reviewed against the pinned toolchain and Dockerfile before use.

The Dockerfile may consume these IDs only through `RUN --mount=type=secret` at the pinned targets. Mounts must not be copied, printed, uploaded or retained. Existing in-RUN hash checks remain mandatory. A secret mount does not replace source-byte preflight.

## 6. Cleanup and evidence

- Establish cleanup handling before creating temporary files; execute cleanup on success, failure, cancellation and interruption to the extent supported by runner lifecycle.
- Remove temporary files and clear shell variables immediately after BuildKit use. Runner ephemerality is defense in depth, not a cleanup substitute.
- Never upload the files or any containing directory.
- Evidence may contain secret names/IDs, expected byte lengths, expected/observed hashes and fingerprints, pass/fail, file-mode result, workflow/ref/run identity and cleanup outcome.
- Never record decoded bytes, Base64, temporary paths, environment dumps, process environments or raw output that could contain values.
- Failed/interrupted jobs cannot emit a success receipt.

## 7. Threat controls

| Threat | Required control |
|---|---|
| Wrong/stale bytes | Exact length, SHA-256 and primary fingerprint |
| Log exposure | No echo, xtrace, environment dump or value-bearing exception |
| Context inclusion | Temp directory outside checkout; explicit context separation |
| Image/layer persistence | Secret mount only; no COPY/ARG/ENV |
| Untrusted workflow ref | Protected Environment branch/ref restrictions and dedicated job |
| Artifact/cache leakage | No secret file/value in artifacts, caches or outputs |
| Partial preflight | Fail closed; build step unreachable |
| Cleanup failure | Job fails; no success hygiene claim |
| ID/target drift | Compare to §3 and Dockerfile; fail closed |

## 8. Later operational acceptance

A separately authorized, non-build preflight in the intended runner/Environment must demonstrate that both values are available only to the protected job; decoded lengths, hashes and fingerprints match; files are outside context with required permissions; no values/paths are emitted; and cleanup succeeds.

That preflight itself requires explicit authorization and must not invoke parser/frontend, download/install, build, provision, start containers or run runtime tests.

## 9. Status

**STATIC DESIGN ACCEPTED — OPERATIONAL DELIVERY OPEN.** No Environment or secret has been created or changed. No secret value has been accessed or transmitted. Package 3 remains REVIEW COMPLETE / NOT READY; HLA remains NOT BUILD-READY / BUILD NOT AUTHORIZED.
