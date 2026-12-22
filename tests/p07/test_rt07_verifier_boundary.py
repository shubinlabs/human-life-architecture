import unittest

from check_rt07_verifier_boundary import validate_source


class RT07VerifierBoundaryTests(unittest.TestCase):
    def test_os_environ_is_allowed(self):
        validate_source("import os\nvalue = os.environ\n")

    def test_os_filesystem_apis_are_rejected(self):
        for attribute in ("open", "write", "execv", "fork", "spawnv", "remove"):
            with self.subTest(attribute=attribute):
                with self.assertRaises(AssertionError):
                    validate_source("import os\nos." + attribute + "('x')\n")

    def test_os_alias_is_rejected(self):
        with self.assertRaises(AssertionError):
            validate_source("import os\nfilesystem = os\n")

    def test_dynamic_os_lookup_is_rejected(self):
        with self.assertRaises(AssertionError):
            validate_source("import os\ngetattr(os, 'open')\n")

    def test_from_os_import_is_rejected(self):
        with self.assertRaises(AssertionError):
            validate_source("from os import environ\n")

    def test_subprocess_network_and_path_imports_are_rejected(self):
        for module in ("subprocess", "socket", "pathlib"):
            with self.subTest(module=module):
                with self.assertRaises(AssertionError):
                    validate_source("import " + module + "\n")

    def test_os_environment_nested_attribute_is_rejected(self):
        with self.assertRaises(AssertionError):
            validate_source("import os\nvalue = os.environ.path\n")


if __name__ == "__main__":
    unittest.main()
