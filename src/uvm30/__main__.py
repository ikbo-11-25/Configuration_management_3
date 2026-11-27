"""Command-line entry point for the educational virtual machine."""

import argparse
import sys
from pathlib import Path

from uvm30.assembler import parse_program
from uvm30.errors import UvmError


def make_parser() -> argparse.ArgumentParser:
    """Build the command-line argument parser for the assembler."""
    parser = argparse.ArgumentParser(description="Educational VM, variant 30")
    commands = parser.add_subparsers(dest="command", required=True)
    assembly = commands.add_parser("assemble", help="parse an assembly file")
    assembly.add_argument("source", type=Path, help="UTF-8 assembly source")
    assembly.add_argument("binary", type=Path, help="future binary output")
    assembly.add_argument("--test", action="store_true",
                          help="print intermediate fields A, B, C, D")
    return parser


def main(argv: list[str] | None = None) -> int:
    """Parse the source file and show intermediate fields in test mode."""
    args = make_parser().parse_args(argv)
    try:
        program = parse_program(args.source.read_text(encoding="utf-8-sig"))
        if args.test:
            for instruction in program:
                print(instruction.describe())
        else:
            print(f"Parsed {len(program)} instructions.")
    except (UvmError, OSError, UnicodeError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
