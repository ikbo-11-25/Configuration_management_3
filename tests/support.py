"""Create temporary test directories inside the local project."""

import shutil
from contextlib import contextmanager
from pathlib import Path
from uuid import uuid4

PROJECT = Path(__file__).resolve().parents[1]


@contextmanager
def scratch_directory():
    """Provide a fresh workspace and remove only its own subdirectory."""
    root = PROJECT / ".test-work"
    root.mkdir(exist_ok=True)
    if root.resolve() != root:
        raise RuntimeError("test workspace must be a local directory")
    location = root / uuid4().hex
    location.mkdir()
    try:
        yield location
    finally:
        if location.resolve() != location:
            raise RuntimeError("test directory escaped its workspace")
        shutil.rmtree(location)
