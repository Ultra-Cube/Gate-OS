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

"""Provider contract tests: five result states, consent, caching, no polling."""
from __future__ import annotations

import pytest

from gateos_manager.menu.providers import (
    ConsentRequired,
    MockProvider,
    ProviderRegistry,
    ProviderResult,
    ProviderState,
    result_to_wire,
)


def _reg(*providers):
    reg = ProviderRegistry()
    for p in providers:
        reg.register(p)
    return reg


def test_all_five_states_are_distinct():
    states = {s.value for s in ProviderState}
    assert states == {"loading", "ok", "stale", "error", "unconfigured"}


def test_ok_result_carries_data():
    p = MockProvider("weather.default", script=[{"temp": 21}])
    res = _reg(p).fetch("weather.default")
    assert res.state is ProviderState.OK
    assert res.data == {"temp": 21}
    assert res.ok is True


def test_stale_result_is_ok_but_marked():
    res = ProviderResult(ProviderState.STALE, data={"a": 1}, fetched_at=1.0)
    assert res.ok is True
    assert res.state is ProviderState.STALE


def test_error_result_from_exception():
    p = MockProvider("bad", script=[RuntimeError("boom")])
    res = _reg(p).fetch("bad")
    assert res.state is ProviderState.ERROR
    assert "boom" in res.error


def test_unconfigured_when_no_script():
    p = MockProvider("empty")
    res = _reg(p).fetch("empty")
    assert res.state is ProviderState.UNCONFIGURED


def test_unconfigured_for_unknown_provider():
    res = _reg().fetch("missing.provider")
    assert res.state is ProviderState.UNCONFIGURED


def test_loading_state_is_representable():
    res = ProviderResult(ProviderState.LOADING)
    assert res.ok is False
    assert res.state is ProviderState.LOADING


def test_network_provider_requires_consent():
    p = MockProvider("weather.default", permissions=("network",), script=[{"t": 1}])
    reg = _reg(p)
    res = reg.fetch("weather.default")
    assert res.state is ProviderState.UNCONFIGURED
    assert "consent" in res.error
    assert p.call_count == 0  # never fetched without consent


def test_consent_allows_fetch():
    p = MockProvider("weather.default", permissions=("network",), script=[{"t": 1}])
    reg = _reg(p)
    reg.consent("weather.default")
    assert reg.fetch("weather.default").state is ProviderState.OK


def test_revoke_consent_clears_cache():
    p = MockProvider("weather.default", permissions=("network",), script=[{"t": 1}])
    reg = _reg(p)
    reg.consent("weather.default")
    reg.fetch("weather.default")
    reg.revoke("weather.default")
    res = reg.fetch("weather.default")
    assert res.state is ProviderState.UNCONFIGURED


def test_disabled_provider_is_unconfigured():
    p = MockProvider("off", script=[{"x": 1}])
    p.enabled = False
    res = _reg(p).fetch("off")
    assert res.state is ProviderState.UNCONFIGURED


def test_interval_cache_prevents_refetch():
    p = MockProvider("clk", script=[{"t": 1}], refresh_interval_s=3600)
    reg = _reg(p)
    reg.fetch("clk")
    reg.fetch("clk")
    assert p.call_count == 1  # second call served from cache


def test_zero_interval_always_fetches():
    p = MockProvider("clk", script=[{"t": 1}], refresh_interval_s=0)
    reg = _reg(p)
    reg.fetch("clk")
    reg.fetch("clk")
    assert p.call_count == 2


def test_fetch_is_explicit_no_polling():
    """The registry has no timer: call_count only grows on fetch()."""
    p = MockProvider("m", script=[{"v": 1}], refresh_interval_s=1)
    reg = _reg(p)
    assert p.call_count == 0
    reg.fetch("m")
    assert p.call_count == 1


def test_consent_required_exception_maps_to_unconfigured():
    p = MockProvider("c", script=[ConsentRequired("need auth")])
    res = _reg(p).fetch("c")
    assert res.state is ProviderState.UNCONFIGURED


def test_wire_format():
    res = ProviderResult(ProviderState.OK, data={"x": 1}, fetched_at=12.0)
    wire = result_to_wire(res)
    assert wire["state"] == "ok"
    assert wire["data"] == {"x": 1}
