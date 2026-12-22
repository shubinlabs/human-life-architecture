#!/usr/bin/env python3
"""In-memory, non-build verifier for the two pinned RT-07 public-key inputs.

This module intentionally uses only Python's standard library. It never writes
secret material to disk, invokes external commands, or emits supplied values.
"""
import base64
import binascii
import hashlib
import os
from types import MappingProxyType
from typing import NamedTuple


class ExpectedInput(NamedTuple):
    byte_length: int
    sha256: str
    fingerprint: str


class PreflightError(ValueError):
    """A sanitized verification failure; category never contains input data."""

    def __init__(self, category: str):
        self.category = category
        super().__init__(category)


EXPECTED_INPUTS = MappingProxyType({
    "RT07_DEBIAN_ARCHIVE_KEY_B64": ExpectedInput(
        11861,
        "6f1d277429dd7ffedcc6f8688a7ad9a458859b1139ffa026d1eeaadcbffb0da7",
        "04B54C3CDCA79751B16BC6B5225629DF75B188BD",
    ),
    "RT07_DEBIAN_SECURITY_KEY_B64": ExpectedInput(
        11873,
        "844c07d242db37f283afab9d5531270a0550841e90f9f1a9c3bd599722b808b7",
        "5E04A1E3223A19A20706E20F9904613D4CCE68C6",
    ),
})

_ARMOR_BEGIN = "-----BEGIN PGP PUBLIC KEY BLOCK-----"
_ARMOR_END = "-----END PGP PUBLIC KEY BLOCK-----"
_ALLOWED_PACKET_TAGS = {2, 6, 12, 13, 14, 17}


def _crc24(data: bytes) -> int:
    crc = 0xB704CE
    for octet in data:
        crc ^= octet << 16
        for _ in range(8):
            crc <<= 1
            if crc & 0x1000000:
                crc ^= 0x1864CFB
    return crc & 0xFFFFFF


def _decode_armor(armored: bytes) -> bytes:
    try:
        text = armored.decode("ascii")
    except UnicodeDecodeError as exc:
        raise PreflightError("armor") from exc

    lines = text.splitlines()
    if not lines or lines[0] != _ARMOR_BEGIN:
        raise PreflightError("armor")
    try:
        end_index = lines.index(_ARMOR_END, 1)
    except ValueError as exc:
        raise PreflightError("armor") from exc

    if any(line for line in lines[end_index + 1 :]):
        raise PreflightError("armor")

    separator = None
    for index in range(1, end_index):
        if lines[index] == "":
            separator = index
            break
        header = lines[index]
        if ":" not in header or any(ord(ch) < 32 or ord(ch) > 126 for ch in header):
            raise PreflightError("armor")
        name, value = header.split(":", 1)
        if not name or not name.replace("-", "").isalnum() or not value.startswith(" "):
            raise PreflightError("armor")
    if separator is None:
        raise PreflightError("armor")

    body_lines = lines[separator + 1 : end_index]
    if not body_lines:
        raise PreflightError("armor")

    checksum_text = None
    if body_lines[-1].startswith("="):
        checksum_text = body_lines.pop()[1:]
        if len(checksum_text) != 4:
            raise PreflightError("armor")

    if not body_lines or any(not line or len(line) > 76 for line in body_lines):
        raise PreflightError("armor")
    encoded = "".join(body_lines)
    try:
        payload = base64.b64decode(encoded.encode("ascii"), validate=True)
    except (UnicodeEncodeError, binascii.Error, ValueError) as exc:
        raise PreflightError("armor") from exc
    if base64.b64encode(payload).decode("ascii") != encoded:
        raise PreflightError("armor")

    if checksum_text is not None:
        try:
            checksum = base64.b64decode(checksum_text.encode("ascii"), validate=True)
        except (UnicodeEncodeError, binascii.Error, ValueError) as exc:
            raise PreflightError("armor") from exc
        if len(checksum) != 3 or int.from_bytes(checksum, "big") != _crc24(payload):
            raise PreflightError("armor")
    return payload


def _read_mpi(body: bytes, offset: int) -> int:
    if offset + 2 > len(body):
        raise PreflightError("packet")
    bit_length = int.from_bytes(body[offset : offset + 2], "big")
    offset += 2
    if bit_length == 0:
        raise PreflightError("packet")
    octet_length = (bit_length + 7) // 8
    end = offset + octet_length
    if end > len(body):
        raise PreflightError("packet")
    value = int.from_bytes(body[offset:end], "big")
    if value.bit_length() != bit_length:
        raise PreflightError("packet")
    return end


def _validate_v4_public_key_body(body: bytes) -> None:
    if len(body) < 6 or body[0] != 4:
        raise PreflightError("packet")
    algorithm = body[5]
    offset = 6

    if algorithm in (1, 2, 3):  # RSA
        offset = _read_mpi(body, offset)
        offset = _read_mpi(body, offset)
    elif algorithm == 17:  # DSA
        for _ in range(4):
            offset = _read_mpi(body, offset)
    elif algorithm in (16, 20):  # ElGamal
        for _ in range(3):
            offset = _read_mpi(body, offset)
    elif algorithm in (18, 19, 22):  # ECDH, ECDSA, legacy EdDSA
        if offset >= len(body):
            raise PreflightError("packet")
        oid_length = body[offset]
        offset += 1
        if oid_length == 0 or offset + oid_length > len(body):
            raise PreflightError("packet")
        offset += oid_length
        offset = _read_mpi(body, offset)
        if algorithm == 18:
            if offset >= len(body):
                raise PreflightError("packet")
            kdf_length = body[offset]
            offset += 1
            if kdf_length == 0 or offset + kdf_length > len(body):
                raise PreflightError("packet")
            offset += kdf_length
    else:
        raise PreflightError("packet")

    if offset != len(body):
        raise PreflightError("packet")


