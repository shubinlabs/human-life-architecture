from pathlib import Path
import unittest


SPEC = Path(
    "docs/data-model/p07-workstreams/"
    "WS_C_RT07_GITHUB_ACTIONS_ENVIRONMENT_PROTECTION_STATIC_SPEC_V1.md"
)


class RT07EnvironmentProtectionSpecTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = SPEC.read_text(encoding="utf-8")

    def test_name_remains_proposed_not_owner_confirmed(self):
        self.assertIn("`rt07-build-secrets`", self.source)
        self.assertIn("Proposed; owner confirmation still required", self.source)
        self.assertIn("has **not** been separately confirmed", self.source)

    def test_single_environment_two_consumers(self):
        self.assertIn("Exactly two consumer jobs are permitted", self.source)
        self.assertIn(".github/workflows/p07-rt07-secret-preflight.yml", self.source)
        self.assertIn(".github/workflows/p07-rt07-build.yml", self.source)
        self.assertIn("No additional workflow references the protected Environment.", self.source)

    def test_deployment_policy_is_explicit_main_only(self):
        self.assertIn("Selected branches and tags", self.source)
        self.assertIn("Branch pattern: exactly `main`", self.source)
        self.assertIn("Tag patterns: none", self.source)
        self.assertIn("Do not use **No restriction**", self.source)
        self.assertIn("Do not use **Protected branches only**", self.source)

    def test_single_owner_reviewer_policy_is_not_fabricated(self):
        self.assertIn("no Required reviewers configured", self.source)
        self.assertIn("Do not invent or nominate a reviewer", self.source)
        self.assertIn("Prevent self-review is not applicable", self.source)

    def test_creation_precedes_merge_and_dispatch(self):
        self.assertIn("Do not merge the workflow or dispatch it while the Environment is absent", self.source)
        self.assertIn("workflow referencing a nonexistent Environment can cause GitHub to create that Environment automatically", self.source)
        self.assertIn("Four independent operational decisions", self.source)
        self.assertIn("No secret inventory or value was accessed", self.source)


if __name__ == "__main__":
    unittest.main()
