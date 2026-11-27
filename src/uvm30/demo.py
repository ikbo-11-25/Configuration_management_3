"""Assemble, execute, and verify the three in-place vector examples."""

from pathlib import Path

from uvm30.assembler import assemble_file
from uvm30.errors import UvmError
from uvm30.files import ensure_distinct
from uvm30.interpreter import interpret_file

EXAMPLES = Path(__file__).resolve().parents[2] / "examples"
VECTORS = ("vector-sequence", "vector-patterns", "vector-boundaries")
VECTOR_START = 512
VECTOR_LENGTH = 8
VECTOR_END = VECTOR_START + VECTOR_LENGTH - 1


def run_vectors(destination: Path) -> None:
    """Save each binary and dump, then compare the dump to its reference."""
    for name in VECTORS:
        source = EXAMPLES / f"{name}.asm"
        binary = destination / f"{name}.bin"
        dump = destination / f"{name}.csv"
        reference = EXAMPLES / "expected" / dump.name
        ensure_distinct(reference, dump)
        expected = reference.read_text(encoding="utf-8")
        _, payload = assemble_file(source, binary)
        executed = interpret_file(binary, dump, VECTOR_START, VECTOR_END)
        result = dump.read_text(encoding="utf-8")
        if result != expected:
            raise UvmError(f"{name}: {dump} differs from {reference}")
        print(f"{name}: {len(payload)} bytes, {executed} instructions")
        print(result.rstrip())
        print(f"Verified CSV: {dump}")
        print()
