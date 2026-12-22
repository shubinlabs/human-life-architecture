import unittest
from pathlib import Path

from check_rt07_preflight_workflow import (
    PREFLIGHT_PATH,
    FUTURE_BUILD_PATH,
    ENVIRONMENT_NAME,
    extract_embedded_verifier,
    validate_environment_allowlist,
    validate_workflow,
)


class RT07PreflightWorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.workflow = Path(PREFLIGHT_PATH).read_text(encoding="utf-8")
        cls.verifier = Path("scripts/p07/verify_rt07_secret_preflight.py").read_text(encoding="utf-8")

    def test_embedded_verifier_matches_module_byte_for_byte(self):
        self.assertEqual(extract_embedded_verifier(self.workflow), self.verifier)

    def test_verifier_drift_is_rejected(self):
        with self.assertRaises(AssertionError):
            validate_workflow(self.workflow, self.verifier + "# drift\n")

    def test_dispatch_is_manual_only_and_default_false(self):
        validate_workflow(self.workflow, self.verifier)
        self.assertIn("default: false", self.workflow)
        self.assertIn("workflow_dispatch:", self.workflow)

    def test_automatic_push_trigger_is_rejected(self):
        bad = self.workflow.replace("workflow_dispatch:", "push:\n  workflow_dispatch:", 1)
        with self.assertRaises(AssertionError):
            validate_workflow(bad, self.verifier)

    def test_secrets_are_bound_once_in_one_step(self):
        validate_workflow(self.workflow, self.verifier)
        self.assertEqual(self.workflow.count("${{ secrets."), 2)

    def test_extra_secret_reference_is_rejected(self):
        bad = self.workflow.replace("set +x", "echo ${{ secrets.EXTRA }}\n          set +x", 1)
        with self.assertRaises(AssertionError):
            validate_workflow(bad, self.verifier)

    def test_only_allowlisted_workflows_may_reference_environment(self):
        validate_environment_allowlist({PREFLIGHT_PATH: self.workflow})
        build = "jobs:\n  build:\n    environment:\n      name: " + ENVIRONMENT_NAME + "\n"
        validate_environment_allowlist({PREFLIGHT_PATH: self.workflow, FUTURE_BUILD_PATH: build})

    def test_unapproved_workflow_environment_reference_is_rejected(self):
        bad = "jobs:\n  docs:\n    environment:\n      name: " + ENVIRONMENT_NAME + "\n"
        with self.assertRaises(AssertionError):
            validate_environment_allowlist({PREFLIGHT_PATH: self.workflow, ".github/workflows/docs.yml": bad})

    def test_unrelated_github_pages_environment_is_not_a_secret_consumer(self):
        pages = "jobs:\\n  deploy:\\n    environment:\\n      name: github-pages\\n"
        validate_environment_allowlist({PREFLIGHT_PATH: self.workflow, ".github/workflows/static.yml": pages})

    def test_wrong_environment_name_is_rejected(self):
        bad = self.workflow.replace(ENVIRONMENT_NAME, "another-environment")
        with self.assertRaises(AssertionError):
            validate_workflow(bad, self.verifier)

    def test_checkout_or_external_actions_are_rejected(self):
        bad = self.workflow.replace("set +x", "uses: actions/checkout@v4\n          set +x", 1)
        with self.assertRaises(AssertionError):
            validate_workflow(bad, self.verifier)


if __name__ == "__main__":
    unittest.main()
