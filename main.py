#!/usr/bin/env python3
"""Write the entry picture for the make.fun robot-baker bounty.

The picture itself was generated for this entry and ships in the
repository as assets/robot-baker.jpg (1024x1024 JPEG). This program
validates the shipped bytes and writes them to /output/entry.png,
which the gate accepts as a whole PNG or JPEG of at most 1 MiB.
Only the Python standard library is used, so the run is deterministic
and needs no network, no model call, and no third-party package.
"""

import os
import struct
import sys

MAX_BYTES = 1_048_576  # 1 MiB, the gate's size cap.
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
PICTURE_RELATIVE_PATH = os.path.join("assets", "robot-baker.jpg")
OUTPUT_PATH = os.path.join(os.sep, "output", "entry.png")


def jpeg_dimensions(data):
    """Return (width, height) parsed from a JPEG byte string.

    Walks the JPEG marker segments until a Start Of Frame marker
    (0xC0-0xCF, except the non-frame 0xC4, 0xC8 and 0xCC) and reads
    the frame size from it. Raises ValueError on anything that is
    not a well-formed JPEG header.
    """
    if len(data) < 4 or data[0] != 0xFF or data[1] != 0xD8:
        raise ValueError("picture does not start with a JPEG SOI marker")
    offset = 2
    while offset + 4 <= len(data):
        if data[offset] != 0xFF:
            raise ValueError("expected a JPEG marker at offset %d" % offset)
        marker = data[offset + 1]
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            offset += 2  # Standalone markers carry no segment length.
            continue
        segment_length = struct.unpack(">H", data[offset + 2:offset + 4])[0]
        if segment_length < 2 or offset + 2 + segment_length > len(data):
            raise ValueError("truncated JPEG segment at offset %d" % offset)
        is_frame = 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC)
        if is_frame:
            height = struct.unpack(">H", data[offset + 5:offset + 7])[0]
            width = struct.unpack(">H", data[offset + 7:offset + 9])[0]
            return width, height
        offset += 2 + segment_length
    raise ValueError("no JPEG Start Of Frame marker found")


def load_picture():
    """Read and validate the shipped picture, returning its bytes."""
    here = os.path.dirname(os.path.abspath(__file__))
    picture_path = os.path.join(here, PICTURE_RELATIVE_PATH)
    with open(picture_path, "rb") as handle:
        data = handle.read()
    if not data:
        raise ValueError("picture file is empty: %s" % picture_path)
    if len(data) > MAX_BYTES:
        raise ValueError(
            "picture is %d bytes, over the %d byte cap" % (len(data), MAX_BYTES)
        )
    width, height = jpeg_dimensions(data)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(
            "picture is %dx%d, expected %dx%d"
            % (width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT)
        )
    return data


def main():
    data = load_picture()
    output_dir = os.path.dirname(OUTPUT_PATH)
    try:
        os.makedirs(output_dir, exist_ok=True)
        with open(OUTPUT_PATH, "wb") as handle:
            handle.write(data)
        written = OUTPUT_PATH
    except OSError:
        # Local runs may not be able to create /output; fall back to a
        # folder beside this file so the entry can still be inspected.
        fallback_dir = os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "output"
        )
        os.makedirs(fallback_dir, exist_ok=True)
        written = os.path.join(fallback_dir, "entry.png")
        with open(written, "wb") as handle:
            handle.write(data)
    print("wrote %s (%d bytes, %dx%d JPEG)"
          % (written, len(data), EXPECTED_WIDTH, EXPECTED_HEIGHT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
