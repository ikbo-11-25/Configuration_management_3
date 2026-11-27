"""Parse assembly text into instructions in machine field order."""

import re
from pathlib import Path

from uvm30.codec import encode_program
from uvm30.errors import UvmError
from uvm30.files import ensure_distinct, output_file
from uvm30.isa import BY_NAME, Instruction

DECIMAL = r"[0-9]+"
NUMBER = rf"(?:0[xX][0-9a-fA-F]+|{DECIMAL})"
REGISTER = re.compile(rf"r({DECIMAL})")
NUMBER_PATTERN = re.compile(NUMBER)
DIRECT = re.compile(rf"\[\s*({NUMBER})\s*\]")
INDEXED = re.compile(rf"\[\s*(r{DECIMAL})\s*\+\s*({NUMBER})\s*\]")
OPERAND_COUNT = 2


def parse_number(text: str) -> int:
    """Parse an unsigned decimal or 0x-prefixed hexadecimal integer."""
    if not NUMBER_PATTERN.fullmatch(text):
        raise UvmError(f"expected an unsigned number, got {text!r}")
    base = 16 if text.lower().startswith("0x") else 10
    try:
        return int(text, base)
    except ValueError as error:
        raise UvmError(f"invalid integer {text!r}") from error


def register(text: str) -> int:
    """Read the number of an assembly register."""
    match = REGISTER.fullmatch(text)
    if match is None:
        raise UvmError(f"expected a register, got {text!r}")
    return parse_number(match.group(1))


def direct_address(text: str) -> int:
    """Read a constant memory address written as [address]."""
    match = DIRECT.fullmatch(text)
    if match is None:
        raise UvmError(f"expected [address], got {text!r}")
    return parse_number(match.group(1))


def indexed_address(text: str) -> tuple[int, int]:
    """Read [register + offset] as the base register and displacement."""
    match = INDEXED.fullmatch(text)
    if match is None:
        raise UvmError(f"expected [register + offset], got {text!r}")
    base, offset = match.groups()
    return register(base), parse_number(offset)


def machine_operands(mnemonic: str, first: str, second: str) -> tuple[int, ...]:
    """Reorder readable assembly operands to the fields B, C, and D."""
    if mnemonic == "loadi":
        return register(first), parse_number(second)
    if mnemonic == "load":
        return register(first), direct_address(second)
    if mnemonic == "store":
        base, offset = indexed_address(first)
        return register(second), offset, base
    base, offset = indexed_address(second)
    return base, register(first), offset


def parse_instruction(line: str) -> Instruction:
    """Read a mnemonic and two comma-separated operands from one line."""
    parts = line.lower().split(maxsplit=1)
    if not parts:
        raise UvmError("expected an instruction")
    mnemonic, *arguments = parts
    layout = BY_NAME.get(mnemonic)
    if layout is None:
        raise UvmError(f"unknown mnemonic {mnemonic!r}")
    operands = arguments[0].split(",") if arguments else ()
    if len(operands) != OPERAND_COUNT:
        raise UvmError(f"{mnemonic}: expected two comma-separated operands")
    first, second = (operand.strip() for operand in operands)
    return Instruction(layout, machine_operands(mnemonic, first, second))


def parse_program(source: str) -> list[Instruction]:
    """Parse instructions, skipping blank lines and semicolon comments."""
    result = []
    for number, original in enumerate(source.splitlines(), start=1):
        line = original.partition(";")[0].strip()
        if not line:
            continue
        try:
            result.append(parse_instruction(line))
        except UvmError as error:
            raise UvmError(f"line {number}: {error}") from error
    return result


def assemble_file(source: Path, destination: Path):
    """Assemble a UTF-8 source and write the binary only on success."""
    ensure_distinct(source, destination)
    try:
        program = parse_program(source.read_text(encoding="utf-8-sig"))
    except UvmError as error:
        raise UvmError(f"{source}: {error}") from error
    payload = encode_program(program)
    with output_file(destination, "wb") as stream:
        stream.write(payload)
    return program, payload
