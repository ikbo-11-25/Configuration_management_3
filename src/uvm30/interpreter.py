"""Load a binary file, execute it, and export a CSV memory window."""

import csv
from pathlib import Path

from uvm30.files import ensure_distinct, output_file
from uvm30.machine import Machine
from uvm30.memory import DataMemory, address_range


def dump_csv(memory: DataMemory, output: Path, addresses: range) -> None:
    """Write one decimal address and value per row in the selected range."""
    with output_file(output, "w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("address", "value"))
        for address in addresses:
            writer.writerow((address, memory.read(address)))


def interpret_file(binary: Path, output: Path, start: int, end: int) -> int:
    """Run a fresh machine and save its data memory after successful exit."""
    addresses = address_range(start, end)
    ensure_distinct(binary, output)
    machine = Machine()
    executed = machine.run(binary.read_bytes())
    dump_csv(machine.memory, output, addresses)
    return executed
