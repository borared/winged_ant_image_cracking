"""Helpers to convert between bytes and individual bits (MSB first)."""
from typing import Iterable, Iterator


def bytes_to_bits(data: bytes) -> Iterator[int]:
    """Yield each bit of ``data``, most significant bit first."""
    for byte in data:
        for shift in range(7, -1, -1):
            yield (byte >> shift) & 1


def bits_to_bytes(bits: Iterable[int]) -> bytes:
    """Pack an iterable of bits (MSB first) into bytes. Length must be a multiple of 8."""
    out = bytearray()
    current = 0
    count = 0
    for bit in bits:
        current = (current << 1) | (bit & 1)
        count += 1
        if count == 8:
            out.append(current)
            current = 0
            count = 0
    if count:
        raise ValueError("Bit count is not a multiple of 8")
    return bytes(out)
