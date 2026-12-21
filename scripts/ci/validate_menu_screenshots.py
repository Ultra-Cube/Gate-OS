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

"""Fail when required QEMU menu screenshots are absent, corrupt, or black.

The PNGs are the human-viewable evidence. Matching PPM screendumps are read by
the existing standard-library screen_stats helper to reject effectively black
frames. The first menu frame must also differ from the desktop baseline, so a
lit wallpaper cannot be mistaken for a successful menu capture. Pixel changes
alone do not prove a particular environment's semantics.
"""
from __future__ import annotations

import struct
import sys
import zlib
from pathlib import Path

import screen_stats

PNG_SIGNATURE = b'\x89PNG\r\n\x1a\n'
# Dark UI frames can be almost entirely dark, so require a small amount of
# visible content plus a minimally varied sampled palette instead of a 1%
# brightness threshold that rejects valid dark menus.
MIN_LIT_PERCENT = 0.1
MIN_COLOURS = 8
MIN_MENU_CHANGE_PERCENT = 1.0
REQUIRED_SHOTS = (
    '01-desktop',
    '02-menu-everyday',
    'env-01',
    'env-02',
    'env-03',
    'env-04',
    'env-05',
    'env-06',
    'env-07',
    '03-menu-search',
    '04-menu-esc',
)


def _paeth(left: int, above: int, upper_left: int) -> int:
    estimate = left + above - upper_left
    distances = (
        abs(estimate - left),
        abs(estimate - above),
        abs(estimate - upper_left),
    )
    return (left, above, upper_left)[distances.index(min(distances))]


def _has_visible_content(lit: float, colours: int, min_lit_percent: float) -> bool:
    """Accept a normal-brightness frame or a very dark but varied UI frame."""
    return lit >= 1.0 or (lit >= min_lit_percent and colours >= MIN_COLOURS)


