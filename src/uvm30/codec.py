"""Translate between machine fields and eight little-endian bytes."""

from uvm30.errors import UvmError
from uvm30.isa import BY_OPCODE, INSTRUCTION_BYTES, OPCODE, Instruction

BYTE_ORDER = "little"


def encode_instruction(instruction: Instruction) -> bytes:
    """Pack nonoverlapping fields into an unsigned instruction word."""
    word = instruction.layout.opcode
    for field, value in zip(instruction.layout.fields, instruction.operands):
        word |= value << field.shift
    return word.to_bytes(INSTRUCTION_BYTES, BYTE_ORDER)


def encode_program(program: list[Instruction]) -> bytes:
    """Concatenate instruction words without a header or padding between."""
    return b"".join(encode_instruction(instruction)
                    for instruction in program)


def decode_instruction(data: bytes) -> Instruction:
    """Restore machine fields and reject unknown opcodes or padding bits."""
    if len(data) != INSTRUCTION_BYTES:
        raise UvmError(f"expected a {INSTRUCTION_BYTES}-byte instruction")
    word = int.from_bytes(data, BYTE_ORDER)
    opcode = word & OPCODE.mask
    layout = BY_OPCODE.get(opcode)
    if layout is None:
        raise UvmError(f"unknown opcode {opcode}")
    last_field = layout.fields[-1]
    if word >> (last_field.shift + last_field.width):
        raise UvmError("reserved instruction bits must be zero")
    operands = tuple((word >> field.shift) & field.mask
                     for field in layout.fields)
    return Instruction(layout, operands)


def format_bytes(data: bytes) -> str:
    """Format one instruction as comma-separated 0xXX bytes."""
    return ", ".join(f"0x{byte:02X}" for byte in data)
