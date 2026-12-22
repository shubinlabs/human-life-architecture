# P-07 RT-07 — GitHub Actions ARM64 Builder Identity Capture Procedure

**Document ID:** P07-RT07-GHA-BUILDER-CAPTURE-PROCEDURE  
**Version:** 1.0.0  
**Date:** 2026-12-22  
**Status:** STATIC PROCEDURE — NOT EXECUTED — BUILDER IDENTITY NOT RECORDED  
**Related register:** `WS_C_RT07_EXTERNAL_INPUTS_AND_BUILDER_IDENTITY_REGISTER_V1.md`  
**Scope:** Read-only capture specification for a future GitHub-hosted ARM64 Actions runner. No workflow was added or run by this document.

## 1. Owner direction and proposed runner profile

The owner selected **GitHub Actions** as the intended build environment.

For the fixed HLA target `linux/arm64/v8`, the proposed GitHub-hosted runner label is:

- `ubuntu-24.04-arm`
- Linux / ARM64
- GitHub-hosted ephemeral runner VM
- Docker Engine's pre-existing default Buildx builder, expected driver `docker`

The runner label is a proposed execution profile, not a claim that a specific runner or builder has already been observed. GitHub documents `ubuntu-24.04-arm` as an ARM64 runner label. The exact runner image revision and installed Docker/Buildx versions must be captured from the actual run; they must not be inferred from public software inventories.

**Important lifecycle property:** GitHub-hosted runners are ephemeral. A captured runner instance is evidence about that run only. A future build must capture and validate the identity again in the same job immediately before any separately authorized build operation. It must not rely solely on a previous runner's transient builder name or endpoint.

## 2. Capture-only workflow constraints

A future capture job must:

1. use `runs-on: ubuntu-24.04-arm`;
2. use only runner-preinstalled tools; no `setup-buildx`, Docker installation, package manager, installer, action or helper that downloads tooling;
3. use no Docker/Buildx setup action and no cache action;
4. avoid `docker buildx create`, `docker buildx use`, `docker buildx rm`, `docker context use`, service containers and daemon lifecycle commands;
5. never pass `--bootstrap`;
6. run only the read-only commands in §3;
7. fail closed if Docker Engine or the selected builder is unavailable, if the runner is not ARM64, or if the selected builder driver is not `docker`;
8. publish only a redacted identity record; never publish credentials, auth configuration, environment dumps, secret values, raw context metadata or full unredacted endpoints.

Do not add `sudo systemctl start docker`, `dockerd`, `service docker start`, `docker pull`, `docker build`, `docker buildx build`, `buildctl build`, `docker run`, APT, uv, pip, npm or other installation commands. If a required service is not already available, stop and report the missing prerequisite.

The capture job must not attempt to repair its environment.

## 3. Read-only command sequence

Run these commands in order, without adding bootstrap or state-changing flags:

```sh
printf '%s\n' '=== runner ==='
printf 'RUNNER_OS=%s\n' "${RUNNER_OS:-}"
printf 'RUNNER_ARCH=%s\n' "${RUNNER_ARCH:-}"
printf 'RUNNER_ENVIRONMENT=%s\n' "${RUNNER_ENVIRONMENT:-}"
printf 'ImageOS=%s\n' "${ImageOS:-}"
printf 'ImageVersion=%s\n' "${ImageVersion:-}"
printf 'GITHUB_RUN_ID=%s\n' "${GITHUB_RUN_ID:-}"
printf 'GITHUB_RUN_ATTEMPT=%s\n' "${GITHUB_RUN_ATTEMPT:-}"
printf 'GITHUB_JOB=%s\n' "${GITHUB_JOB:-}"
uname -s
uname -m
uname -r
cat /etc/os-release

printf '%s\n' '=== Docker context name ==='
docker context show

printf '%s\n' '=== Docker client/server versions ==='
docker version

printf '%s\n' '=== Buildx version ==='
docker buildx version

printf '%s\n' '=== Existing builders ==='
docker buildx ls

printf '%s\n' '=== Currently selected builder inspection (no --bootstrap) ==='
docker buildx inspect
```

