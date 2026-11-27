"""Fetch, decode, and execute a program with separate code and data."""

from uvm30.codec import decode_instruction
from uvm30.errors import UvmError
from uvm30.isa import (
    INSTRUCTION_BYTES, LOAD, LOADI, REGISTER_BITS, STORE, Instruction,
)
from uvm30.memory import DataMemory

REGISTER_COUNT = 1 << REGISTER_BITS


class Machine:
    """Hold the data and registers independently of immutable program bytes."""

    def __init__(self) -> None:
        """Start with zeroed registers and data memory."""
        self.registers = [0] * REGISTER_COUNT
        self.memory = DataMemory()

    def execute(self, instruction: Instruction) -> None:
        """Execute one decoded constant, load, or store operation."""
        opcode = instruction.layout.opcode
        if opcode == LOADI:
            destination, value = instruction.operands
            self.registers[destination] = value
        elif opcode == LOAD:
            destination, address = instruction.operands
            self.registers[destination] = self.memory.read(address)
        elif opcode == STORE:
            source, offset, base = instruction.operands
            address = self.registers[base] + offset
            self.memory.write(address, self.registers[source])
        else:
            mnemonic = instruction.layout.mnemonic
            raise UvmError(f"unsupported operation {mnemonic}")

    def run(self, code: bytes) -> int:
        """Decode and execute each word until the instruction stream ends."""
        length = len(code)
        if length % INSTRUCTION_BYTES:
            message = f"program size must be a multiple of {INSTRUCTION_BYTES}"
            raise UvmError(f"{message} bytes, got {length}")
        for offset in range(0, length, INSTRUCTION_BYTES):
            chunk = code[offset:offset + INSTRUCTION_BYTES]
            try:
                self.execute(decode_instruction(chunk))
            except UvmError as error:
                number = offset // INSTRUCTION_BYTES + 1
                message = f"instruction {number} (byte {offset}): {error}"
                raise UvmError(message) from error
        return length // INSTRUCTION_BYTES
