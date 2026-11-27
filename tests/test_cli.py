"""End-to-end file, launcher, and vector behavior."""

import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO

from support import PROJECT, scratch_directory
from uvm30.__main__ import main


class CliTests(unittest.TestCase):
    """Run the normal CLI handlers and inspect their on-disk outputs."""

    def test_three_vector_outputs(self):
        """Assemble and execute each vector and check all eight CSV rows."""
        with scratch_directory() as destination, redirect_stdout(StringIO()):
            status = main(["demo", "--output-dir", str(destination)])
            self.assertEqual(status, 0)
            for name in ("sequence", "patterns", "boundaries"):
                with self.subTest(vector=name):
                    stem = f"vector-{name}"
                    reference = PROJECT / "examples" / "expected"
                    csv_file = destination / f"{stem}.csv"
                    expected = (reference / csv_file.name).read_bytes()
                    self.assertEqual(csv_file.read_bytes(), expected)
                    binary = destination / f"{stem}.bin"
                    self.assertEqual(binary.stat().st_size, 264)

    def test_dump_includes_endpoints_and_zero_cells(self):
        """Accept hexadecimal CLI addresses and write the inclusive range."""
        with scratch_directory() as location, redirect_stdout(StringIO()):
            asm = location / "spaces in name.asm"
            binary = location / "result.bin"
            dump = location / "result.csv"
            asm.write_text("loadi r0, 255\nstore [r1+256], r0\n",
                           encoding="utf-8")
            self.assertEqual(main(["assemble", str(asm), str(binary)]), 0)
            args = ["interpret", str(binary), str(dump), "0xFF", "0x101"]
            self.assertEqual(main(args), 0)
            self.assertEqual(dump.read_bytes(),
                             b"address,value\n255,0\n256,255\n257,0\n")

    def test_invalid_binary_preserves_dump(self):
        """A failed run leaves an existing output untouched."""
        with scratch_directory() as location, redirect_stderr(StringIO()):
            binary = location / "broken.bin"
            binary.write_bytes(b"broken")
            dump = location / "result.csv"
            dump.write_bytes(b"previous result")
            args = ["interpret", str(binary), str(dump), "0", "7"]
            self.assertEqual(main(args), 1)
            self.assertEqual(dump.read_bytes(), b"previous result")

    def test_reject_overwriting_input(self):
        """An input and output that name the same file are refused."""
        with scratch_directory() as location, redirect_stderr(StringIO()):
            source = location / "code.asm"
            source.write_bytes(b"loadi r2, 12\n")
            self.assertEqual(main(["assemble", str(source), str(source)]), 1)
            self.assertEqual(source.read_bytes(), b"loadi r2, 12\n")
