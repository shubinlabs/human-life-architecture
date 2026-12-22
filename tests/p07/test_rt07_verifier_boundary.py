import unittest

from check_rt07_verifier_boundary import validate_source


class RT07VerifierBoundaryTests(unittest.TestCase):
    def test_exact_from_import_allowlist_is_accepted(self):
        validate_source("from types import MappingProxyType\\nfrom typing import NamedTuple\\n")

    def test_wildcard_from_import_is_rejected(self):
        with self.assertRaises(AssertionError):
            validate_source("from typing import *\\n")

    def test_unlisted_symbol_from_allowed_module_is_rejected(self):
        with self.assertRaises(AssertionError):
            validate_source("from types import SimpleNamespace\\n")

    def test_dynamic_introspection_is_rejected(self):
        for expression in ("vars(os)", "globals()", "locals()", "__builtins__"):
            with self.subTest(expression=expression):
                with self.assertRaises(AssertionError):
                    validate_source("import os\\n" + expression + "\\n")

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
