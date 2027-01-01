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

"""Focused tests for the QEMU menu screenshot capture gate."""
from __future__ import annotations

import importlib.util
import struct
import sys
import zlib
from pathlib import Path

import pytest

CI_DIR = Path('scripts/ci').resolve()
sys.path.insert(0, str(CI_DIR))
import screen_stats

_SPEC = importlib.util.spec_from_file_location(
    'validate_menu_screenshots', CI_DIR / 'validate_menu_screenshots.py'
)
mod = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(mod)


def _chunk(kind: bytes, payload: bytes) -> bytes:
    crc = zlib.crc32(kind + payload) & 0xFFFFFFFF
    return struct.pack('>I', len(payload)) + kind + payload + struct.pack('>I', crc)


def _png(
    width: int,
    height: int,
    color: tuple[int, int, int] = (200, 150, 100),
) -> bytes:
    rows = b''.join(b'\0' + bytes(color) * width for _ in range(height))
    header = struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0)
    return (
        mod.PNG_SIGNATURE
        + _chunk(b'IHDR', header)
        + _chunk(b'IDAT', zlib.compress(rows))
        + _chunk(b'IEND', b'')
    )


def _ppm(width: int, height: int, color: tuple[int, int, int]) -> bytes:
    return f'P6\n{width} {height}\n255\n'.encode() + bytes(color) * width * height


def test_validate_shot_accepts_well_formed_nonblack_matching_images(tmp_path: Path) -> None:
    png = tmp_path / 'frame.png'
    ppm = tmp_path / 'frame.ppm'
    png.write_bytes(_png(8, 6))
    ppm.write_bytes(_ppm(8, 6, (200, 150, 100)))

    stats, problems = mod.validate_shot('frame', png, ppm)

    assert stats == 'lit=100.00 colours=1 size=8x6'
    assert problems == []


def test_validate_shot_accepts_dark_ui_with_visible_varied_content(tmp_path: Path) -> None:
    width = height = 100
    pixels = bytearray(width * height * 3)
    for sample in range(64):
        offset = sample * 10 * 3
        shade = 64 + (sample % 8) * 16
        pixels[offset:offset + 3] = bytes((shade, shade, shade))
    ppm_data = f'P6\n{width} {height}\n255\n'.encode() + pixels
    ppm = tmp_path / 'dark.ppm'
    png = tmp_path / 'dark.png'
    ppm.write_bytes(ppm_data)
    png.write_bytes(screen_stats.ppm_to_png(ppm_data))

    stats, problems = mod.validate_shot('dark', png, ppm)

    assert stats == 'lit=0.64 colours=9 size=100x100'
    assert problems == []


def test_validate_shot_rejects_effectively_black_png_even_if_measurement_is_lit(
    tmp_path: Path,
) -> None:
    png = tmp_path / 'frame.png'
    ppm = tmp_path / 'frame.ppm'
    png.write_bytes(_png(8, 6, (0, 0, 0)))
    ppm.write_bytes(_ppm(8, 6, (200, 200, 200)))

    _, problems = mod.validate_shot('frame', png, ppm)

    assert len(problems) == 1
    assert 'PNG is effectively black' in problems[0]
    assert 'lit=0.00' in problems[0]


def test_validate_shot_rejects_effectively_black_measurement(tmp_path: Path) -> None:
    png = tmp_path / 'frame.png'
    ppm = tmp_path / 'frame.ppm'
    png.write_bytes(_png(8, 6))
    ppm.write_bytes(_ppm(8, 6, (0, 0, 0)))

    _, problems = mod.validate_shot('frame', png, ppm)

    assert len(problems) == 1
    assert 'effectively black' in problems[0]


@pytest.mark.parametrize(
    ('png_bytes', 'ppm_bytes', 'expected'),
    [
        (None, _ppm(2, 2, (200, 200, 200)), 'frame.png'),
        (b'', _ppm(2, 2, (200, 200, 200)), 'PNG is empty'),
        (b'not a png', _ppm(2, 2, (200, 200, 200)), 'invalid PNG signature'),
        (_png(2, 2), b'', 'PPM measurement is empty'),
        (_png(2, 2), b'P3 malformed', 'invalid screen measurement'),
    ],
)
def test_validate_shot_rejects_missing_empty_or_malformed_files(
    tmp_path: Path,
    png_bytes: bytes | None,
    ppm_bytes: bytes,
    expected: str,
) -> None:
    png = tmp_path / 'frame.png'
    ppm = tmp_path / 'frame.ppm'
    if png_bytes is not None:
        png.write_bytes(png_bytes)
    ppm.write_bytes(ppm_bytes)

    _, problems = mod.validate_shot('frame', png, ppm)

    assert any(expected in problem for problem in problems)


def test_validate_shot_rejects_png_crc_corruption_and_dimension_mismatch(
    tmp_path: Path,
) -> None:
    png = tmp_path / 'frame.png'
    ppm = tmp_path / 'frame.ppm'
    corrupt = bytearray(_png(2, 2))
    corrupt[29] ^= 0x01
    png.write_bytes(corrupt)
    ppm.write_bytes(_ppm(3, 2, (200, 200, 200)))

    _, problems = mod.validate_shot('frame', png, ppm)

    assert any('bad CRC' in problem for problem in problems)
    assert any('dimensions differ' in problem for problem in problems)


def test_validate_all_reports_each_missing_required_shot(tmp_path: Path) -> None:
    problems = mod.validate_all(tmp_path / 'png', tmp_path / 'ppm')

    assert len(problems) == len(mod.REQUIRED_SHOTS) * 2 + 1
    assert '01-desktop.png' in '\n'.join(problems)
    assert '04-menu-esc.ppm' in '\n'.join(problems)


def test_validate_all_accepts_the_complete_required_matrix(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    png_dir = tmp_path / 'png'
    ppm_dir = tmp_path / 'ppm'
    png_dir.mkdir()
    ppm_dir.mkdir()
    for name in mod.REQUIRED_SHOTS:
        (png_dir / f'{name}.png').write_bytes(_png(2, 2))
        color = (80, 120, 200) if name == '02-menu-everyday' else (200, 150, 100)
        (ppm_dir / f'{name}.ppm').write_bytes(_ppm(2, 2, color))

    assert mod.validate_all(png_dir, ppm_dir) == []
    assert '01-desktop: lit=100.00' in capsys.readouterr().out


def test_validate_all_rejects_menu_frame_that_repeats_desktop(tmp_path: Path) -> None:
    png_dir = tmp_path / 'png'
    ppm_dir = tmp_path / 'ppm'
    png_dir.mkdir()
    ppm_dir.mkdir()
    for name in mod.REQUIRED_SHOTS:
        (png_dir / f'{name}.png').write_bytes(_png(2, 2))
        (ppm_dir / f'{name}.ppm').write_bytes(_ppm(2, 2, (200, 150, 100)))

    problems = mod.validate_all(png_dir, ppm_dir)

    assert any('matches desktop baseline' in problem for problem in problems)


def test_qemu_capture_waits_for_desktop_before_sending_menu_shortcut() -> None:
    script = Path('scripts/qemu-menu-shots.sh').read_text(encoding='utf-8')

    assert script.index("grep -q 'GATEOS-CI-OK'") < script.index('desktop ready after')
    assert script.index('desktop ready after') < script.index('\nchord meta_l alt g')
    assert script.index('\nchord meta_l alt g') < script.index('MENU_READY=0')
    assert 'mouse_click_relative' not in script
    assert '--diff' in script
