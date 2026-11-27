"""Command-line entry point for the educational virtual machine."""

import argparse
import sys
from pathlib import Path

from uvm30.assembler import assemble_file, parse_number
from uvm30.codec import format_bytes
from uvm30.demo import run_vectors
from uvm30.errors import UvmError
from uvm30.interpreter import interpret_file
from uvm30.isa import INSTRUCTION_BYTES


def address(text: str) -> int:
    """Read an address from the CLI and report malformed input as usage."""
    try:
        return parse_number(text)
    except UvmError as error:
        raise argparse.ArgumentTypeError(str(error)) from error


def make_parser() -> argparse.ArgumentParser:
    """Build command-line argument parsers for both tools."""
    parser = argparse.ArgumentParser(description="Educational VM, variant 30")
    commands = parser.add_subparsers(dest="command", required=True)
    assembly = commands.add_parser("assemble", help="assemble a text file")
    assembly.add_argument("source", type=Path, help="UTF-8 assembly source")
    assembly.add_argument("binary", type=Path, help="binary output path")
    assembly.add_argument("--test", action="store_true",
                          help="print machine bytes for every instruction")
    assembly.add_argument("--ir", action="store_true",
                          help="print intermediate fields A, B, C, D")
    assembly.set_defaults(handler=run_assembler)
    execution = commands.add_parser("interpret", help="execute a binary file")
    execution.add_argument("binary", type=Path, help="input binary file")
    execution.add_argument("dump", type=Path, help="CSV output path")
    execution.add_argument("start", type=address, help="first address")
    execution.add_argument("end", type=address, help="last address, inclusive")
    execution.set_defaults(handler=run_interpreter)
    demonstration = commands.add_parser("demo", help="run three vector demos")
    demonstration.add_argument("--output-dir", type=Path, default=Path("build"),
                               help="where to put the binaries and CSV dumps")
    demonstration.set_defaults(handler=run_demo)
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


def run_interpreter(args: argparse.Namespace) -> None:
    """Execute the binary and report the saved CSV path."""
    count = interpret_file(args.binary, args.dump, args.start, args.end)
    print(f"Executed {count} instructions. CSV dump: {args.dump}")


def run_demo(args: argparse.Namespace) -> None:
    """Run the vector demonstrations in the specified output directory."""
    run_vectors(args.output_dir)


def main(argv: list[str] | None = None) -> int:
    """Run the requested command and report errors on stderr."""
    args = make_parser().parse_args(argv)
    try:
        args.handler(args)
    except (UvmError, OSError, UnicodeError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
