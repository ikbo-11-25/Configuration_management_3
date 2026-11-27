"""Interpreter tests for decoding, memory operations, and bad inputs."""

import unittest
from pathlib import Path

from uvm30.assembler import parse_program
from uvm30.codec import decode_instruction, encode_program
from uvm30.errors import UvmError
from uvm30.machine import Machine
from uvm30.memory import MAX_ADDRESS, DataMemory, address_range

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class InterpreterTests(unittest.TestCase):
    """Check decoding and the effects of the fetch/decode/execute loop."""

    def test_decoder_reference(self):
        """Decode store and bswap reference bytes into their exact fields."""
        store = decode_instruction(bytes.fromhex("45 F0 38 04 00 00 00 00"))
        bswap = decode_instruction(bytes.fromhex("8E 45 05 02 00 00 00 00"))
        self.assertEqual(store.describe(), "A=5, B=8, C=572, D=67")
        self.assertEqual(bswap.describe(), "A=6, B=49, C=81, D=258")

    def test_copy_array(self):
        """The interpreter copies each cell and preserves all source values."""
        source = (EXAMPLES / "copy.asm").read_text(encoding="utf-8")
        machine = Machine()
        machine.run(encode_program(parse_program(source)))
        original = [machine.memory.read(addr) for addr in range(100, 104)]
        copied = [machine.memory.read(addr) for addr in range(200, 204)]
        self.assertEqual(original, [23, 256, 0, 0x123456])
        self.assertEqual(copied, original)
        self.assertEqual(machine.memory.read(204), 0)

    def test_malformed_binary(self):
        """Truncated words, invalid opcodes, and reserved bits are errors."""
        bad_binaries = [(b"\x01", "multiple of 8"),
                        (b"\x00" * 8, "instruction 1 .*unknown opcode"),
                        (b"\x01" + b"\x00" * 6 + b"\x01",
                         "instruction 1 .*reserved")]
        for binary, message in bad_binaries:
            with self.subTest(binary=binary):
                with self.assertRaisesRegex(UvmError, message):
                    Machine().run(binary)

    def test_store_out_of_range(self):
        """A computed address beyond the memory limit cannot wrap to zero."""
        machine = Machine()
        machine.registers[2] = MAX_ADDRESS
        code = encode_program(parse_program("store [r2+1], r1"))
        with self.assertRaisesRegex(UvmError, "memory address 16777216"):
            machine.run(code)

    def test_bounds(self):
        """The last address is valid and both dump endpoints are included."""
        memory = DataMemory()
        memory.write(MAX_ADDRESS, 5)
        self.assertEqual(memory.read(MAX_ADDRESS), 5)
        self.assertEqual(list(address_range(7, 9)), [7, 8, 9])
        for start, end in ((9, 7), (0, MAX_ADDRESS + 1), (-1, 0)):
            with self.subTest(start=start, end=end):
                with self.assertRaises(UvmError):
                    address_range(start, end)
