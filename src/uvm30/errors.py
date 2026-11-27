"""Errors that can be presented directly to a command-line user."""


class UvmError(ValueError):
    """Report an invalid source, instruction, memory address, or option."""
