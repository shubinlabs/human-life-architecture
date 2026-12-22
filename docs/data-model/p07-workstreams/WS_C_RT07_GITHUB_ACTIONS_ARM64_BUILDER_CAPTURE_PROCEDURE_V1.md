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
printf '%s\\n' '=== runner ==='
printf 'RUNNER_OS=%s\\n' "${RUNNER_OS:-}"
printf 'RUNNER_ARCH=%s\\n' "${RUNNER_ARCH:-}"
printf 'RUNNER_ENVIRONMENT=%s\\n' "${RUNNER_ENVIRONMENT:-}"
printf 'ImageOS=%s\\n' "${ImageOS:-}"
printf 'ImageVersion=%s\\n' "${ImageVersion:-}"
printf 'GITHUB_RUN_ID=%s\\n' "${GITHUB_RUN_ID:-}"
printf 'GITHUB_RUN_ATTEMPT=%s\\n' "${GITHUB_RUN_ATTEMPT:-}"
printf 'GITHUB_JOB=%s\\n' "${GITHUB_JOB:-}"
uname -s
uname -m
uname -r
cat /etc/os-release

printf '%s\\n' '=== Docker context name ==='
docker context show

printf '%s\\n' '=== Docker client/server versions ==='
docker version

printf '%s\\n' '=== Buildx version ==='
docker buildx version

printf '%s\\n' '=== Existing builders ==='
docker buildx ls

printf '%s\\n' '=== Currently selected builder inspection (no --bootstrap) ==='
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
- `ubuntu-24.04-arm` proposed as the ARM64 runner label; exact runner instance not yet observed.
- Capture procedure defined; no capture workflow has been added or run.
- Docker Engine, Buildx, selected builder and BuildKit versions remain **NOT RECORDED**.
- Package 2 remains **OPEN**.
- Package 1 remains **OPEN** pending both exact external Debian key files and independent SHA-256/fingerprint checks.
- Overall remains **NOT BUILD-READY / BUILD NOT AUTHORIZED**.
- No build, image/frontend pull, package download/installation, provisioning, container startup, endpoint test, candidate load or benchmark is authorized by this document.
- Revision-007 remains **FROZEN / UNCHANGED**.
- HLA PR #86 remains Draft/Open/Unmerged; no merge or main-branch update is part of this procedure.

## 7. References

- GitHub-hosted runner labels and architecture: https://docs.github.com/en/actions/reference/runners/github-hosted-runners
- Choosing a runner for a job: https://docs.github.com/en/actions/how-tos/write-workflows/choose-where-workflows-run/choose-the-runner-for-a-job
- ARM64 runner image inventory (Docker and Docker Buildx listed among installed tools): https://github.com/actions/partner-runner-images/blob/main/images/arm-ubuntu-24-image.md
