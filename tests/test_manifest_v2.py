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

"""Manifest v2.0 (upstream-untouched) schema and example validation."""
from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from gateos_manager.manifest.loader import ManifestValidationError, load_manifest

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_V2 = ROOT / "gateos_manager" / "manifest" / "schemas" / "environment-manifest-v2.yaml"
UPSTREAM_EXAMPLES = sorted((ROOT / "examples" / "upstream").glob("*.v2.yaml"))
RUN_MODES = {"shell-host", "service", "on-demand", "session"}
SOURCES = {"apt", "flatpak", "oci", "git", "vendor"}
REDIST = {"bundled", "optional", "user-downloaded"}
SURFACES = {"cli", "url-scheme", "dbus", "json-rpc", "rest", "ipc",
            "config-dir", "plugin-dir", "desktop-file", "systemd-dropin", "patch-series",
            "addon", "skin", "mpris"}
POLICIES = {"keep", "freeze", "stop"}


def _docs():
    return {p.name: yaml.safe_load(p.read_text(encoding="utf-8")) for p in UPSTREAM_EXAMPLES}


def test_v2_schema_file_exists_and_declares_2_0():
    schema = yaml.safe_load(SCHEMA_V2.read_text(encoding="utf-8"))
    assert schema["version"] == "2.0"
    assert "components" in schema["properties"]["spec"]["properties"]


def test_v2_examples_exist_for_all_seven_environments():
    names = {p.name for p in UPSTREAM_EXAMPLES}
    for env in ("everyday", "gaming", "dev", "design", "media", "security", "business"):
        assert f"{env}.v2.yaml" in names, f"missing upstream draft for {env}"


@pytest.mark.parametrize("path", UPSTREAM_EXAMPLES, ids=lambda p: p.name)
def test_v2_example_validates_against_schema(path):
    load_manifest(path, SCHEMA_V2)


@pytest.mark.parametrize("path", UPSTREAM_EXAMPLES, ids=lambda p: p.name)
def test_v2_components_follow_upstream_untouched_rules(path):
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    components = doc["spec"]["components"]
    assert components, "v2 manifest must declare components"
    for comp in components:
        up = comp["upstream"]
        assert up["source"] in SOURCES
        assert up.get("version_range") or up.get("digest"), \
            f"{comp['id']}: needs version_range or pinned digest"
        assert comp["runMode"] in RUN_MODES
        lic = comp["license"]
        assert lic["spdx"] and lic["redistribution"] in REDIST
        bg = comp["backgroundPolicy"]
        assert bg["inactive"] in POLICIES
        for surface in comp.get("integration", {}).get("surface", []):
            assert surface in SURFACES
        # patch-series is a last resort: it must ship Gate-OS-owned artifacts too
        if "patch-series" in comp.get("integration", {}).get("surface", []):
            assert comp["integration"].get("ours"), \
                f"{comp['id']}: patch-series requires ADR + owned artifacts listed"
        for test_path in comp.get("contractTests", []):
            assert (ROOT / test_path).exists(), f"{comp['id']}: missing contract test {test_path}"


def test_v2_rejects_unknown_runmode():
    doc = yaml.safe_load(UPSTREAM_EXAMPLES[0].read_text(encoding="utf-8"))
    doc["spec"]["components"][0]["runMode"] = "daemon"
    bad = UPSTREAM_EXAMPLES[0].parent / "_bad.v2.yaml"
    bad.write_text(yaml.safe_dump(doc), encoding="utf-8")
    try:
        with pytest.raises(ManifestValidationError):
            load_manifest(bad, SCHEMA_V2)
    finally:
        bad.unlink()


def test_v2_kodi_is_shell_host_in_media():
    doc = yaml.safe_load((ROOT / "examples" / "upstream" / "media.v2.yaml").read_text(encoding="utf-8"))
    kodi = next(c for c in doc["spec"]["components"] if c["id"] == "kodi")
    assert kodi["runMode"] == "shell-host"
    assert "skin" in kodi["integration"]["surface"]
    assert "service.gateos.bridge" in kodi["integration"]["ours"]