Do not dump the complete process environment. Do not run `docker context inspect` as a raw log command: endpoint metadata may contain sensitive values. If endpoint detail is required, extract only the endpoint scheme/class and redact host-specific or credential-bearing components before recording it.

The inspection command intentionally omits a builder name and `--bootstrap`: it reports the currently selected builder without switching builders or requesting BuildKit startup. If the command reports that startup/bootstrap is required, stop; do not retry with `--bootstrap`.

## 4. Required redacted capture record

Record these fields from the actual run:

| Field | Capture rule |
|---|---|
| Capture time | UTC timestamp |
| GitHub run | Run ID, attempt, workflow/job identifiers |
| Runner | `RUNNER_OS`, `RUNNER_ARCH`, `RUNNER_ENVIRONMENT`, `ImageOS`, `ImageVersion` |
| Host OS | Distribution/version, kernel, `uname -m` |
| Architecture gate | Must resolve to ARM64 (`aarch64`/equivalent) |
| Docker context | Context name; endpoint scheme/class only, redacted |
| Docker CLI | Exact client version |
| Docker Engine | Exact server version; command must succeed |
| Buildx | Exact `docker buildx version` output |
| Selected builder | Exact name and selected marker from `docker buildx ls` |
| Driver | Must be `docker` for this profile |
| Endpoint | Redacted endpoint class; no credentials or sensitive host values |
| Builder node | Node name, status and advertised platforms |
| BuildKit | Version reported by `docker buildx inspect` |
| BuildKit image digest | `N/A — docker driver uses Engine-integrated BuildKit`; do not invent a separate image digest |
| Target platform | Must include `linux/arm64/v8` or an explicitly equivalent ARM64 platform |
| Configuration | Only non-secret configuration/entitlement fields actually reported |
| Evidence integrity | SHA-256 of the redacted record; retention/artifact reference |

If the selected driver is not `docker`, do not inspect or start an alternative builder as part of this procedure. Mark the profile nonconforming and request a separate design decision. A `docker-container` driver may require a BuildKit container image and startup/pull, which is outside this capture boundary.

## 5. Acceptance and interpretation

Package 2 may be submitted for owner review only when:

- the capture ran on the selected GitHub-hosted ARM64 runner label;
- all read-only commands completed without bootstrap or state changes;
- Docker client/server, Buildx and BuildKit versions are explicit;
- the currently selected builder, driver, endpoint class, node and supported platforms are explicit;
- the driver is `docker` and the ARM64 target is supported;
- the redacted record is hashed and read back.

A successful capture documents one ephemeral runner instance; it does not freeze GitHub's runner image or guarantee identical versions on later runs. Before any future separately authorized build, the same job must repeat the capture and compare its runner image/toolchain identity against the owner-accepted profile. Any drift is a stop condition pending review.

The capture workflow itself must not contain a build step, Dockerfile parser/frontend validation, image pull, package-index/archive access, package installation, provisioning, container startup, endpoint test, candidate data load or benchmark.

## 6. Current status

- GitHub Actions selected by owner.
- `ubuntu-24.04-arm` observed as the ARM64 runner label in successful capture run `50938910229`; runner image `ubuntu24-arm64` version `20261213.212.1`. This is evidence for that ephemeral run only.
- Capture-only workflow added and successfully executed; see §8. The workflow uses no actions, setup steps, package manager, installer, image pull or build.
- Docker Engine, Buildx, selected builder and BuildKit identity captured; pending owner acceptance (see §8).
- Package 2 evidence is **CAPTURED — PENDING OWNER ACCEPTANCE**; do not close until the owner reviews the recorded profile.
- Package 1 remains **OPEN** pending both exact external Debian key files and independent SHA-256/fingerprint checks.
- Overall remains **NOT BUILD-READY / BUILD NOT AUTHORIZED**.
- No build, image/frontend pull, package download/installation, provisioning, container startup, endpoint test, candidate load or benchmark is authorized by this document.
- Revision-007 remains **FROZEN / UNCHANGED**.
- HLA PR #86 remains Draft/Open/Unmerged; no merge or main-branch update is part of this procedure.

