"""Assembler tests for specification operands, numbers, and syntax."""

import unittest
from pathlib import Path

from uvm30.assembler import parse_program
from uvm30.errors import UvmError

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class AssemblerTests(unittest.TestCase):
    """Exercise valid syntax and diagnostics on invalid operands."""

    def test_reference_fields(self):
        """All four instructions match the handout's field values."""
        text = (EXAMPLES / "spec.asm").read_text(encoding="utf-8")
        fields = [instruction.describe() for instruction in parse_program(text)]
        self.assertEqual(fields, [
            "A=1, B=121, C=916",
            "A=4, B=83, C=311",
            "A=5, B=8, C=572, D=67",
            "A=6, B=49, C=81, D=258",
        ])

    def test_hex_and_comments(self):
        """Accept case, hex, optional spaces, and semicolon comments."""
        text = "; first\n\nLOADI R1, 0XFF ; second\nBSWAP r2, [r1+0xA]"
        self.assertEqual([item.operands for item in parse_program(text)],
                         [(1, 255), (1, 2, 10)])

    def test_operand_limits(self):
        """The largest valid fields fit, and the next values fail."""
        valid = ("loadi r127, 8388607\nload r127, [16777215]\n"
                 "store [r127+1023], r127\nbswap r127, [r127+1023]")
        self.assertEqual(len(parse_program(valid)), 4)
        invalid = ("loadi r128, 0", "loadi r0, 8388608",
                   "load r1, [16777216]", "store [r1+1024], r0",
                   "bswap r1, [r0+1024]")
        for line in invalid:
            with self.subTest(line=line):
                with self.assertRaisesRegex(UvmError, r"line 2: .*must be"):
                    parse_program(f"\n{line}")

    def test_invalid_syntax(self):
        """Unsupported commands and invalid operand shapes are diagnosed."""
        invalid = ("halt", "loadi r0", "loadi r0, -1", "load r1, 10",
                   "store [r0], r1", "bswap r2, [r0+2], r1")
        for line in invalid:
            with self.subTest(line=line):
                with self.assertRaisesRegex(UvmError, r"line 1:"):
                    parse_program(line)
