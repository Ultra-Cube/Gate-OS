#!/usr/bin/env python3
"""How much of a QEMU screendump is actually lit.

CI run 47040599095 passed every boot marker while the screen showed nothing
but a mouse cursor: the window manager was crash-looping. The markers could
not see that; a screendump can. This reads the PPM that QEMU writes (P6,
8-bit) with the standard library only and reports:

    lit       percentage of pixels brighter than a near-black threshold
    colours   number of distinct colours in a coarse 4-bit-per-channel sample

A black screen with a cursor is about 0.05% lit. A Plasma desktop with a
wallpaper and a panel is tens of percent.

Usage: screen_stats.py <file.ppm>     prints "lit=<pct> colours=<n> size=<w>x<h>"
Exit codes: 0 ok, 2 usage, 3 not a P6 PPM.
"""
from __future__ import annotations

import sys
from pathlib import Path

THRESHOLD = 24  # a channel value above this counts as lit


def _tokens(data: bytes):
    """Yield header tokens and the offset just past each, skipping comments."""
    i = 0
    n = len(data)
    while i < n:
        while i < n and data[i] in b' \t\r\n':
            i += 1
        if i < n and data[i:i + 1] == b'#':
            while i < n and data[i] not in b'\r\n':
                i += 1
            continue
        start = i
        while i < n and data[i] not in b' \t\r\n':
            i += 1
        yield data[start:i], i


def parse_ppm(data: bytes) -> tuple[int, int, bytes]:
    tokens = _tokens(data)
    header = []
    end = 0
    for token, end in tokens:
        header.append(token)
        if len(header) == 4:
            break
    if len(header) != 4 or header[0] != b'P6':
        raise ValueError('not a binary P6 PPM')
    width, height, maxval = int(header[1]), int(header[2]), int(header[3])
    if maxval != 255:
        raise ValueError(f'unsupported maxval {maxval}')
    pixels = data[end + 1:end + 1 + width * height * 3]
    if len(pixels) < width * height * 3:
        raise ValueError('truncated pixel data')
    return width, height, pixels


def stats(width: int, height: int, pixels: bytes) -> tuple[float, int]:
    total = width * height
    lit = 0
    colours = set()
    for p in range(0, total * 3, 3):
        r, g, b = pixels[p], pixels[p + 1], pixels[p + 2]
        if r > THRESHOLD or g > THRESHOLD or b > THRESHOLD:
            lit += 1
        if p % 30 == 0:  # sample every 10th pixel for the palette estimate
            colours.add((r >> 4, g >> 4, b >> 4))
    return 100.0 * lit / total, len(colours)


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print('usage: screen_stats.py <file.ppm>', file=sys.stderr)
        return 2
    try:
        width, height, pixels = parse_ppm(Path(argv[1]).read_bytes())
    except (OSError, ValueError) as exc:
        print(f'screen_stats: {exc}', file=sys.stderr)
        return 3
    lit, colours = stats(width, height, pixels)
    print(f'lit={lit:.2f} colours={colours} size={width}x{height}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
