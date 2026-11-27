"""File helpers shared by the assembler and interpreter."""

from contextlib import contextmanager
from pathlib import Path
from tempfile import NamedTemporaryFile

from uvm30.errors import UvmError


def ensure_distinct(source: Path, destination: Path) -> None:
    """Prevent a job from overwriting its own input, including aliases."""
    try:
        same_file = source.samefile(destination)
    except FileNotFoundError:
        same_file = source.resolve() == destination.resolve()
    if same_file:
        raise UvmError("input and output must be different files")


@contextmanager
def output_file(path: Path, mode: str, **options):
    """Replace the destination only after writing and closing succeed."""
    path.parent.mkdir(parents=True, exist_ok=True)
    stream = NamedTemporaryFile(mode=mode, dir=path.parent, prefix=".uvm30-",
                                delete=False, **options)
    temporary = Path(stream.name)
    try:
        with stream:
            yield stream
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
