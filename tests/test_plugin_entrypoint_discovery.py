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

import importlib.metadata
import os

from gateos_manager.plugins.registry import discover_entrypoint_plugins


def test_discover_entrypoint_plugins_empty(monkeypatch):
    # Patch importlib.metadata.entry_points to return empty for our group
    monkeypatch.setattr(importlib.metadata, "entry_points", lambda: {"gateos.plugins": []})
    plugins = discover_entrypoint_plugins(group="gateos.plugins")
    assert plugins == []

def test_discover_entrypoint_plugins_found(monkeypatch):
    class DummyEP:
        name = "dummy"
        value = "dummy_plugin.module:entry"
        def load(self):
            return lambda: "plugin-loaded"
    class DummyEPs:
        def select(self, group=None):
            if group == "gateos.plugins":
                return [DummyEP()]
            return []
    monkeypatch.setattr(importlib.metadata, "entry_points", lambda: DummyEPs())
    # Allow unsigned in test (no dist metadata for dummy plugin)
    monkeypatch.setenv("GATEOS_ALLOW_UNSIGNED_PLUGINS", "true")
    plugins = discover_entrypoint_plugins(group="gateos.plugins")
    assert plugins[0]() == "plugin-loaded"

def test_discover_entrypoint_plugins_disabled(monkeypatch):
    os.environ["GATEOS_DISABLE_ENTRYPOINT_PLUGINS"] = "1"
    plugins = discover_entrypoint_plugins(group="gateos.plugins")
    assert plugins == []
    del os.environ["GATEOS_DISABLE_ENTRYPOINT_PLUGINS"]
