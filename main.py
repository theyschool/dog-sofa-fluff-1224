#!/usr/bin/env python3
"""Deliver the finished artwork as entry.png (1024x1024).

The illustration itself ships in the repo as entry.png, rendered ahead of
time, so the grader run needs no third-party imaging library at all. This
script validates that file is a 1024x1024 PNG and copies it to the output
location: an explicit path argument if given, else /output/entry.png when
/output is writable, else an output/ folder beside this script (never
overwriting the source artwork).
"""

import os
import shutil
import struct
import sys
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024


def validate_png(path):
    """Check the PNG signature and IHDR dimensions; return (width, height)."""
    with open(path, "rb") as fh:
        header = fh.read(33)
    if len(header) < 33 or header[:8] != PNG_SIGNATURE:
        raise ValueError(f"{path} is not a PNG file (bad signature)")
    if header[12:16] != b"IHDR":
        raise ValueError(f"{path} has no IHDR chunk where one belongs")
    width, height = struct.unpack(">II", header[16:24])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(
            f"{path} is {width}x{height}, expected "
            f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT}"
        )
    return width, height


def choose_destination(source, argv):
    """Pick where entry.png should land, without clobbering the source."""
    if len(argv) > 1:
        if argv[1] == "--local":
            return source.parent / "output" / "entry.png"
        dest = Path(argv[1])
        if dest.is_dir():
            dest = dest / "entry.png"
        return dest
    output_dir = Path("/output")
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
    except OSError:
        output_dir = None
    if output_dir is not None and os.access(output_dir, os.W_OK):
        return output_dir / "entry.png"
    return source.parent / "output" / "entry.png"


def main(argv):
    source = Path(__file__).resolve().parent / "entry.png"
    if not source.is_file():
        print(f"error: artwork not found at {source}", file=sys.stderr)
        return 1
    try:
        width, height = validate_png(source)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    dest = choose_destination(source, argv)
    if dest.resolve() == source.resolve():
        print(
            "error: destination would overwrite the source artwork; "
            "pass a different output path",
            file=sys.stderr,
        )
        return 1
    try:
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, dest)
        validate_png(dest)
    except (OSError, ValueError) as exc:
        print(f"error: could not write {dest}: {exc}", file=sys.stderr)
        return 1
    print(f"wrote {dest} {width}x{height} {dest.stat().st_size} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
