"""Generate LegacyOS icons (terminal motif) in all sizes.

Dependency-free (Python standard library only): the binary icons are not
stored in GitHub, so build.bat runs this first to create icons/ + favicon.ico
on Shahar's computer before PyInstaller. No Pillow needed.
"""
import os
import struct
import zlib

ROOT = os.path.dirname(os.path.abspath(__file__))
SIZES = [16, 32, 48, 64, 128, 192, 256, 512]
BLACK = (0, 0, 0)
DARK = (10, 15, 10)
GREEN = (0, 255, 65)
DIM = (0, 179, 45)


def _rect(px, size, x0, y0, x1, y1, color):
    x0, y0 = max(0, int(x0)), max(0, int(y0))
    x1, y1 = min(size, int(x1)), min(size, int(y1))
    for y in range(y0, y1):
        row = y * size * 3
        for x in range(x0, x1):
            i = row + x * 3
            px[i:i + 3] = bytes(color)


def draw(size):
    """Return RGB bytes for a size x size terminal icon."""
    px = bytearray(bytes(BLACK) * size * size)
    s = size / 512.0
    # Monitor: green frame, dark screen.
    _rect(px, size, 56 * s, 86 * s, 456 * s, 386 * s, GREEN)
    _rect(px, size, 72 * s, 102 * s, 440 * s, 370 * s, DARK)
    # Prompt blocks: "C:\>" suggested with bars + cursor block.
    _rect(px, size, 100 * s, 140 * s, 150 * s, 200 * s, GREEN)
    _rect(px, size, 165 * s, 140 * s, 195 * s, 200 * s, GREEN)
    _rect(px, size, 210 * s, 140 * s, 260 * s, 200 * s, GREEN)
    _rect(px, size, 280 * s, 140 * s, 330 * s, 200 * s, GREEN)  # cursor
    # LEGACY_OS line.
    _rect(px, size, 100 * s, 262 * s, 360 * s, 292 * s, DIM)
    # Stand.
    _rect(px, size, 216 * s, 386 * s, 296 * s, 412 * s, GREEN)
    _rect(px, size, 146 * s, 412 * s, 366 * s, 434 * s, GREEN)
    return bytes(px)


def png_bytes(size, rgb):
    raw = b"".join(b"\x00" + rgb[y * size * 3:(y + 1) * size * 3]
                   for y in range(size))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def ico_bytes(pngs):
    """ICO container holding PNG images: pngs = [(size, png_bytes), ...]."""
    header = struct.pack("<HHH", 0, 1, len(pngs))
    offset = 6 + 16 * len(pngs)
    entries, blobs = b"", b""
    for size, data in pngs:
        entries += struct.pack("<BBBBHHII", size % 256, size % 256, 0, 0,
                               1, 32, len(data), offset)
        blobs += data
        offset += len(data)
    return header + entries + blobs


def main():
    out = os.path.join(ROOT, "icons")
    os.makedirs(out, exist_ok=True)
    pngs = {}
    for size in SIZES:
        data = png_bytes(size, draw(size))
        pngs[size] = data
        with open(os.path.join(out, "icon-%d.png" % size), "wb") as f:
            f.write(data)
    ico_sizes = [16, 32, 48, 64, 128, 256]
    with open(os.path.join(out, "favicon.ico"), "wb") as f:
        f.write(ico_bytes([(s, pngs[s]) for s in ico_sizes]))
    print("Icons ready / האייקונים מוכנים:", out)


if __name__ == "__main__":
    main()
