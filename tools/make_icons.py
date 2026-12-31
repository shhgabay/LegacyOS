"""Generate LegacyOS icons (PNG + ICO) with the standard library only.

Existing icons/icon-*.png in the repo are preserved and reused for the ICO;
simple icons are generated only if they are missing.
"""
import math
import os
import struct
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BG = (0, 0, 0)
FG = (0, 255, 65)


def pixel(x, y, size):
    cx = cy = size / 2
    dist = math.hypot(x - cx, y - cy)
    if dist < size * 0.36:
        return FG
    if dist < size * 0.42:
        return BG
    return BG


def png_bytes(size):
    raw = b""
    for y in range(size):
        raw += b"\x00" + b"".join(bytes(pixel(x, y, size)) for x in range(size))

    def chunk(tag, data):
        cc = struct.pack(">I", len(data)) + tag + data
        return cc + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def main():
    icons_dir = os.path.join(ROOT, "icons")
    os.makedirs(icons_dir, exist_ok=True)
    sizes = [16, 32, 48, 64, 128, 192, 256, 512]
    pngs = {}
    for s in sizes:
        path = os.path.join(icons_dir, f"icon-{s}.png")
        if os.path.exists(path) and os.path.getsize(path) > 0:
            with open(path, "rb") as f:
                pngs[s] = f.read()
        else:
            data = png_bytes(s)
            pngs[s] = data
            with open(path, "wb") as f:
                f.write(data)
    ico_sizes = [16, 32, 48, 64, 128, 256]
    header = struct.pack("<HHH", 0, 1, len(ico_sizes))
    offset = 6 + 16 * len(ico_sizes)
    entries = b""
    body = b""
    for s in ico_sizes:
        data = pngs[s]
        entries += struct.pack("<BBBBHHII", s % 256, s % 256, 0, 0, 1, 32, len(data), offset)
        body += data
        offset += len(data)
    with open(os.path.join(ROOT, "favicon.ico"), "wb") as f:
        f.write(header + entries + body)
    print("Icons ready in", icons_dir)


if __name__ == "__main__":
    main()
