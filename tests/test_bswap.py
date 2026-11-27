"""ALU checks for the full data width and indexed memory operands."""

import unittest
from pathlib import Path

from uvm30.assembler import parse_program
from uvm30.codec import encode_program
from uvm30.errors import UvmError
from uvm30.machine import Machine, swap_bytes
from uvm30.memory import MAX_ADDRESS

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class BswapTests(unittest.TestCase):
    """Verify byte reversal and that an instruction writes a register."""

    def test_fixed_width(self):
        """Reverse four bytes, including leading and trailing zeros."""
        expected = {
            0: 0,
            1: 0x01000000,
            0x12345678: 0x78563412,
            0x0000ABCD: 0xCDAB0000,
            0xFFFFFFFF: 0xFFFFFFFF,
        }
        for value, result in expected.items():
            with self.subTest(value=value):
                self.assertEqual(swap_bytes(value), result)
                self.assertEqual(swap_bytes(result), value)

    def test_register_destination(self):
        """Read from the indexed cell and leave that cell unchanged."""
        machine = Machine()
        machine.registers[49] = 1000
        machine.memory.write(1258, 0xAABBCCDD)
        code = bytes.fromhex("8E 45 05 02 00 00 00 00")
        machine.run(code)
        self.assertEqual(machine.registers[81], 0xDDCCBBAA)
        self.assertEqual(machine.memory.read(1258), 0xAABBCCDD)

    def test_out_of_range_address(self):
        """An invalid computed address fails before writing the register."""
        machine = Machine()
        machine.registers[1] = MAX_ADDRESS
        code = encode_program(parse_program("bswap r2, [r1+1]"))
        with self.assertRaisesRegex(UvmError, "memory address"):
            machine.run(code)
        self.assertEqual(machine.registers[2], 0)

    def test_demo_program(self):
        """Swap a word and then restore it while retaining both results."""
        source = (EXAMPLES / "bswap.asm").read_text(encoding="utf-8")
        machine = Machine()
        machine.run(encode_program(parse_program(source)))
        words = [machine.memory.read(addr) for addr in range(303, 306)]
        self.assertEqual(words, [0x123456, 0x56341200, 0x123456])