## 7. References

- GitHub-hosted runner labels and architecture: https://docs.github.com/en/actions/reference/runners/github-hosted-runners
- Choosing a runner for a job: https://docs.github.com/en/actions/how-tos/write-workflows/choose-where-workflows-run/choose-the-runner-for-a-job
- ARM64 runner image inventory (Docker and Docker Buildx listed among installed tools): https://github.com/actions/partner-runner-images/blob/main/images/arm-ubuntu-24-image.md


## 8. Actual read-only capture evidence — 2026-12-22

**Result:** PASS — capture completed on the intended GitHub-hosted ARM64 runner.  
**Workflow run:** [50938910229](https://github.com/shubinlabs/human-life-architecture/actions/runs/50938910229)  
**Capture commit:** `dde1bc11bf767da5167f798c206fa80d9585b44b`  
**Captured record SHA-256:** `c2cbe5c1a8e10e74f76c74e3039aa567c1258c0fe4306b14c4b91c3da339e5a5`  
**Capture timestamp:** `2026-12-22T00:50:36Z`

### Observed identity

| Field | Captured value |
|---|---|
| Runner label | `ubuntu-24.04-arm` |
| Runner environment | `github-hosted` |
| Runner architecture | `ARM64` / `aarch64` |
| OS | Ubuntu 24.04.5 LTS |
| Runner image | `ubuntu24-arm64`, version `20261213.212.1` |
| Kernel | `7.0.0-1020-azure` |
| Docker context | `default` |
| Endpoint transport | `unix`; host/path intentionally redacted |
| Docker CLI | `28.0.4`, API `1.48`, Git commit `b8034c0` |
| Docker Engine | `28.0.4`, API `1.48`, minimum API `1.24`, Git commit `6430e49` |
| Buildx | `v0.39.1`, commit `334b63fe2bb0f0e89a8fd067704a0d113f57ec25` |
| Selected builder | `default` |
| Driver | `docker` |
| Node | `default`, status `running` at capture |
| BuildKit | `v0.20.2` |
| BuildKit image digest | N/A — Docker driver uses Engine-integrated BuildKit |
| Advertised platforms | `linux/arm64`, `linux/arm/v7`, `linux/arm/v6` |
| Required target | `linux/arm64/v8`; ARM64 capability advertised as `linux/arm64` |

The record intentionally omits endpoint host/path and raw Docker context metadata. The builder was already selected and available; the capture did not start, bootstrap, create, switch or modify it.

### Execution boundary

- The workflow contains one job and one inline Python standard-library capture step; no checkout/setup/install actions are used.
- The commands are read-only: runner metadata, `docker context show/inspect --format` (scheme only), `docker version`, `docker buildx version`, `docker buildx ls`, and `docker buildx inspect` without `--bootstrap`.
- No image pull, Dockerfile parser/frontend validation, package-index/archive download, package installation, provisioning, build, container launch, endpoint test, candidate load or benchmark was run.
- Two early capture attempts failed closed because the parser initially expected a top-level BuildKit field; the parser was corrected to read the node-level BuildKit version. The final capture passed. These failures did not change the builder or runner.
- The existing PR static-contract workflow also ran automatically on the PR update; it is separate from this capture and does not constitute a build or runtime test.

### Status and acceptance

Package 2 now has complete read-only identity evidence and is **PENDING OWNER ACCEPTANCE**, not automatically closed. GitHub-hosted runners are ephemeral; the recorded image/tool versions identify this captured instance only. Any future separately authorized build must repeat and compare identity in the same job before build operations.

Package 1 remains OPEN pending the exact two Debian key files and independent hash/fingerprint verification. Package 3 remains NOT STARTED until Packages 1 and 2 are formally closed. Overall remains **NOT BUILD-READY / BUILD NOT AUTHORIZED**. Revision-007 remains FROZEN / UNCHANGED.