def png_image(data: bytes) -> tuple[int, int, bytes]:
    """Validate and decode a non-interlaced, 8-bit PNG to RGB pixels."""
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError('invalid PNG signature')

    offset = len(PNG_SIGNATURE)
    ihdr: tuple[int, int, int] | None = None
    compressed = bytearray()
    saw_idat = False
    saw_iend = False
    while offset < len(data):
        if offset + 12 > len(data):
            raise ValueError('truncated PNG chunk header')
        length = struct.unpack_from('>I', data, offset)[0]
        chunk_type = data[offset + 4:offset + 8]
        end = offset + 12 + length
        if end > len(data):
            raise ValueError(f'truncated {chunk_type.decode("ascii", "replace")} chunk')
        payload = data[offset + 8:offset + 8 + length]
        expected_crc = struct.unpack_from('>I', data, offset + 8 + length)[0]
        actual_crc = zlib.crc32(chunk_type + payload) & 0xFFFFFFFF
        if actual_crc != expected_crc:
            raise ValueError(f'bad CRC in {chunk_type.decode("ascii", "replace")} chunk')

        if chunk_type == b'IHDR':
            if ihdr is not None or offset != len(PNG_SIGNATURE) or length != 13:
                raise ValueError('invalid PNG IHDR')
            width, height, bit_depth, color_type, compression, filtering, interlace = (
                struct.unpack('>IIBBBBB', payload)
            )
            if width < 1 or height < 1:
                raise ValueError('PNG dimensions must be positive')
            if bit_depth != 8 or color_type not in (0, 2, 4, 6):
                raise ValueError('unsupported PNG pixel format (expected 8-bit grayscale/RGB/RGBA)')
            if compression != 0 or filtering != 0 or interlace != 0:
                raise ValueError('unsupported PNG compression, filter, or interlace method')
            ihdr = (width, height, color_type)
        elif chunk_type == b'IDAT':
            if ihdr is None or saw_iend:
                raise ValueError('PNG IDAT is out of order')
            saw_idat = True
            compressed.extend(payload)
        elif chunk_type == b'IEND':
            if length != 0 or not saw_idat or saw_iend:
                raise ValueError('invalid PNG IEND')
            saw_iend = True
            offset = end
            break
        elif chunk_type[0] & 0x20 == 0:
            raise ValueError(f'unsupported critical PNG chunk {chunk_type!r}')
        offset = end

    if ihdr is None or not saw_iend or offset != len(data):
        raise ValueError('incomplete PNG or trailing data')

    width, height, color_type = ihdr
    channels = {0: 1, 2: 3, 4: 2, 6: 4}[color_type]
    row_bytes = width * channels
    try:
        decompressor = zlib.decompressobj()
        pixels = decompressor.decompress(bytes(compressed))
        pixels += decompressor.flush()
    except zlib.error as exc:
        raise ValueError(f'invalid PNG image data: {exc}') from exc
    if not decompressor.eof or decompressor.unused_data or len(pixels) != height * (row_bytes + 1):
        raise ValueError('invalid PNG decompressed image size')
    decoded = bytearray()
    previous = bytearray(row_bytes)
    for row_index in range(height):
        start = row_index * (row_bytes + 1)
        filter_type = pixels[start]
        if filter_type > 4:
            raise ValueError('invalid PNG row filter')
        raw = pixels[start + 1:start + 1 + row_bytes]
        row = bytearray(row_bytes)
        for index, value in enumerate(raw):
            left = row[index - channels] if index >= channels else 0
            above = previous[index]
            upper_left = previous[index - channels] if index >= channels else 0
            if filter_type == 1:
                value += left
            elif filter_type == 2:
                value += above
            elif filter_type == 3:
                value += (left + above) // 2
            elif filter_type == 4:
                value += _paeth(left, above, upper_left)
            row[index] = value & 0xFF
        previous = row
        if color_type in (0, 2):
            decoded.extend(row)
        else:
            for index in range(0, row_bytes, channels):
                if color_type == 4:
                    gray, alpha = row[index:index + 2]
                    decoded.extend((gray * alpha // 255,) * 3)
                else:
                    red, green, blue, alpha = row[index:index + 4]
                    decoded.extend(
                        (red * alpha // 255, green * alpha // 255, blue * alpha // 255)
                    )

    if color_type == 0:
        rgb = bytearray()
        for gray in decoded:
            rgb.extend((gray, gray, gray))
        decoded = rgb
    return width, height, bytes(decoded)


def validate_shot(
    name: str,
    png_path: Path,
    ppm_path: Path,
    min_lit_percent: float = MIN_LIT_PERCENT,
) -> tuple[str | None, list[str]]:
    """Validate one PNG and its PPM measurement; return stats and problems."""
    problems = []
    stats_text = None
    try:
        png_data = png_path.read_bytes()
        if not png_data:
            raise ValueError('PNG is empty')
        png_width, png_height, png_pixels = png_image(png_data)
        png_lit, png_colours = screen_stats.stats(png_width, png_height, png_pixels)
        if not _has_visible_content(png_lit, png_colours, min_lit_percent):
            problems.append(
                f'{name}: PNG is effectively black or blank '
                f'(lit={png_lit:.2f}%, colours={png_colours}; need '
                f'{min_lit_percent:.2f}% lit and {MIN_COLOURS} colours)'
            )
    except (OSError, ValueError, struct.error) as exc:
        problems.append(f'{name}: {png_path.name}: {exc}')
        png_width = png_height = 0

    try:
        ppm_data = ppm_path.read_bytes()
        if not ppm_data:
            raise ValueError('PPM measurement is empty')
        width, height, pixels = screen_stats.parse_ppm(ppm_data)
        if width < 1 or height < 1:
            raise ValueError('PPM dimensions must be positive')
        if len(pixels) != width * height * 3:
            raise ValueError('PPM pixel data has trailing or missing bytes')
        lit, colours = screen_stats.stats(width, height, pixels)
        stats_text = f'lit={lit:.2f} colours={colours} size={width}x{height}'
        if (width, height) != (png_width, png_height):
            problems.append(
                f'{name}: PNG/PPM dimensions differ '
                f'({png_width}x{png_height} vs {width}x{height})'
            )
        if not _has_visible_content(lit, colours, min_lit_percent):
            problems.append(
                f'{name}: effectively black or blank '
                f'({stats_text}; need {min_lit_percent:.2f}% lit and '
                f'{MIN_COLOURS} colours)'
            )
    except (OSError, ValueError, ZeroDivisionError, IndexError) as exc:
        problems.append(f'{name}: {ppm_path.name}: invalid screen measurement: {exc}')
    return stats_text, problems


def validate_all(png_dir: Path, ppm_dir: Path) -> list[str]:
    """Return all required screenshot validation problems."""
    problems = []
    for name in REQUIRED_SHOTS:
        stats_text, shot_problems = validate_shot(
            name, png_dir / f'{name}.png', ppm_dir / f'{name}.ppm'
        )
        if stats_text:
            print(f'{name}: {stats_text}')
        problems.extend(shot_problems)

    # A lit wallpaper is not evidence that the menu opened. Require its first
    # capture to differ substantially from the desktop baseline, ignoring
    # cursor-sized changes and per-pixel compression noise.
    try:
        desktop = screen_stats.parse_ppm((ppm_dir / '01-desktop.ppm').read_bytes())
        menu = screen_stats.parse_ppm((ppm_dir / '02-menu-everyday.ppm').read_bytes())
        desktop_width, desktop_height, desktop_pixels = desktop
        menu_width, menu_height, menu_pixels = menu
        if (desktop_width, desktop_height) != (menu_width, menu_height):
            problems.append('02-menu-everyday: dimensions differ from desktop baseline')
        else:
            changed_percent = screen_stats.difference_percent(
                (desktop_width, desktop_height, desktop_pixels),
                (menu_width, menu_height, menu_pixels),
            )
            print(f'02-menu-everyday: changed from desktop={changed_percent:.2f}%')
            if changed_percent < MIN_MENU_CHANGE_PERCENT:
                problems.append(
                    '02-menu-everyday: capture matches desktop baseline '
                    f'({changed_percent:.2f}% changed; need '
                    f'{MIN_MENU_CHANGE_PERCENT:.2f}%)'
                )
    except (OSError, ValueError, ZeroDivisionError, IndexError) as exc:
        problems.append(f'02-menu-everyday: cannot compare against desktop baseline: {exc}')
    return problems


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(
            'usage: validate_menu_screenshots.py <png-directory> <ppm-measurement-directory>',
            file=sys.stderr,
        )
        return 2
    problems = validate_all(Path(argv[1]), Path(argv[2]))
    if problems:
        for problem in problems:
            print(f'ERROR: {problem}', file=sys.stderr)
        print(f'menu screenshot validation failed: {len(problems)} problem(s)', file=sys.stderr)
        return 1
    print(f'menu screenshot capture checks passed ({len(REQUIRED_SHOTS)} required frames)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
