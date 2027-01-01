#!/usr/bin/env python3
# ╔══════════════════════════════════════════════════════════════════════════╗
# ║                                                                          ║
# ║   ██████╗  █████╗ ████████╗███████╗     ██████╗ ███████╗                 ║
# ║  ██╔════╝ ██╔══██╗╚══██╔══╝██╔════╝    ██╔═══██╗██╔════╝                 ║
# ║  ██║  ███╗███████║   ██║   █████╗      ██║   ██║███████╗                 ║
# ║  ██║   ██║██╔══██║   ██║   ██╔══╝      ██║   ██║╚════██║                 ║
# ║  ╚██████╔╝██║  ██║   ██║   ███████╗    ╚██████╔╝███████║                 ║
# ║   ╚═════╝ ╚═╝  ╚═╝   ╚═╝   ╚══════╝     ╚═════╝ ╚══════╝                 ║
# ║                                                                          ║
# ║ Project   : Gate OS — Modular Operating System                           ║
# ║ Developer : Ultra Cube Tech — ucubetech.com                              ║
# ║ Team      : Ultra Zone Team — ultra-zone.ucubetech.com                   ║
# ║ GitHub Org: github.com/Ultra-Cube                                        ║
# ║ Repository: github.com/Ultra-Cube/Gate-OS                                ║
# ║ Copyright : (c) Ultra Cube Tech — All rights reserved                    ║
# ║ [UCUBETECH-COPYRIGHT]                                                    ║
# ║                                                                          ║
# ╚══════════════════════════════════════════════════════════════════════════╝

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
       screen_stats.py --diff <baseline.ppm> <candidate.ppm>
Exit codes: 0 ok, 2 usage, 3 not a P6 PPM.
"""
from __future__ import annotations

import struct
import sys
import zlib
from pathlib import Path

THRESHOLD = 24  # a channel value above this counts as lit
PNG_SIGNATURE = b'\x89PNG\r\n\x1a\n'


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
    for token, token_end in tokens:
        end = token_end
        header.append(token)
        if len(header) == 4:
            break
    if len(header) != 4 or header[0] != b'P6':
        raise ValueError('not a binary P6 PPM')
    try:
        width, height, maxval = int(header[1]), int(header[2]), int(header[3])
    except ValueError as exc:
        raise ValueError('invalid PPM dimensions or maxval') from exc
    if width < 1 or height < 1:
        raise ValueError('PPM dimensions must be positive')
    if maxval != 255:
        raise ValueError(f'unsupported maxval {maxval}')
    expected_size = width * height * 3
    pixels = data[end + 1:end + 1 + expected_size]
    if len(pixels) < expected_size:
        raise ValueError('truncated pixel data')
    if len(pixels) != expected_size or end + 1 + expected_size != len(data):
        raise ValueError('trailing pixel data')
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


def difference_percent(
    first: tuple[int, int, bytes], second: tuple[int, int, bytes], threshold: int = 16
) -> float:
    """Return the percentage of pixels changed by at least threshold/channel."""
    first_width, first_height, first_pixels = first
    second_width, second_height, second_pixels = second
    if (first_width, first_height) != (second_width, second_height):
        raise ValueError('screen dimensions differ')
    if len(first_pixels) != len(second_pixels) or len(first_pixels) != first_width * first_height * 3:
        raise ValueError('screen pixel data has wrong size')
    changed = sum(
        1
        for offset in range(0, len(first_pixels), 3)
        if max(
            abs(first_pixels[offset + channel] - second_pixels[offset + channel])
            for channel in range(3)
        ) >= threshold
    )
    return 100.0 * changed / (first_width * first_height)


def ppm_to_png(data: bytes) -> bytes:
    """Encode an 8-bit RGB P6 screendump as a standards-compliant PNG."""
    width, height, pixels = parse_ppm(data)
    if width < 1 or height < 1:
        raise ValueError('PPM dimensions must be positive')
    expected_size = width * height * 3
    if len(pixels) != expected_size:
        raise ValueError('PPM pixel data has trailing or missing bytes')

    def chunk(kind: bytes, payload: bytes) -> bytes:
        checksum = zlib.crc32(kind + payload) & 0xFFFFFFFF
        return struct.pack('>I', len(payload)) + kind + payload + struct.pack('>I', checksum)

    row_size = width * 3
    raw_rows = b''.join(
        b'\x00' + pixels[offset:offset + row_size]
        for offset in range(0, expected_size, row_size)
    )
    header = struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0)
    return (
        PNG_SIGNATURE
        + chunk(b'IHDR', header)
        + chunk(b'IDAT', zlib.compress(raw_rows))
        + chunk(b'IEND', b'')
    )


def write_png_from_ppm(ppm_path: Path, png_path: Path) -> None:
    """Convert QEMU's reliable PPM screendump to a portable PNG artifact."""
    png_path.write_bytes(ppm_to_png(ppm_path.read_bytes()))


def main(argv: list[str]) -> int:
    if len(argv) == 4 and argv[1] == '--write-png':
        try:
            write_png_from_ppm(Path(argv[2]), Path(argv[3]))
        except (OSError, ValueError) as exc:
            print(f'screen_stats: cannot convert PPM to PNG: {exc}', file=sys.stderr)
            return 3
        print(f'PNG written: {argv[3]}')
        return 0
    if len(argv) == 4 and argv[1] == '--diff':
        try:
            first = parse_ppm(Path(argv[2]).read_bytes())
            second = parse_ppm(Path(argv[3]).read_bytes())
            print(f'changed={difference_percent(first, second):.2f}')
        except (OSError, ValueError) as exc:
            print(f'screen_stats: cannot compare PPMs: {exc}', file=sys.stderr)
            return 3
        return 0
    if len(argv) != 2:
        print(
            'usage: screen_stats.py <file.ppm> | '
            'screen_stats.py --diff <baseline.ppm> <candidate.ppm> | '
            'screen_stats.py --write-png <file.ppm> <output.png>',
            file=sys.stderr,
        )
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
