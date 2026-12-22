import base64
import hashlib
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "p07"))

from verify_rt07_secret_preflight import (  # noqa: E402
    ExpectedInput,
    PreflightError,
    _crc24,
    verify_encoded_value,
    verify_environment,
    _verify_environment_with_expected_inputs,
)


def mpi(value):
    bit_length = value.bit_length()
    return bit_length.to_bytes(2, "big") + value.to_bytes((bit_length + 7) // 8, "big")


def rsa_public_key_body(seed=1):
    modulus = (1 << 511) | (0x123456789ABCDEF + seed)
    exponent = 65537
    return b"\x04" + (1700000000 + seed).to_bytes(4, "big") + b"\x01" + mpi(modulus) + mpi(exponent)


def packet(tag, body):
    header = bytes([0xC0 | tag])
    length = len(body)
    if length < 192:
        encoded_length = bytes([length])
    elif length < 8384:
        adjusted = length - 192
        encoded_length = bytes([(adjusted >> 8) + 192, adjusted & 0xFF])
    else:
        encoded_length = b"\xff" + length.to_bytes(4, "big")
    return header + encoded_length + body


def armor(packet_stream, checksum=True):
    encoded = base64.b64encode(packet_stream).decode("ascii")
    lines = [encoded[i : i + 64] for i in range(0, len(encoded), 64)]
    if checksum:
        crc = _crc24(packet_stream).to_bytes(3, "big")
        lines.append("=" + base64.b64encode(crc).decode("ascii"))
    return (
        "-----BEGIN PGP PUBLIC KEY BLOCK-----\n"
        "Version: Synthetic Test Fixture\n"
        "\n"
        + "\n".join(lines)
        + "\n-----END PGP PUBLIC KEY BLOCK-----\n"
    ).encode("ascii")


def fixture():
    primary = rsa_public_key_body()
    subkey = rsa_public_key_body(2)
    stream = b"".join(
        [
            packet(6, primary),
            packet(13, b"Synthetic RT-07 test identity"),
            packet(2, b"synthetic-signature-packet"),
            packet(14, subkey),
            packet(2, b"synthetic-subkey-signature"),
        ]
    )
    raw = armor(stream)
    fingerprint = hashlib.sha1(b"\x99" + len(primary).to_bytes(2, "big") + primary).hexdigest().upper()
    expected = ExpectedInput(len(raw), hashlib.sha256(raw).hexdigest(), fingerprint)
    return base64.b64encode(raw).decode("ascii"), expected


class RT07SecretPreflightVerifierTests(unittest.TestCase):
    def assert_category(self, encoded, expected, category):
        with self.assertRaises(PreflightError) as caught:
            verify_encoded_value(encoded, expected)
        self.assertEqual(caught.exception.category, category)

    def expected_for(self, raw, fingerprint=None):
        return ExpectedInput(
            len(raw),
            hashlib.sha256(raw).hexdigest(),
            fingerprint or hashlib.sha1(
                b"\x99" + len(rsa_public_key_body()).to_bytes(2, "big") + rsa_public_key_body()
            ).hexdigest().upper(),
        )

    def test_synthetic_valid_key_passes(self):
        encoded, expected = fixture()
        verify_encoded_value(encoded, expected)

    def synthetic_pair(self):
        encoded, expected = fixture()
        return (
            {
                "RT07_DEBIAN_ARCHIVE_KEY_B64": encoded,
                "RT07_DEBIAN_SECURITY_KEY_B64": encoded,
            },
            {
                "RT07_DEBIAN_ARCHIVE_KEY_B64": expected,
                "RT07_DEBIAN_SECURITY_KEY_B64": expected,
            },
        )

    def test_synthetic_pair_both_pass(self):
        environ, expected = self.synthetic_pair()
        statuses, passed = _verify_environment_with_expected_inputs(environ, expected)
        self.assertTrue(passed)
        self.assertEqual(set(statuses), set(expected))
        self.assertEqual(set(statuses.values()), {"PASS"})

    def test_missing_archive_value_fails_pair(self):
        environ, expected = self.synthetic_pair()
        del environ["RT07_DEBIAN_ARCHIVE_KEY_B64"]
        statuses, passed = _verify_environment_with_expected_inputs(environ, expected)
        self.assertFalse(passed)
        self.assertEqual(statuses["RT07_DEBIAN_ARCHIVE_KEY_B64"], "FAIL (missing)")
        self.assertNotEqual(set(statuses.values()), {"PASS"})

    def test_missing_security_value_fails_pair(self):
        environ, expected = self.synthetic_pair()
        del environ["RT07_DEBIAN_SECURITY_KEY_B64"]
        statuses, passed = _verify_environment_with_expected_inputs(environ, expected)
        self.assertFalse(passed)
        self.assertEqual(statuses["RT07_DEBIAN_SECURITY_KEY_B64"], "FAIL (missing)")
        self.assertNotEqual(set(statuses.values()), {"PASS"})

    def test_one_valid_one_invalid_fails_pair(self):
        environ, expected = self.synthetic_pair()
        environ["RT07_DEBIAN_SECURITY_KEY_B64"] = "%%%invalid%%%"
        statuses, passed = _verify_environment_with_expected_inputs(environ, expected)
        self.assertFalse(passed)
        self.assertEqual(statuses["RT07_DEBIAN_ARCHIVE_KEY_B64"], "PASS")
        self.assertEqual(statuses["RT07_DEBIAN_SECURITY_KEY_B64"], "FAIL (base64)")

    def test_empty_expected_mapping_cannot_pass(self):
        environ, _ = self.synthetic_pair()
        statuses, passed = _verify_environment_with_expected_inputs(environ, {})
        self.assertFalse(passed)
        self.assertEqual(set(statuses), {
            "RT07_DEBIAN_ARCHIVE_KEY_B64", "RT07_DEBIAN_SECURITY_KEY_B64"
        })
        self.assertEqual(set(statuses.values()), {"NOT VERIFIED"})

    def test_one_entry_expected_mapping_cannot_pass(self):
        environ, expected = self.synthetic_pair()
        statuses, passed = _verify_environment_with_expected_inputs(
            environ, {"RT07_DEBIAN_ARCHIVE_KEY_B64": expected["RT07_DEBIAN_ARCHIVE_KEY_B64"]}
        )
        self.assertFalse(passed)
        self.assertEqual(set(statuses), {
            "RT07_DEBIAN_ARCHIVE_KEY_B64", "RT07_DEBIAN_SECURITY_KEY_B64"
        })
        self.assertEqual(set(statuses.values()), {"NOT VERIFIED"})

    def test_production_entry_point_does_not_accept_expected_pins_argument(self):
        with self.assertRaises(TypeError):
            verify_environment({}, {})

    def test_missing_value_fails(self):
        _, expected = fixture()
        self.assert_category("", expected, "missing")

    def test_invalid_base64_fails(self):
        _, expected = fixture()
        self.assert_category("%%%not-base64%%%", expected, "base64")

    def test_oversized_transport_is_rejected_before_decode(self):
        _, expected = fixture()
        self.assert_category("A" * 100000, expected, "length")

    def test_valid_armored_key_without_optional_crc_passes(self):
        primary = rsa_public_key_body()
        raw = armor(packet(6, primary), checksum=False)
        fingerprint = hashlib.sha1(
            b"\x99" + len(primary).to_bytes(2, "big") + primary
        ).hexdigest().upper()
        expected = ExpectedInput(len(raw), hashlib.sha256(raw).hexdigest(), fingerprint)
        verify_encoded_value(base64.b64encode(raw).decode("ascii"), expected)

    def test_noncanonical_base64_fails(self):
        encoded, expected = fixture()
        self.assert_category(encoded[:-1] + "\n", expected, "base64")

    def test_wrong_byte_length_fails_before_hash(self):
        encoded, expected = fixture()
        shorter = base64.b64encode(base64.b64decode(encoded)[:-1]).decode("ascii")
        self.assert_category(shorter, expected, "length")

    def test_wrong_sha256_fails(self):
        encoded, expected = fixture()
        wrong = ExpectedInput(expected.byte_length, "0" * 64, expected.fingerprint)
        self.assert_category(encoded, wrong, "sha256")

    def test_malformed_armor_fails(self):
        _, expected = fixture()
        raw = b"not an armored public key"
        malformed = base64.b64encode(raw).decode("ascii")
        self.assert_category(malformed, self.expected_for(raw), "armor")

    def test_invalid_armor_checksum_fails(self):
        encoded, expected = fixture()
        raw = base64.b64decode(encoded)
        text = raw.decode("ascii")
        checksum_line = next(line for line in text.splitlines() if line.startswith("="))
        altered_raw = text.replace(checksum_line, "=AAAA").encode("ascii")
        altered_expected = ExpectedInput(
            len(altered_raw), hashlib.sha256(altered_raw).hexdigest(), expected.fingerprint
        )
        self.assert_category(base64.b64encode(altered_raw).decode("ascii"), altered_expected, "armor")

    def test_missing_primary_packet_fails(self):
        raw = armor(packet(13, b"identity-without-primary"))
        self.assert_category(
            base64.b64encode(raw).decode("ascii"), self.expected_for(raw), "packet"
        )

    def test_multiple_primary_packets_fail(self):
        stream = packet(6, rsa_public_key_body()) + packet(6, rsa_public_key_body(2))
        raw = armor(stream)
        self.assert_category(
            base64.b64encode(raw).decode("ascii"), self.expected_for(raw), "packet"
        )

    def test_unsupported_packet_tag_fails(self):
        stream = packet(6, rsa_public_key_body()) + packet(11, b"literal-data")
        raw = armor(stream)
        self.assert_category(
            base64.b64encode(raw).decode("ascii"), self.expected_for(raw), "packet"
        )

    def test_partial_packet_length_fails_closed(self):
        raw = armor(bytes([0xC6, 224, 0]))
        self.assert_category(
            base64.b64encode(raw).decode("ascii"), self.expected_for(raw), "packet"
        )

    def test_truncated_packet_fails(self):
        raw = armor(bytes([0xC6, 40]) + b"short")
        self.assert_category(
            base64.b64encode(raw).decode("ascii"), self.expected_for(raw), "packet"
        )

    def test_malformed_rsa_mpi_fails(self):
        malformed_body = b"\x04" + (1700000000).to_bytes(4, "big") + b"\x01\x00\x10\x01"
        raw = armor(packet(6, malformed_body))
        self.assert_category(
            base64.b64encode(raw).decode("ascii"), self.expected_for(raw), "packet"
        )

    def test_wrong_primary_fingerprint_fails(self):
        encoded, expected = fixture()
        wrong = ExpectedInput(expected.byte_length, expected.sha256, "F" * 40)
        self.assert_category(encoded, wrong, "fingerprint")

    def test_old_indeterminate_packet_length_fails(self):
        raw = armor(bytes([0x80 | (6 << 2) | 3]) + b"\x03" + rsa_public_key_body())
        self.assert_category(
            base64.b64encode(raw).decode("ascii"), self.expected_for(raw), "packet"
        )

    def test_unexpected_nonempty_trailing_armor_data_fails(self):
        encoded, expected = fixture()
        raw = base64.b64decode(encoded) + b"unexpected\n"
        altered_expected = ExpectedInput(
            len(raw), hashlib.sha256(raw).hexdigest(), expected.fingerprint
        )
        self.assert_category(base64.b64encode(raw).decode("ascii"), altered_expected, "armor")


if __name__ == "__main__":
    unittest.main()
