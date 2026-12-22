# syntax=docker/dockerfile:1.7.1@sha256:a57df69d0ea827fb7266491f2813635de6f17269be881f696fbfdf2d83dda33e

FROM --platform=linux/arm64/v8 docker.io/library/python:3.13.18-slim-trixie@sha256:fef1bf0551bb3484ded65b80d46c43ac63aad610c92c162baccf0350554ece72 AS builder

ADD --checksum=sha256:e3aa959ca48bcc3da3ee44646f73dc10cb30558d266e55e302f88f742ac43072 \
  https://github.com/astral-sh/uv/releases/download/0.10.0/uv-aarch64-unknown-linux-gnu.tar.gz.sha256 \
  /tmp/uv.tar.gz.sha256
ADD --checksum=sha256:c300afd5f2d31df039fe6a26a2d68a76b62832098c272a43e1e74ab9efd4fbd7 \
  https://github.com/astral-sh/uv/releases/download/0.10.0/uv-aarch64-unknown-linux-gnu.tar.gz \
  /tmp/uv.tar.gz

RUN python - <<'PY'
import hashlib
import pathlib
import tarfile

archive = pathlib.Path("/tmp/uv.tar.gz")
sidecar = pathlib.Path("/tmp/uv.tar.gz.sha256")
expected_archive = "c300afd5f2d31df039fe6a26a2d68a76b62832098c272a43e1e74ab9efd4fbd7"
expected_sidecar = "e3aa959ca48bcc3da3ee44646f73dc10cb30558d266e55e302f88f742ac43072"

def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

assert digest(sidecar) == expected_sidecar, "uv sidecar digest mismatch"
assert sidecar.read_text(encoding="ascii").split()[0].lower() == expected_archive
assert digest(archive) == expected_archive, "uv archive digest mismatch"

with tarfile.open(archive, "r:gz") as bundle:
    members = [
        member for member in bundle.getmembers()
        if member.isfile() and pathlib.PurePosixPath(member.name).name == "uv"
        and member.mode & 0o111
    ]
    assert len(members) == 1, f"expected one executable uv member, got {len(members)}"
    source = bundle.extractfile(members[0])
    assert source is not None
    target = pathlib.Path("/usr/local/bin/uv")
    target.write_bytes(source.read())
    target.chmod(0o755)
PY

RUN /usr/local/bin/uv --version | grep -Fx 'uv 0.10.0'

WORKDIR /build
COPY pyproject.toml uv.lock ./
RUN UV_PROJECT_ENVIRONMENT=/opt/venv \
    /usr/local/bin/uv sync \
      --locked \
      --no-install-project \
      --no-build \
      --no-cache \
      --python /usr/local/bin/python3.13

FROM --platform=linux/arm64/v8 docker.io/library/python:3.13.18-slim-trixie@sha256:fef1bf0551bb3484ded65b80d46c43ac63aad610c92c162baccf0350554ece72 AS runtime

RUN --mount=type=secret,id=debian_archive_key,target=/run/secrets/debian-archive.asc,mode=0444,required=true \
    --mount=type=secret,id=debian_security_key,target=/run/secrets/debian-security.asc,mode=0444,required=true \
    --mount=type=bind,source=scripts/p07/assert_rt02_apt_plan.py,target=/run/p07/assert_rt02_apt_plan.py,ro \
    --mount=type=bind,source=docs/data-model/p07-workstreams/evidence/P07_RT02_BASE_AWARE_PACKAGE_MANIFEST_V1.json,target=/run/p07/package-manifest.json,ro \
    --mount=type=bind,source=docs/data-model/p07-workstreams/evidence/P07_RT02_BASE_AWARE_PACKAGE_MANIFEST_V1.json.sha256,target=/run/p07/package-manifest.json.sha256,ro \
    --mount=type=bind,source=docs/data-model/p07-workstreams/evidence/WS_C_RT02_BASE_AWARE_LIBPQ5_APT_SIMULATION_V1.json,target=/run/p07/source-evidence.json,ro \
    set -eu; \
    python /run/p07/assert_rt02_apt_plan.py --check-secret archive --secret-path /run/secrets/debian-archive.asc; \
    python /run/p07/assert_rt02_apt_plan.py --check-secret security --secret-path /run/secrets/debian-security.asc; \
    rm -f /etc/apt/sources.list; \
    rm -f /etc/apt/sources.list.d/*; \
    mkdir -p /etc/apt/sources.list.d; \
    printf '%s\n' \
      'deb [check-valid-until=no signed-by=/run/secrets/debian-archive.asc] https://snapshot.debian.org/archive/debian/20261219T084158Z/ trixie main' \
      'deb [check-valid-until=no signed-by=/run/secrets/debian-security.asc] https://snapshot.debian.org/archive/debian-security/20261219T084158Z/ trixie-security main' \
      > /etc/apt/sources.list.d/p07-snapshot.list; \
    apt-get update; \
    targets="$(python /run/p07/assert_rt02_apt_plan.py --manifest /run/p07/package-manifest.json --manifest-sha256 /run/p07/package-manifest.json.sha256 --source-evidence /run/p07/source-evidence.json --print-targets)"; \
    set -- $targets; \
    apt-get -s --no-install-recommends install "$@" > /tmp/p07-apt-simulation.txt 2>&1; \
    python /run/p07/assert_rt02_apt_plan.py --manifest /run/p07/package-manifest.json --manifest-sha256 /run/p07/package-manifest.json.sha256 --source-evidence /run/p07/source-evidence.json --simulation /tmp/p07-apt-simulation.txt; \
    apt-get install -y --no-install-recommends "$@"; \
    apt-get clean; \
    rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*; \
    rm -f /etc/apt/sources.list.d/p07-snapshot.list /tmp/p07-apt-simulation.txt; \
    test ! -e /etc/apt/sources.list.d/p07-snapshot.list

COPY --from=builder --chown=0:0 /opt/venv /opt/venv

ENV VIRTUAL_ENV=/opt/venv
ENV PATH=/opt/venv/bin:/usr/local/bin:/usr/bin:/bin
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app
USER 10001:10001
ENTRYPOINT ["/opt/venv/bin/python"]
