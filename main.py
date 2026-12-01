#!/usr/bin/env python3
"""A golden retriever puppy waving hello — one picture.

This repository holds the picture, ``entry.png`` — a 1024 by 1024
portrait of a golden retriever puppy with huge dark eyes and floppy
ears, head tilted, one little paw raised in a wave, in warm golden
morning light — and this script is the whole program: it copies that
picture to the output folder. The competition's own rules call this
"the simplest program", and simple is the point. The grader runs it
with nothing installed beyond the standard library, so it imports
only ``hashlib``, ``os``, ``sys`` and ``zlib``; it makes no network
call, reads no clock and rolls no dice, so every run writes exactly
the same bytes.

    MAKEFUN_OUTPUT_DIR=/tmp/dog-out python3 main.py
    python3 main.py --out-dir /tmp/dog-out
    python3 main.py --verify-only

Before it writes, it checks the picture thoroughly: the PNG magic
bytes, a 13-byte IHDR chunk, 1024x1024 dimensions, at most 1 MiB,
and the CRC-32 of every chunk in the file — IHDR, PLTE, each IDAT
and IEND — so a single flipped byte anywhere in the picture is
caught before anything is written. It also decompresses the IDAT
data and checks the raw scanline length matches what the IHDR
declares, so a CRC-valid but internally broken image is caught too. A good run exits 0 and reports
the destination, the size and the SHA-256. A bad picture, a missing
file or an unwritable folder is reported on stderr and the run
exits 1.
"""

import hashlib
import os
import sys
import zlib

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
SIDE = 1024
BYTE_LIMIT = 1 << 20
FILE_NAME = "entry.png"
DEFAULT_FOLDER = "/output"


def fail(text):
    """Report a failure on stderr and return the failing exit code."""
    sys.stderr.write("error: %s\n" % text)
    return 1


def check_png(blob):
    """Verify a PNG blob end to end; return (width, height)."""
    if len(blob) < 45 or blob[:8] != PNG_MAGIC:
        raise ValueError("not a PNG file")
    if int.from_bytes(blob[8:12], "big") != 13:
        raise ValueError("first chunk is not a 13-byte IHDR")
    if blob[12:16] != b"IHDR":
        raise ValueError("first chunk is not IHDR")
    offset = 8
    seen_iend = False
    idat_count = 0
    idat_data = bytearray()
    while offset < len(blob):
        if offset + 8 > len(blob):
            raise ValueError("truncated chunk header at offset %d" % offset)
        length = int.from_bytes(blob[offset:offset + 4], "big")
        chunk_type = blob[offset + 4:offset + 8]
        end = offset + 12 + length
        if end > len(blob):
            raise ValueError("truncated %s chunk" % chunk_type.decode("latin-1"))
        stored_crc = int.from_bytes(blob[offset + 8 + length:end], "big")
        actual_crc = zlib.crc32(blob[offset + 4:offset + 8 + length]) & 0xFFFFFFFF
        if stored_crc != actual_crc:
            raise ValueError("%s chunk CRC does not match"
                             % chunk_type.decode("latin-1"))
        if chunk_type == b"IDAT":
            idat_count += 1
            idat_data += blob[offset + 8:offset + 8 + length]
        if chunk_type == b"IEND":
            if length != 0 or end != len(blob):
                raise ValueError("IEND chunk is not the last chunk")
            seen_iend = True
        offset = end
    if not seen_iend:
        raise ValueError("PNG does not end with an IEND chunk")
    if idat_count == 0:
        raise ValueError("PNG has no IDAT chunk")
    width = int.from_bytes(blob[16:20], "big")
    height = int.from_bytes(blob[20:24], "big")
    bit_depth = blob[24]
    color_type = blob[25]
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}.get(color_type)
    if channels is None or bit_depth not in (1, 2, 4, 8, 16):
        raise ValueError("unsupported PNG colour type %d / bit depth %d"
                         % (color_type, bit_depth))
    bytes_per_pixel = max(1, channels * bit_depth // 8)
    expected_raw = height * (1 + width * bytes_per_pixel)
    try:
        raw = zlib.decompress(bytes(idat_data))
    except zlib.error:
        raise ValueError("IDAT data does not decompress")
    if len(raw) != expected_raw:
        raise ValueError("IDAT decompresses to %d bytes, expected %d"
                         % (len(raw), expected_raw))
    return width, height


def read_picture():
    """Read entry.png from beside this script and gate it."""
    folder = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(folder, FILE_NAME)
    with open(path, "rb") as stream:
        blob = stream.read()
    if len(blob) > BYTE_LIMIT:
        raise ValueError("%s is %d bytes, over the 1 MiB limit"
                         % (FILE_NAME, len(blob)))
    width, height = check_png(blob)
    if (width, height) != (SIDE, SIDE):
        raise ValueError("%s is %dx%d, expected %dx%d"
                         % (FILE_NAME, width, height, SIDE, SIDE))
    return path, blob


def parse_args(argv):
    """Return (out_dir, verify_only) from --out-dir / --verify-only."""
    out_dir = None
    verify_only = False
    index = 0
    while index < len(argv):
        arg = argv[index]
        if arg == "--verify-only":
            verify_only = True
        elif arg == "--out-dir":
            index += 1
            if index >= len(argv):
                raise ValueError("--out-dir needs a directory after it")
            out_dir = argv[index]
        elif arg.startswith("--out-dir="):
            out_dir = arg.split("=", 1)[1]
            if out_dir == "":
                raise ValueError("--out-dir needs a non-empty directory")
        elif arg in ("-h", "--help"):
            print(__doc__)
            sys.exit(0)
        else:
            raise ValueError("unknown argument: %s" % arg)
        index += 1
    return out_dir, verify_only


def target_folder(flag_dir):
    """Where the picture goes: the flag, the env var, or /output."""
    if flag_dir:
        return flag_dir
    env_value = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_value is not None:
        if env_value == "":
            raise ValueError("MAKEFUN_OUTPUT_DIR is set but empty")
        return env_value
    return DEFAULT_FOLDER


def main(argv):
    try:
        flag_dir, verify_only = parse_args(argv)
        path, blob = read_picture()
    except (OSError, ValueError) as problem:
        return fail(str(problem))
    digest = hashlib.sha256(blob).hexdigest()
    if verify_only:
        print("verified %s: %d bytes, sha256=%s" % (path, len(blob), digest))
        return 0
    try:
        folder = target_folder(flag_dir)
        os.makedirs(folder, exist_ok=True)
        target = os.path.join(folder, FILE_NAME)
        with open(target, "wb") as stream:
            stream.write(blob)
        with open(target, "rb") as stream:
            if stream.read() != blob:
                raise ValueError("wrote %s but the bytes differ" % target)
    except (OSError, ValueError) as problem:
        return fail(str(problem))
    width, height = check_png(blob)
    print("wrote %s: %dx%d, %d bytes, sha256=%s"
          % (target, width, height, len(blob), digest))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
