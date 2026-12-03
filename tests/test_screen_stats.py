"""The screen-content check tells a black screen from a desktop."""
from __future__ import annotations

import importlib.util
from pathlib import Path

_SPEC = importlib.util.spec_from_file_location('screen_stats', Path('scripts/ci/screen_stats.py'))
mod = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(mod)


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


def test_cli_reports_and_rejects_bad_input(tmp_path, capsys):
    good = tmp_path / 'g.ppm'
    good.write_bytes(_ppm(4, 4, lambda x, y: (200, 200, 200)))
    assert mod.main(['x', str(good)]) == 0
    assert capsys.readouterr().out.startswith('lit=100.00 ')
    bad = tmp_path / 'b.ppm'
    bad.write_bytes(b'P3\n1 1\n255\n0 0 0\n')
    assert mod.main(['x', str(bad)]) == 3
    assert mod.main(['x']) == 2
