"""Binary encoding checks against the bytes printed in the specification."""

import unittest
from pathlib import Path

from uvm30.assembler import parse_program
from uvm30.codec import encode_instruction, encode_program

REFERENCE = Path(__file__).resolve().parents[1] / "examples" / "spec.asm"
SPEC_WORDS = (
    "C9 53 0E 00 00 00 00 00",
    "9C DE 04 00 00 00 00 00",
    "45 F0 38 04 00 00 00 00",
    "8E 45 05 02 00 00 00 00",
)


class CodecTests(unittest.TestCase):
    """Validate byte layout, including the bit above bit 31."""

    def test_spec_instruction_bytes(self):
        """Each word has exactly the eight reference bytes."""
        source = REFERENCE.read_text(encoding="utf-8")
        program = parse_program(source)
        self.assertEqual([encode_instruction(item) for item in program],
                         [bytes.fromhex(line) for line in SPEC_WORDS])

    def test_spec_binary(self):
        """The complete binary concatenates the four reference words."""
        source = REFERENCE.read_text(encoding="utf-8")
        result = encode_program(parse_program(source))
        self.assertEqual(result, bytes.fromhex(" ".join(SPEC_WORDS)))
        self.assertEqual(len(result), 32)

    def test_high_address_and_constant_bits(self):
        """High immediate and address bits occupy the fifth byte."""
        program = parse_program("loadi r0, 0x400000\nload r0, [0x800000]")
        expected = bytes.fromhex(
            "01 00 00 00 01 00 00 00 04 00 00 00 02 00 00 00"
        )
        self.assertEqual(encode_program(program), expected)
