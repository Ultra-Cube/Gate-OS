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

"""Tests for verified desktop-session adapter discovery."""
from __future__ import annotations

import pytest

from gateos_manager.ui.shell_adapter import (
    DEFAULT_SHELL_ADAPTERS,
    CallbackShellAdapter,
    PlasmaShellAdapter,
    ShellAdapterRegistry,
)


def test_production_registry_exposes_only_the_verified_plasma_host():
    assert DEFAULT_SHELL_ADAPTERS.shell_ids == ("plasma",)
    adapter = DEFAULT_SHELL_ADAPTERS.create(
        "plasma", on_switch_cb=lambda _name, _success, _detail: None
    )
    assert isinstance(adapter, PlasmaShellAdapter)


def test_dde_seam_is_not_selectable_as_a_verified_host():
    with pytest.raises(LookupError, match="not available: dde"):
        DEFAULT_SHELL_ADAPTERS.create(
            "dde", on_switch_cb=lambda _name, _success, _detail: None
        )


def test_registry_rejects_duplicate_and_malformed_ids():
    registry = ShellAdapterRegistry()

    def factory():
        return CallbackShellAdapter(on_switch_cb=lambda *_args: None)

    registry.register("headless", factory)

    with pytest.raises(ValueError, match="already registered"):
        registry.register("headless", factory)
    with pytest.raises(ValueError, match="invalid shell adapter id"):
        registry.register("-bad", factory)


def test_factory_must_return_a_shell_adapter():
    registry = ShellAdapterRegistry()
    registry.register("bad-host", lambda: object())  # type: ignore[arg-type,return-value]

    with pytest.raises(TypeError, match="invalid adapter"):
        registry.create("bad-host")
