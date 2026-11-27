"""Data memory with zero-initialized addressable 32-bit words."""

from uvm30.errors import UvmError
from uvm30.isa import ADDRESS_BITS

MIN_ADDRESS = 0
MAX_ADDRESS = (1 << ADDRESS_BITS) - 1
WORD_BYTES = 4
BITS_PER_BYTE = 8
MIN_WORD = 0
MAX_WORD = (1 << (WORD_BYTES * BITS_PER_BYTE)) - 1


def check_address(address: int) -> None:
    """Reject effective addresses outside the 24-bit memory range."""
    if not MIN_ADDRESS <= address <= MAX_ADDRESS:
        raise UvmError(f"memory address {address} is outside 0..{MAX_ADDRESS}")


def address_range(start: int, end: int) -> range:
    """Validate both ends and return an inclusive sequence of addresses."""
    check_address(start)
    check_address(end)
    if start > end:
        raise UvmError("dump start address must not exceed its end address")
    return range(start, end + 1)


class DataMemory:
    """Store only nonzero data words without allocating the entire range."""

    def __init__(self) -> None:
        """Create an initially empty sparse map of data cells."""
        self.cells: dict[int, int] = {}

    def read(self, address: int) -> int:
        """Return a data word, with zero for an unwritten cell."""
        check_address(address)
        return self.cells.get(address, MIN_WORD)

    def write(self, address: int, value: int) -> None:
        """Store an unsigned word or erase its entry if it equals zero."""
        check_address(address)
        if not MIN_WORD <= value <= MAX_WORD:
            raise UvmError(f"data word {value} is outside 0..{MAX_WORD}")
        if value:
            self.cells[address] = value
        else:
            self.cells.pop(address, None)
