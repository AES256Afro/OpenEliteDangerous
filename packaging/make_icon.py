"""Draws the app icon (packaging/icon.ico and web/public/favicon.svg) with no image library.

The mark is a ship heading arrow inside a ring, in the Cockpit look's accent on its background.
Run from the repo root: `uv run python packaging/make_icon.py`. The output is committed, so this
only needs running again after a design change.
"""

from __future__ import annotations

import math
import struct
import zlib
from pathlib import Path

BG = (0x0B, 0x0B, 0x0D)
ACCENT = (0xFF, 0x8A, 0x1F)
ROOT = Path(__file__).resolve().parents[1]

# Unit-square geometry (0..1, y down).
RING_R, RING_W = 0.36, 0.07
ARROW = [(0.5, 0.25), (0.68, 0.7), (0.5, 0.6), (0.32, 0.7)]
CORNER = 0.18


def _inside_poly(x: float, y: float, pts: list[tuple[float, float]]) -> bool:
    hit = False
    j = len(pts) - 1
    for i, (xi, yi) in enumerate(pts):
        xj, yj = pts[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            hit = not hit
        j = i
    return hit


def _inside_rounded(x: float, y: float) -> bool:
    cx = min(max(x, CORNER), 1 - CORNER)
    cy = min(max(y, CORNER), 1 - CORNER)
    return (x - cx) ** 2 + (y - cy) ** 2 <= CORNER**2


def _sample(x: float, y: float) -> tuple[tuple[int, int, int], float]:
    if not _inside_rounded(x, y):
        return BG, 0.0
    d = math.hypot(x - 0.5, y - 0.5)
    if abs(d - RING_R) <= RING_W / 2 or _inside_poly(x, y, ARROW):
        return ACCENT, 1.0
    return BG, 1.0


def render(size: int, ss: int = 4) -> bytes:
    rows = []
    for py in range(size):
        row = bytearray([0])
        for px in range(size):
            r = g = b = a = 0.0
            for sy in range(ss):
                for sx in range(ss):
                    col, alpha = _sample((px + (sx + 0.5) / ss) / size, (py + (sy + 0.5) / ss) / size)
                    r += col[0] * alpha
                    g += col[1] * alpha
                    b += col[2] * alpha
                    a += alpha
            n = ss * ss
            if a:
                row += bytes((round(r / a), round(g / a), round(b / a), round(255 * a / n)))
            else:
                row += bytes((0, 0, 0, 0))
        rows.append(bytes(row))
    raw = b"".join(rows)

    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")


def write_ico(path: Path, sizes: list[int]) -> None:
    images = [render(s) for s in sizes]
    header = struct.pack("<HHH", 0, 1, len(images))
    offset = 6 + 16 * len(images)
    entries = b""
    for s, img in zip(sizes, images, strict=True):
        entries += struct.pack("<BBBBHHII", s % 256, s % 256, 0, 0, 1, 32, len(img), offset)
        offset += len(img)
    path.write_bytes(header + entries + b"".join(images))


def write_svg(path: Path) -> None:
    hexc = "#%02x%02x%02x"
    pts = " ".join(f"{x * 64:g},{y * 64:g}" for x, y in ARROW)
    path.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">'
        f'<rect width="64" height="64" rx="{CORNER * 64:g}" fill="{hexc % BG}"/>'
        f'<circle cx="32" cy="32" r="{RING_R * 64:g}" fill="none" stroke="{hexc % ACCENT}" stroke-width="{RING_W * 64:g}"/>'
        f'<polygon points="{pts}" fill="{hexc % ACCENT}"/></svg>\n',
        encoding="utf-8",
    )


if __name__ == "__main__":
    write_ico(ROOT / "packaging" / "icon.ico", [16, 24, 32, 48, 64, 128, 256])
    write_svg(ROOT / "web" / "public" / "favicon.svg")
    (ROOT / "packaging" / "icon-256.png").write_bytes(render(256))
    print("wrote packaging/icon.ico, packaging/icon-256.png, web/public/favicon.svg")
