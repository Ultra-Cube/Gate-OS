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

"""Callback binding point for a possible DDE panel integration.

No supported DDE plugin API or Ubuntu package source has been verified, so
this module deliberately does not import or register with DDE components.
"""
from __future__ import annotations

from gateos_manager.ui.shell_adapter import DDEShellAdapter, ShellAdapter

# A callback bridge is not a DDE panel plugin. Keep this explicit until a
# supported DDE integration API has been implemented and verified.
DDE_AVAILABLE = False


class DDEPanelPlugin:
    """Future DDE panel binding that only forwards injected host callbacks.

    Args:
        adapter: :class:`~gateos_manager.ui.shell_adapter.ShellAdapter` that
            receives switch events. Defaults to :class:`NullShellAdapter`.
    """

    PLUGIN_ID = "io.gateos.DDEPanelAdapter"
    PLUGIN_VERSION = "0.2"

    def __init__(self, adapter: ShellAdapter | None = None) -> None:
        self._adapter = adapter or DDEShellAdapter(
            on_switch_cb=lambda _name, _success, _detail: None,
        )
        self._envs: list[str] = []

    def set_environments(self, env_names: list[str]) -> None:
        """Forward an updated environment list to the configured adapter."""
        self._envs = list(env_names)
        self._adapter.on_env_list_changed(self._envs)

    def notify_switch(self, env_name: str, success: bool, detail: str = "") -> None:
        """Forward a switch result to the configured adapter."""
        self._adapter.on_switch(env_name, success, detail)

    def notify_switch_start(self, env_name: str) -> None:
        """Forward a switch-start event to the configured adapter."""
        self._adapter.on_switch_start(env_name)
