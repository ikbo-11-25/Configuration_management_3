"""Command-line entry point for the educational virtual machine."""

import argparse
import sys
from pathlib import Path

from uvm30.assembler import assemble_file
from uvm30.codec import format_bytes
from uvm30.errors import UvmError
from uvm30.isa import INSTRUCTION_BYTES


def make_parser() -> argparse.ArgumentParser:
    """Build the command-line argument parser for the assembler."""
    parser = argparse.ArgumentParser(description="Educational VM, variant 30")
    commands = parser.add_subparsers(dest="command", required=True)
    assembly = commands.add_parser("assemble", help="assemble a text file")
    assembly.add_argument("source", type=Path, help="UTF-8 assembly source")
    assembly.add_argument("binary", type=Path, help="binary output path")
    assembly.add_argument("--test", action="store_true",
                          help="print machine bytes for every instruction")
    assembly.add_argument("--ir", action="store_true",
                          help="print intermediate fields A, B, C, D")
    return parser


def run_assembler(args: argparse.Namespace) -> None:
    """Write machine code and print the requested diagnostics."""
    program, payload = assemble_file(args.source, args.binary)
    if args.ir:
        for instruction in program:
            print(instruction.describe())
    if args.test:
        for index in range(0, len(payload), INSTRUCTION_BYTES):
            print(format_bytes(payload[index:index + INSTRUCTION_BYTES]))
    print(f"Binary size: {len(payload)} bytes")


def main(argv: list[str] | None = None) -> int:
    """Run the requested command and report errors on stderr."""
    args = make_parser().parse_args(argv)
    try:
        run_assembler(args)
    except (UvmError, OSError, UnicodeError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
