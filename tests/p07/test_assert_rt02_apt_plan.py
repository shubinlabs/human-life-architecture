import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "p07"))
from assert_rt02_apt_plan import validate_simulation

EXPECTED = {
    "libcom-err2": "1.47.2-3+b12",
    "libgssapi-krb5-2": "1.21.3-5+deb13u2",
    "libk5crypto3": "1.21.3-5+deb13u2",
    "libkeyutils1": "1.6.3-6",
    "libkrb5-3": "1.21.3-5+deb13u2",
    "libkrb5support0": "1.21.3-5+deb13u2",
    "libldap2": "2.6.10+dfsg-1",
    "libpq5": "17.12-0+deb13u1",
    "libsasl2-2": "2.1.28+dfsg1-9",
    "libsasl2-modules-db": "2.1.28+dfsg1-9",
}


def simulation(packages=None, summary="0 upgraded, 10 newly installed, 0 to remove and 0 not upgraded."):
    packages = EXPECTED if packages is None else packages
    lines = ["Reading package lists...", "Building dependency tree..."]
    lines.extend(f"Inst {name} ({version} Debian:13.3/stable [arm64])" for name, version in sorted(packages.items()))
    lines.append(summary)
    return "\n".join(lines) + "\n"


class AptPlanTests(unittest.TestCase):
    def test_exact_manifest_delta_passes(self):
        validate_simulation(simulation(), EXPECTED)

    def test_changed_version_fails(self):
        altered = dict(EXPECTED)
        altered["libpq5"] = "17.12-0+deb13u9"
        with self.assertRaisesRegex(ValueError, "version_mismatch"):
            validate_simulation(simulation(altered), EXPECTED)

    def test_extra_package_fails(self):
        altered = dict(EXPECTED)
        altered["unexpected-runtime-lib"] = "1.0"
        with self.assertRaisesRegex(ValueError, "solver drift|extra"):
            validate_simulation(simulation(altered), EXPECTED)

    def test_upgrade_or_removal_summary_fails(self):
        with self.assertRaisesRegex(ValueError, "solver drift"):
            validate_simulation(
                simulation(summary="1 upgraded, 9 newly installed, 0 to remove and 0 not upgraded."),
                EXPECTED,
            )

    def test_explicit_removal_action_fails(self):
        with self.assertRaisesRegex(ValueError, "removal action"):
            validate_simulation(simulation() + "Remv old-package [1.0]\n", EXPECTED)

    def test_architecture_suffix_is_normalized(self):
        text = simulation().replace("Inst libpq5 ", "Inst libpq5:arm64 ")
        validate_simulation(text, EXPECTED)


if __name__ == "__main__":
    unittest.main()
