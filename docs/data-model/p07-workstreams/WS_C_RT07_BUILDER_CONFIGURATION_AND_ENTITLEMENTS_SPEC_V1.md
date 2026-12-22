# WS-C — RT-07 Builder Configuration and Entitlements Evidence Specification

**Document ID:** P07-WS-C-RT07-BUILDER-CONFIGURATION-ENTITLEMENTS  
**Version:** 1.0.0 · **Date:** 2026-12-22  
**Status:** STATIC SPECIFICATION — NO BUILDER RECAPTURE PERFORMED

## 1. Purpose and boundary

Define the evidence contract for recapturing the actual selected GitHub-hosted ARM64 runner and Docker-driver builder inside a future, separately authorized build job. The accepted Package 2 capture is a compatibility baseline, not durable identity: GitHub-hosted runners are ephemeral and image/tool versions can change.

No capture command, builder inspection/mutation, bootstrap, frontend retrieval, parser invocation, download, installation, image build, provisioning, container startup or runtime test is performed or authorized. No merge or `main` change is authorized. Revision-007 remains FROZEN / UNCHANGED.

## 2. Accepted Package 2 baseline

- Run: https://github.com/shubinlabs/human-life-architecture/actions/runs/50938910229
- Capture commit: `dde1bc11bf767da5167f798c206fa80d9585b44b`
- Redacted record SHA-256: `c2cbe5c1a8e10e74f76c74e3039aa567c1258c0fe4306b14c4b91c3da339e5a5`
- Runner: `ubuntu-24.04-arm`, GitHub-hosted ARM64/aarch64, Ubuntu 24.04.5 LTS, image `ubuntu24-arm64` version `20261213.212.1`
- Docker CLI/Engine: `28.0.4`
- Buildx: `v0.39.1`, commit `334b63fe2bb0f0e89a8fd067704a0d113f57ec25`
- Selected builder: `default`, driver `docker`, node `default`
- BuildKit: `v0.20.2`, Engine-integrated; separate BuildKit image digest N/A for this driver
- Advertised ARM64 platform: `linux/arm64`; target remains `linux/arm64/v8`.

This is accepted for Package 2 only; it does not prove a future runner has the same identity/configuration.

## 3. Same-job capture requirement

Capture must run in the same job and on the same runner instance that would perform a future authorized build. A separate prior workflow, static CI runner, generic runner label or inferred profile is not a substitute.

Capture is read-only. It must not:
- use `docker buildx inspect --bootstrap`;
- create, select, switch, start, restart, update or remove a builder;
- install Docker, Buildx, BuildKit, plugins or helper packages;
- invoke Dockerfile frontend/parser validation;
- pull images/packages;
- run build, provisioning, container-start or runtime commands.

If Docker/Buildx is unavailable, driver differs, inspection would bootstrap/mutate state, or identity cannot be established read-only, stop. Do not repair or create an alternative builder.

## 4. Required redacted evidence record

Produce deterministic JSON with schema version, UTC timestamp, workflow provenance and explicit observation states.

| Domain | Required fields |
|---|---|
| Workflow provenance | Repository, workflow path/revision, event, ref, commit, run ID/attempt, job ID/name, action references pinned to immutable SHAs |
| Runner | Runner label, hosted/self-hosted class, image OS/version, OS release, kernel, architecture, image revision |
| Docker client | Version, API, Git commit, OS/architecture; no auth/config contents |
| Docker Engine | Server/API versions, Git commit, OS/architecture, security options and rootless indicator where observable |
| Docker context | Selected context name and endpoint transport/class only; redact hostnames, socket paths, usernames, certificates and metadata |
| Buildx | Exact version and commit |
| Selected builder | Name, driver, redacted driver options, node names/status |
| BuildKit | Version per node; image digest only where a separate BuildKit image exists |
| Platforms | Per-node advertised platforms and compatibility with `linux/arm64/v8` |
| Configuration | Relevant non-secret effective settings and source, where safely observable; otherwise `NOT_EXPOSED` |
| Entitlements | Configured daemon allow-list if observable; future invocation allow-list; requested entitlements |
| Provenance | Canonical redacted JSON SHA-256, capture method/version, redaction rules and artifact reference |

