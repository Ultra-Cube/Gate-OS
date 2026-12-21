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

"""The screen-content check tells a black screen from a desktop."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

CI_DIR = Path('scripts/ci').resolve()
sys.path.insert(0, str(CI_DIR))
_SPEC = importlib.util.spec_from_file_location('screen_stats', Path('scripts/ci/screen_stats.py'))
mod = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(mod)
_VALIDATOR_SPEC = importlib.util.spec_from_file_location(
    'validate_menu_screenshots', CI_DIR / 'validate_menu_screenshots.py'
)
validator = importlib.util.module_from_spec(_VALIDATOR_SPEC)
_VALIDATOR_SPEC.loader.exec_module(validator)


def _ppm(width: int, height: int, pixel_at) -> bytes:
    body = bytearray()
    for y in range(height):
        for x in range(width):
            body += bytes(pixel_at(x, y))
    return f'P6\n# made by a test\n{width} {height}\n255\n'.encode() + bytes(body)


def test_black_screen_with_a_cursor_is_almost_unlit(tmp_path):
    def px(x, y):
        return (255, 255, 255) if (x, y) in {(10, 10), (10, 11), (11, 11)} else (0, 0, 0)
    f = tmp_path / 'black.ppm'
    f.write_bytes(_ppm(100, 80, px))
    w, h, pixels = mod.parse_ppm(f.read_bytes())
    lit, _ = mod.stats(w, h, pixels)
    assert lit < 1.0


def test_desktop_like_screen_is_mostly_lit(tmp_path):
    def px(x, y):
        if y >= 72:  # a dark panel along the bottom
            return (30, 34, 42)
        return (40 + x, 80 + y // 2, 160)  # a gradient wallpaper
    f = tmp_path / 'desktop.ppm'
    f.write_bytes(_ppm(100, 80, px))
    w, h, pixels = mod.parse_ppm(f.read_bytes())
    lit, colours = mod.stats(w, h, pixels)
    assert lit > 90.0
    assert colours > 5


def test_difference_percent_ignores_cursor_sized_changes():
    baseline = (100, 100, bytes((0, 0, 0)) * 10_000)
    changed = bytearray(baseline[2])
    changed[:3] = bytes((255, 255, 255))

    assert mod.difference_percent(baseline, (100, 100, bytes(changed))) == 0.01


def test_difference_percent_requires_matching_dimensions():
    with pytest.raises(ValueError, match='dimensions differ'):
        mod.difference_percent((1, 1, b'\x00\x00\x00'), (2, 1, b'\x00' * 6))


def test_cli_reports_and_rejects_bad_input(tmp_path, capsys):
    good = tmp_path / 'g.ppm'
    good.write_bytes(_ppm(4, 4, lambda x, y: (200, 200, 200)))
    assert mod.main(['x', str(good)]) == 0
    assert capsys.readouterr().out.startswith('lit=100.00 ')
    bad = tmp_path / 'b.ppm'
    bad.write_bytes(b'P3\n1 1\n255\n0 0 0\n')
    assert mod.main(['x', str(bad)]) == 3
    assert mod.main(['x']) == 2


def test_ppm_to_png_preserves_framebuffer_pixels(tmp_path):
    source = tmp_path / 'frame.ppm'
    output = tmp_path / 'frame.png'
    pixels = bytes((0, 30, 200, 255, 90, 20))
    source.write_bytes(b'P6\n2 1\n255\n' + pixels)

    mod.write_png_from_ppm(source, output)

    width, height, decoded = validator.png_image(output.read_bytes())
    assert (width, height) == (2, 1)
    assert decoded == pixels


def test_ppm_to_png_rejects_malformed_pixel_data():
    with pytest.raises(ValueError, match='trailing pixel data'):
        mod.ppm_to_png(b'P6\n1 1\n255\n\x00\x00\x00extra')
