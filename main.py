#!/usr/bin/env python3
"""Publish the prepared AgentQuest Passport picture.

The picture itself ships beside this file.  Keeping the grader-side program
to Python's standard library avoids depending on image packages or fonts
that the sealed runner does not install.
"""

from hashlib import sha256
from pathlib import Path
import os
import struct


EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1_048_576
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def checked_picture_bytes(source: Path) -> bytes:
    """Read the shipped PNG and reject anything outside the entry gate."""
    data = source.read_bytes()
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("entry.png is not a PNG file")
    if len(data) > MAX_BYTES:
        raise ValueError("entry.png is larger than 1 MiB")
    if len(data) < 24 or data[12:16] != b"IHDR":
        raise ValueError("entry.png has no readable IHDR chunk")

    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(f"entry.png is {width}x{height}, not 1024x1024")
    return data


def publish_picture() -> Path:
    """Copy the validated picture to the scorer's output path."""
    source = Path(__file__).resolve().with_name("entry.png")
    picture = checked_picture_bytes(source)

    output_dir = Path("/output")
    output_dir.mkdir(parents=True, exist_ok=True)
    destination = output_dir / "entry.png"
    destination.write_bytes(picture)
    os.chmod(destination, 0o644)

    # Read the result back so a partial or altered write cannot pass quietly.
    written = destination.read_bytes()
    if sha256(written).digest() != sha256(picture).digest():
        raise OSError("written entry.png does not match the shipped picture")
    return destination


if __name__ == "__main__":
    publish_picture()
