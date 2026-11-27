"""Translate machine fields to eight little-endian instruction bytes."""

from uvm30.isa import INSTRUCTION_BYTES, Instruction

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


def format_bytes(data: bytes) -> str:
    """Format one instruction as comma-separated 0xXX bytes."""
    return ", ".join(f"0x{byte:02X}" for byte in data)
