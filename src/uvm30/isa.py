"""Instruction formats and the validated intermediate representation."""

from dataclasses import dataclass

from uvm30.errors import UvmError

INSTRUCTION_BYTES = 8
REGISTER_BITS = 7
ADDRESS_BITS = 24
CONSTANT_BITS = 23
OFFSET_BITS = 10
MIN_FIELD_VALUE = 0

LOADI = 1
LOAD = 4
STORE = 5
BSWAP = 6


@dataclass(frozen=True)
class Field:
    """Describe the name, lowest bit, width, and role of one operand."""

    name: str
    shift: int
    width: int
    role: str

    @property
    def mask(self) -> int:
        """Return the largest value representable by this field."""
        return (1 << self.width) - 1


@dataclass(frozen=True)
class Format:
    """Describe an opcode and the ordered fields following it."""

    mnemonic: str
    opcode: int
    fields: tuple[Field, ...]


OPCODE = Field("A", 0, 3, "opcode")
REGISTER_B = Field("B", 3, REGISTER_BITS, "register")
CONSTANT_C = Field("C", 10, CONSTANT_BITS, "constant")
ADDRESS_C = Field("C", 10, ADDRESS_BITS, "address")
OFFSET_C = Field("C", 10, OFFSET_BITS, "offset")
REGISTER_D = Field("D", 20, REGISTER_BITS, "register")
REGISTER_C = Field("C", 10, REGISTER_BITS, "register")
OFFSET_D = Field("D", 17, OFFSET_BITS, "offset")

FORMATS = (
    Format("loadi", LOADI, (REGISTER_B, CONSTANT_C)),
    Format("load", LOAD, (REGISTER_B, ADDRESS_C)),
    Format("store", STORE, (REGISTER_B, OFFSET_C, REGISTER_D)),
    Format("bswap", BSWAP, (REGISTER_B, REGISTER_C, OFFSET_D)),
)
BY_NAME = {layout.mnemonic: layout for layout in FORMATS}
BY_OPCODE = {layout.opcode: layout for layout in FORMATS}


@dataclass(frozen=True)
class Instruction:
    """Store an opcode format and its operands in field order."""

    layout: Format
    operands: tuple[int, ...]

    def __post_init__(self) -> None:
        """Reject the wrong number of operands or values outside a field."""
        fields = self.layout.fields
        if len(fields) != len(self.operands):
            raise UvmError(f"{self.layout.mnemonic}: wrong number of fields")
        for field, value in zip(fields, self.operands):
            if not MIN_FIELD_VALUE <= value <= field.mask:
                message = f"{field.name} ({field.role}) must be 0..{field.mask}"
                raise UvmError(f"{self.layout.mnemonic}: {message}")

    def describe(self) -> str:
        """Display A, B, C, and D values as in the specification."""
        parts = [f"A={self.layout.opcode}"]
        parts.extend(f"{field.name}={value}"
                     for field, value in zip(self.layout.fields, self.operands))
        return ", ".join(parts)
