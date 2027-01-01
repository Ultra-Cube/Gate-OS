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

"""Tests for scripts/packages/build_addons.py."""

from __future__ import annotations

import importlib.util
import json
import os
import sys
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location(
    "build_addons", ROOT / "scripts" / "packages" / "build_addons.py"
)
ba = importlib.util.module_from_spec(_spec)
sys.modules["build_addons"] = ba
_spec.loader.exec_module(ba)

XML = (
    '<addon id="{id}" name="N" version="{ver}" provider-name="P">'
    '<extension point="xbmc.addon.metadata"><summary>s</summary></extension></addon>'
)


def make_addon(root: Path, addon_id="svc.test", ver="1.2.3", xml=None) -> Path:
    d = root / "kodi" / addon_id
    d.mkdir(parents=True, exist_ok=True)
    (d / "addon.xml").write_text(xml or XML.format(id=addon_id, ver=ver), encoding="utf-8")
    (d / "b.py").write_text("print('b')\n", encoding="utf-8")
    (d / "a.py").write_text("print('a')\n", encoding="utf-8")
    (d / "sub").mkdir(exist_ok=True)
    (d / "sub" / "z.txt").write_text("z", encoding="utf-8")
    return d


def test_repo_addons_validate():
    found = ba.discover(ROOT / "addons")
    assert {a.id for a in found} >= {"service.gateos.bridge", "skin.gateos"}


@pytest.mark.parametrize(
    "xml,msg",
    [
        ("<addon", "not well-formed"),
        ("<other/>", "root element"),
        ('<addon id="svc.test" version="1.0.0"/>', "missing required"),
        (XML.format(id="Bad ID", ver="1.0.0"), "invalid add-on id"),
        (XML.format(id="svc.test", ver="abc"), "invalid version"),
        (XML.format(id="svc.other", ver="1.0.0"), "does not match directory"),
        (
            '<addon id="svc.test" name="N" version="1.0.0" provider-name="P"/>',
            "metadata",
        ),
    ],
)
def test_invalid_addon_xml(tmp_path, xml, msg):
    d = make_addon(tmp_path, xml=xml)
    with pytest.raises(ba.AddonError, match=msg):
        ba.parse_addon_xml(d)


def test_missing_addon_xml(tmp_path):
    with pytest.raises(ba.AddonError, match="addon.xml is missing"):
        ba.parse_addon_xml(tmp_path)


def test_discover_errors(tmp_path):
    with pytest.raises(ba.AddonError, match="not a directory"):
        ba.discover(tmp_path / "nope")
    with pytest.raises(ba.AddonError, match="no add-ons"):
        ba.discover(tmp_path)


def test_discover_duplicate_ids(tmp_path):
    make_addon(tmp_path)
    other = tmp_path / "other" / "svc.test"
    other.mkdir(parents=True)
    (other / "addon.xml").write_text(XML.format(id="svc.test", ver="1.0.0"), encoding="utf-8")
    with pytest.raises(ba.AddonError, match="duplicate"):
        ba.discover(tmp_path)


def test_zip_layout_and_reproducible(tmp_path):
    d = make_addon(tmp_path / "src")
    (d / "__pycache__").mkdir()
    (d / "__pycache__" / "x.pyc").write_bytes(b"x")
    (d / ".DS_Store").write_bytes(b"x")
    addon = ba.parse_addon_xml(d)
    z1 = ba.build_zip(addon, tmp_path / "o1")
    os.utime(d / "a.py", (1_000_000_000, 1_000_000_000))
    z2 = ba.build_zip(addon, tmp_path / "o2")
    assert z1.name == "svc.test-1.2.3.zip"
    assert z1.read_bytes() == z2.read_bytes()
    with zipfile.ZipFile(z1) as zf:
        names = zf.namelist()
        assert names == sorted(names)
        assert names == [
            "svc.test/a.py",
            "svc.test/addon.xml",
            "svc.test/b.py",
            "svc.test/sub/z.txt",
        ]
        assert {i.date_time for i in zf.infolist()} == {ba.FIXED_TIMESTAMP}


def test_metadata_and_main(tmp_path, capsys):
    make_addon(tmp_path / "src")
    out = tmp_path / "out"
    rc = ba.main(["--addons-dir", str(tmp_path / "src"), "--out-dir", str(out)])
    assert rc == 0
    assert "built svc.test-1.2.3.zip" in capsys.readouterr().out
    index = json.loads((out / "index.json").read_text(encoding="utf-8"))
    row = index["addons"][0]
    zip_path = out / row["file"]
    assert row["size"] == zip_path.stat().st_size
    assert row["sha256"] == ba.sha256_file(zip_path)
    sums = (out / "SHA256SUMS").read_text(encoding="utf-8")
    assert sums == f"{row['sha256']}  svc.test-1.2.3.zip\n"
    assert b"\r" not in (out / "SHA256SUMS").read_bytes()


def test_main_check_and_error(tmp_path, capsys):
    make_addon(tmp_path / "src")
    assert ba.main(["--addons-dir", str(tmp_path / "src"), "--check"]) == 0
    assert "ok svc.test 1.2.3" in capsys.readouterr().out
    assert ba.main(["--addons-dir", str(tmp_path / "missing")]) == 1
    assert "error:" in capsys.readouterr().err