Every field uses one state:
- `OBSERVED` — obtained directly from a documented read-only source;
- `NOT_EXPOSED` — not safely available through this driver/interface;
- `NOT_APPLICABLE` — genuinely inapplicable, with rationale;
- `MISSING` — required evidence absent; hard failure.

Never convert `NOT_EXPOSED`, `MISSING` or parse errors into a presumed safe/default value.

## 5. Docker-driver configuration and entitlement limitation

For the accepted `docker` driver, BuildKit is integrated with Docker Engine. Ordinary Buildx inspection does not expose a complete effective BuildKit configuration document.

- Record selected driver and exact Buildx/BuildKit versions.
- Collect only bounded, non-secret Engine fields from read-only structured output.
- Mark BuildKit configuration and daemon entitlement allow-list `NOT_EXPOSED` if no safe authoritative source exists.
- Do not read/publish raw daemon config, Docker contexts, credential stores, environment dumps, certificates or socket metadata.
- Absence from partial output is not evidence that an entitlement is disabled.
- The future build command defaults to no `--allow` entitlements. Any requested entitlement requires separate authorization and an authoritative match against the daemon allow-list before execution.

If a required security property cannot be established from safe read-only evidence, comparison is INCOMPLETE and the build gate stops. Do not switch drivers to obtain telemetry.

## 6. Comparison and fail-closed decision

| Dimension | Rule |
|---|---|
| Runner | GitHub-hosted ARM64; approved runner family |
| OS/image revision | Record exact value; unreviewed change requires owner review |
| Docker CLI/Engine | Exact versions/API; drift requires explicit acceptance |
| Buildx/BuildKit | Exact version/commit; drift requires explicit acceptance |
| Driver | Must remain accepted `docker` driver unless separately approved |
| Node/platform | Selected node advertises ARM64 and supports fixed target |
| Endpoint | Approved transport class; sensitive endpoint details redacted |
| Configuration | Security-relevant drift reviewed; unknown required values fail closed |
| Entitlements | No implicit/unreviewed entitlement; empty requested allow-list unless separately authorized |
| Workflow provenance | Authorized repository/ref/commit/workflow revision/run attempt |

Outcomes:
- `MATCH`: all required evidence observed and policy-compatible;
- `DRIFT`: observed value differs from accepted baseline/policy;
- `INCOMPLETE`: required evidence missing, ambiguous or not safely observable;
- `NOT_RUN`: no in-job capture authorized/performed.

Only MATCH may proceed to a separate owner-controlled build authorization gate. MATCH or CI success does not authorize a build.

## 7. Integrity and redaction

- Serialize canonical redacted JSON with stable key ordering and normalized values; hash canonical bytes with SHA-256.
- Persist only redacted record and digest as an approved evidence object.
- Never persist raw command output, credentials, environment variables, context metadata, endpoint host/path, certificates, tokens or secret values.
- Bind record to exact workflow run, attempt, source commit and workflow-file revision.
- A future receipt must refer to the same-job identity record/digest, not only historical Package 2 evidence.

## 8. Ordering with secret delivery

The builder recapture must finish before Environment secret values are exposed:
1. workflow provenance/ref gate;
2. read-only runner/builder capture;
3. fail-closed baseline/configuration/entitlement comparison;
4. only after MATCH, enter protected GitHub Environment and run secret preflight;
5. stop unless separate explicit build authorization exists.

Static CI and capture-only workflows must never reference the protected Environment.

## 9. Status

**SPECIFICATION COMPLETE — IN-JOB RECAPTURE OPEN.** No recapture/configuration inspection was run. Package 2 remains CLOSED — OWNER ACCEPTED for historical capture only. Future in-job evidence remains open. Package 3 remains REVIEW COMPLETE / NOT READY; HLA remains NOT BUILD-READY / BUILD NOT AUTHORIZED.
