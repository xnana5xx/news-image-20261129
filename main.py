"""Write the 29 November 2026 front page to the grader's output path.

The finished image is committed in this repository under assets/entry.png.
This script reads those bytes, checks they form one complete PNG inside
the competition's limits, and writes an identical copy to the location the
grader reads. It uses only the standard library, touches no network, and
is deterministic: the same committed image always produces the same output file."""

import pathlib
from hashlib import sha256
from os import environ
from zlib import crc32

MAX_BYTES = 1_048_576
MAX_SIDE = 1_024
MAGIC = b"\x89PNG\r\n\x1a\n"
SOURCE = pathlib.Path(__file__).resolve().parent / "assets" / "entry.png"


def refuse(reason):
    raise SystemExit("entry refused: " + reason)


def destination():
    folder = pathlib.Path(environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    folder.mkdir(parents=True, exist_ok=True)
    return folder / "entry.png"


def check_png(blob):
    """Confirm blob is one whole PNG inside the size limits, and return its (width, height)."""
    if len(blob) < 8 or blob[:8] != MAGIC:
        refuse("committed image is not a PNG")
    if len(blob) > MAX_BYTES:
        refuse(f"committed image is {len(blob)} bytes, over the 1 MiB cap")
    if blob[12:16] != b"IHDR":
        refuse("committed image has no IHDR chunk")
    width = int.from_bytes(blob[16:20], "big")
    height = int.from_bytes(blob[20:24], "big")
    if width < 1 or height < 1 or width > MAX_SIDE or height > MAX_SIDE:
        refuse(f"committed image is {width}x{height}, outside the limits")
    # Walk the chunks, checking every CRC and that the file ends cleanly.
    cursor = 8
    closed = False
    while not closed and cursor + 8 <= len(blob):
        size = int.from_bytes(blob[cursor:cursor + 4], "big")
        kind = blob[cursor + 4:cursor + 8]
        stop = cursor + 12 + size
        if stop > len(blob):
            refuse(f"committed image cuts off inside its {kind!r} chunk")
        expected = int.from_bytes(blob[cursor + 8 + size:stop], "big")
        if crc32(kind + blob[cursor + 8:cursor + 8 + size]) != expected:
            refuse(f"committed image has a bad CRC in its {kind!r} chunk")
        cursor = stop
        closed = kind == b"IEND"
    if not closed or cursor != len(blob):
        refuse("committed image does not end with a clean IEND chunk")
    return (width, height)


def run():
    if not SOURCE.is_file():
        refuse("committed image missing: " + str(SOURCE))
    blob = SOURCE.read_bytes()
    width, height = check_png(blob)
    target = destination()
    target.write_bytes(blob)
    if target.read_bytes() != blob:
        refuse("the written file differs from the committed image")
    print(f"entry.png: {width}x{height}, {len(blob)} bytes, sha256={sha256(blob).hexdigest()}")
    print(f"copied {SOURCE.name} to {target}")


_MAIN = __name__ == "__main__"
if _MAIN:
    raise SystemExit(run())