def _read_packet_length(data: bytes, offset: int, new_format: bool) -> tuple[int, int]:
    if offset >= len(data):
        raise PreflightError("packet")
    first = data[offset]
    offset += 1

    if new_format:
        if first < 192:
            return first, offset
        if first <= 223:
            if offset >= len(data):
                raise PreflightError("packet")
            length = ((first - 192) << 8) + data[offset] + 192
            return length, offset + 1
        if first == 255:
            if offset + 4 > len(data):
                raise PreflightError("packet")
            return int.from_bytes(data[offset : offset + 4], "big"), offset + 4
        # Partial body lengths are deliberately outside this narrow parser.
        raise PreflightError("packet")

    length_type = first & 0x03
    if length_type == 3:  # indeterminate old-format length
        raise PreflightError("packet")
    width = (1, 2, 4)[length_type]
    if offset + width > len(data):
        raise PreflightError("packet")
    return int.from_bytes(data[offset : offset + width], "big"), offset + width


def _parse_primary_fingerprint(packet_stream: bytes) -> str:
    packets = []
    offset = 0
    while offset < len(packet_stream):
        header = packet_stream[offset]
        offset += 1
        if not (header & 0x80):
            raise PreflightError("packet")

        new_format = bool(header & 0x40)
        if new_format:
            tag = header & 0x3F
        else:
            tag = (header >> 2) & 0x0F
        if tag not in _ALLOWED_PACKET_TAGS:
            raise PreflightError("packet")

        length, offset = _read_packet_length(packet_stream, offset, new_format)
        end = offset + length
        if end > len(packet_stream):
            raise PreflightError("packet")
        body = packet_stream[offset:end]
        offset = end
        packets.append((tag, body))

    if not packets or packets[0][0] != 6:
        raise PreflightError("packet")
    if sum(1 for tag, _ in packets if tag == 6) != 1:
        raise PreflightError("packet")

    primary_body = packets[0][1]
    _validate_v4_public_key_body(primary_body)
    for tag, body in packets[1:]:
        if tag == 14:
            _validate_v4_public_key_body(body)
        elif tag in (2, 12, 13, 17):
            if not body:
                raise PreflightError("packet")
        else:
            raise PreflightError("packet")

    if len(primary_body) > 0xFFFF:
        raise PreflightError("fingerprint")
    fingerprint_input = b"\x99" + len(primary_body).to_bytes(2, "big") + primary_body
    return hashlib.sha1(fingerprint_input).hexdigest().upper()


def verify_encoded_value(encoded_value: str, expected: ExpectedInput) -> None:
    """Verify one Base64 transport value without writing or returning key bytes."""
    if not isinstance(encoded_value, str) or not encoded_value:
        raise PreflightError("missing")
    max_encoded_length = 4 * ((expected.byte_length + 2) // 3)
    if len(encoded_value) > max_encoded_length:
        raise PreflightError("length")
    try:
        encoded_bytes = encoded_value.encode("ascii")
        decoded = base64.b64decode(encoded_bytes, validate=True)
    except (UnicodeEncodeError, binascii.Error, ValueError) as exc:
        raise PreflightError("base64") from exc
    if base64.b64encode(decoded) != encoded_bytes:
        raise PreflightError("base64")
    if len(decoded) != expected.byte_length:
        raise PreflightError("length")
    if hashlib.sha256(decoded).hexdigest() != expected.sha256:
        raise PreflightError("sha256")
    packet_stream = _decode_armor(decoded)
    fingerprint = _parse_primary_fingerprint(packet_stream)
    if fingerprint != expected.fingerprint:
        raise PreflightError("fingerprint")


def _verify_environment_with_expected_inputs(environ, expected_inputs) -> tuple[dict[str, str], bool]:
    """Private test seam; reject anything except the exact required input-name pair."""
    required_names = frozenset(EXPECTED_INPUTS)
    statuses = {name: "NOT VERIFIED" for name in EXPECTED_INPUTS}
    if frozenset(expected_inputs) != required_names:
        return statuses, False

    for name in EXPECTED_INPUTS:
        try:
            verify_encoded_value(environ.get(name), expected_inputs[name])
            statuses[name] = "PASS"
        except PreflightError as exc:
            statuses[name] = "FAIL (" + exc.category + ")"
        except Exception:
            statuses[name] = "NOT VERIFIED"
    return statuses, all(statuses[name] == "PASS" for name in EXPECTED_INPUTS)


def verify_environment(environ=None) -> tuple[dict[str, str], bool]:
    """Verify the fixed production pair; callers cannot replace expected pins."""
    source = os.environ if environ is None else environ
    return _verify_environment_with_expected_inputs(source, EXPECTED_INPUTS)


def main() -> int:
    statuses, passed = verify_environment()
    labels = {
        "RT07_DEBIAN_ARCHIVE_KEY_B64": "archive_key",
        "RT07_DEBIAN_SECURITY_KEY_B64": "security_key",
    }
    for name, status in statuses.items():
        print(labels[name] + ": " + status)
    if passed:
        print("overall: PASS — NON-BUILD SECRET PREFLIGHT ONLY")
        return 0
    outcome = "NOT VERIFIED" if "NOT VERIFIED" in statuses.values() else "FAIL"
    print("overall: " + outcome)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
