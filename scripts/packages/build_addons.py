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

"""Build reproducible Kodi add-on zips for Gate-OS (stdlib only).

For every add-on directory under ``addons/`` (a directory that contains an
``addon.xml``) this script:

1. validates ``addon.xml`` (id, version, name, provider-name, a metadata
   extension, and that the id matches the directory name);
2. builds ``<addon-id>-<version>.zip`` with the Kodi layout (the single
   top-level directory is the add-on id), sorted entries, fixed timestamps
   and fixed permissions, so the same sources always give the same bytes;
3. writes ``SHA256SUMS`` and ``index.json`` (sizes and digests).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from dataclasses import dataclass
from pathlib import Path

# 1980-01-01 is the earliest timestamp the zip format can store.
FIXED_TIMESTAMP = (1980, 1, 1, 0, 0, 0)
ADDON_ID_RE = re.compile(r"^[a-z0-9][a-z0-9._-]*$")
VERSION_RE = re.compile(r"^\d+(\.\d+){0,3}([~+-][0-9A-Za-z.+~-]+)?$")
REQUIRED_ATTRS = ("id", "version", "name", "provider-name")
SKIP_DIRS = {"__pycache__", ".git"}
SKIP_SUFFIXES = {".pyc", ".pyo"}
SKIP_NAMES = {".DS_Store", "Thumbs.db"}


class AddonError(ValueError):
    """Raised when an add-on fails validation."""


@dataclass(frozen=True)
class Addon:
    path: Path
    id: str
    version: str


def parse_addon_xml(addon_dir: Path) -> Addon:
    """Validate ``addon.xml`` in *addon_dir* and return the add-on identity."""
    xml_path = addon_dir / "addon.xml"
    if not xml_path.is_file():
        raise AddonError(f"{addon_dir}: addon.xml is missing")
    try:
        root = ET.parse(xml_path).getroot()  # noqa: S314 - trusted repo files
    except ET.ParseError as exc:
        raise AddonError(f"{xml_path}: not well-formed XML: {exc}") from exc
    if root.tag != "addon":
        raise AddonError(f"{xml_path}: root element must be <addon>, got <{root.tag}>")
    missing = [a for a in REQUIRED_ATTRS if not (root.get(a) or "").strip()]
    if missing:
        raise AddonError(f"{xml_path}: missing required attribute(s): {', '.join(missing)}")
    addon_id = root.get("id", "").strip()
    version = root.get("version", "").strip()
    if not ADDON_ID_RE.match(addon_id):
        raise AddonError(f"{xml_path}: invalid add-on id {addon_id!r}")
    if not VERSION_RE.match(version):
        raise AddonError(f"{xml_path}: invalid version {version!r}")
    if addon_id != addon_dir.name:
        raise AddonError(
            f"{xml_path}: id {addon_id!r} does not match directory name {addon_dir.name!r}"
        )
    points = [e.get("point") for e in root.findall("extension")]
    if "xbmc.addon.metadata" not in points:
        raise AddonError(f"{xml_path}: no <extension point='xbmc.addon.metadata'>")
    return Addon(path=addon_dir, id=addon_id, version=version)


def discover(addons_root: Path) -> list[Addon]:
    """Find and validate every add-on below *addons_root*, sorted by id."""
    if not addons_root.is_dir():
        raise AddonError(f"{addons_root}: not a directory")
    dirs = sorted({p.parent for p in addons_root.rglob("addon.xml")})
    if not dirs:
        raise AddonError(f"{addons_root}: no add-ons found")
    addons = [parse_addon_xml(d) for d in dirs]
    ids = [a.id for a in addons]
    dupes = sorted({i for i in ids if ids.count(i) > 1})
    if dupes:
        raise AddonError(f"duplicate add-on id(s): {', '.join(dupes)}")
    return sorted(addons, key=lambda a: a.id)


def _included(path: Path) -> bool:
    if path.name in SKIP_NAMES or path.suffix in SKIP_SUFFIXES:
        return False
    return not any(part in SKIP_DIRS for part in path.parts)


def build_zip(addon: Addon, out_dir: Path) -> Path:
    """Write the reproducible zip for *addon* into *out_dir* and return its path."""
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / f"{addon.id}-{addon.version}.zip"
    files = sorted(
        (
            p
            for p in addon.path.rglob("*")
            if p.is_file() and _included(p.relative_to(addon.path))
        ),
        key=lambda p: p.relative_to(addon.path).as_posix(),
    )
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for path in files:
            arcname = f"{addon.id}/{path.relative_to(addon.path).as_posix()}"
            info = zipfile.ZipInfo(arcname, date_time=FIXED_TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = (0o100644 & 0xFFFF) << 16
            info.create_system = 3  # Unix, regardless of the build host
            zf.writestr(info, path.read_bytes(), compresslevel=9)
    return target


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_metadata(entries: list[tuple[Addon, Path]], out_dir: Path) -> tuple[Path, Path]:
    """Write ``SHA256SUMS`` and ``index.json`` for the built zips."""
    rows = []
    for addon, zip_path in sorted(entries, key=lambda e: e[1].name):
        rows.append(
            {
                "id": addon.id,
                "version": addon.version,
                "file": zip_path.name,
                "size": zip_path.stat().st_size,
                "sha256": sha256_file(zip_path),
            }
        )
    sums = out_dir / "SHA256SUMS"
    # Two spaces + name is the format ``sha256sum -c`` expects.
    sums.write_text("".join(f"{r['sha256']}  {r['file']}\n" for r in rows), encoding="utf-8", newline="\n")
    index = out_dir / "index.json"
    index.write_text(
        json.dumps({"addons": rows}, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    return sums, index


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--addons-dir", type=Path, default=Path("addons"))
    parser.add_argument("--out-dir", type=Path, default=Path("dist/addons"))
    parser.add_argument(
        "--check", action="store_true", help="validate add-ons only; build nothing"
    )
    args = parser.parse_args(argv)
    try:
        addons = discover(args.addons_dir)
    except AddonError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    if args.check:
        for a in addons:
            print(f"ok {a.id} {a.version}")
        return 0
    built = [(a, build_zip(a, args.out_dir)) for a in addons]
    write_metadata(built, args.out_dir)
    for _addon, zip_path in built:
        print(f"built {zip_path.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
