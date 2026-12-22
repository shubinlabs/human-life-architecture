#!/usr/bin/env python3
"""Static guard for the RT-07 no-checkout secret-preflight workflow proposal."""
import re
from pathlib import Path

PREFLIGHT_PATH = ".github/workflows/p07-rt07-secret-preflight.yml"
FUTURE_BUILD_PATH = ".github/workflows/p07-rt07-build.yml"
ENVIRONMENT_NAME = "rt07-build-secrets"
ALLOWED_ENVIRONMENT_WORKFLOW_PATHS = {PREFLIGHT_PATH, FUTURE_BUILD_PATH}
SECRET_NAMES = (
    "RT07_DEBIAN_ARCHIVE_KEY_B64",
    "RT07_DEBIAN_SECURITY_KEY_B64",
)


def extract_embedded_verifier(workflow_source: str) -> str:
    lines = workflow_source.splitlines()
    starts = [i for i, line in enumerate(lines) if line.strip() == "python3 - <<'PY'"]
    if len(starts) != 1:
        raise AssertionError("expected exactly one Python verifier heredoc")
    start = starts[0] + 1
    ends = [i for i in range(start, len(lines)) if lines[i].strip() == "PY"]
    if len(ends) != 1:
        raise AssertionError("expected exactly one heredoc terminator")
    body = lines[start:ends[0]]
    if body and body[-1] == "          ":
        body = body[:-1]  # drop the YAML block-scalar separator blank line
    if not body or any(not line.startswith("          ") for line in body):
        raise AssertionError("verifier heredoc indentation is not canonical")
    return "\n".join(line[10:] for line in body) + "\n"


def validate_workflow(workflow_source: str, verifier_source: str) -> None:
    embedded = extract_embedded_verifier(workflow_source)
    if embedded != verifier_source:
        raise AssertionError("embedded verifier differs from tested module")

    required = (
        "on:\n  workflow_dispatch:",
        "type: boolean",
        "default: false",
        "inputs.owner_approved == true && github.ref == 'refs/heads/main'",
        "runs-on: ubuntu-24.04",
        "timeout-minutes: 5",
        "permissions: {}",
        "name: " + ENVIRONMENT_NAME,
        "set +x",
        "shell: bash",
    )
    for item in required:
        if item not in workflow_source:
            raise AssertionError("missing workflow invariant: " + item)

    for trigger in ("push:", "pull_request:", "schedule:", "workflow_run:", "workflow_call:"):
        if re.search(r"(?m)^  " + re.escape(trigger), workflow_source):
            raise AssertionError("automatic or alternate trigger is disallowed")

    if len(re.findall(r"(?m)^  [a-zA-Z0-9_-]+:$", workflow_source.split("jobs:", 1)[1].split("steps:", 1)[0])) != 1:
        raise AssertionError("workflow must contain exactly one job")
    if len(re.findall(r"(?m)^      - name:", workflow_source)) != 1:
        raise AssertionError("workflow must contain exactly one step")
    if len(re.findall(r"(?m)^        env:$", workflow_source)) != 1:
        raise AssertionError("secrets must be mapped in exactly one step environment")
    if len(re.findall(r"(?m)^        run: \|$", workflow_source)) != 1:
        raise AssertionError("workflow must contain exactly one run step")

    for secret in SECRET_NAMES:
        expected = "          " + secret + ": ${{ secrets." + secret + " }}"
        if workflow_source.count(expected) != 1:
            raise AssertionError("secret must be mapped exactly once in the consuming step")
    if workflow_source.count("${{ secrets.") != len(SECRET_NAMES):
        raise AssertionError("unexpected secret reference")

    outer = workflow_source.replace(embedded, "")
    forbidden = (
        "uses:", "checkout", "upload-artifact", "artifact:", "cache:",
        "outputs:", "docker", "buildx", "buildkit", "apt-get",
        "curl ", "wget ", "pip install", "git ",
    )
    lower = outer.lower()
    for token in forbidden:
        if token.lower() in lower:
            raise AssertionError("forbidden workflow operation: " + token)

    if re.search(r"(?m)^    env:$", workflow_source):
        raise AssertionError("job-level secret/environment mapping is disallowed")
    if workflow_source.count("environment:") != 1:
        raise AssertionError("exactly one protected Environment reference is required")


def _protected_environment_reference_count(source: str) -> int:
    patterns = (
        r"(?m)^    environment:\\s*\\n      name:\\s*" + re.escape(ENVIRONMENT_NAME) + r"\\s*$",
        r"(?m)^    environment:\\s*" + re.escape(ENVIRONMENT_NAME) + r"\\s*$",
        r"(?m)^    environment:\\s*\\{[^}]*name:\\s*" + re.escape(ENVIRONMENT_NAME),
    )
    return sum(len(re.findall(pattern, source)) for pattern in patterns)


def validate_environment_allowlist(workflow_sources: dict[str, str]) -> None:
    references = []
    for path, source in workflow_sources.items():
        count = _protected_environment_reference_count(source)
        if not count:
            continue
        if path not in ALLOWED_ENVIRONMENT_WORKFLOW_PATHS:
            raise AssertionError("unauthorized workflow references protected Environment: " + path)
        if count != 1:
            raise AssertionError("workflow may reference protected Environment only once: " + path)
        references.append(path)

    if PREFLIGHT_PATH not in references:
        raise AssertionError("dedicated preflight workflow must reference protected Environment")


def main() -> int:
    workflow_path = Path(PREFLIGHT_PATH)
    verifier_path = Path("scripts/p07/verify_rt07_secret_preflight.py")
    workflow_source = workflow_path.read_text(encoding="utf-8")
    verifier_source = verifier_path.read_text(encoding="utf-8")
    workflow_sources = {}
    for path in sorted(Path(".github/workflows").glob("*.yml")) + sorted(Path(".github/workflows").glob("*.yaml")):
        workflow_sources[path.as_posix()] = path.read_text(encoding="utf-8")

    validate_workflow(workflow_source, verifier_source)
    validate_environment_allowlist(workflow_sources)
    print("RT-07 preflight workflow guard: PASS (no-checkout, one secret step, source sync, Environment allowlist)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
