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

"""EnterButton state machine tests — all seven states and transition rules."""
from __future__ import annotations

import pytest

from gateos_manager.menu.enter import EnterButton, EnterState, InvalidTransition


def _btn(**facts):
    base = {"installed": True, "active": False, "available": True, "setup_supported": True}
    base.update(facts)
    # dry_run is a constructor flag, not an environment fact.
    dry_run = base.pop("dry_run", False)
    return EnterButton(base, dry_run=dry_run)


def test_idle_is_default_for_installed_available_env():
    assert _btn().state is EnterState.IDLE


def test_not_installed_state():
    btn = _btn(installed=False)
    assert btn.state is EnterState.NOT_INSTALLED


def test_not_installed_without_setup_is_unavailable():
    btn = _btn(installed=False, setup_supported=False)
    assert btn.state is EnterState.UNAVAILABLE


def test_unavailable_state_with_reason():
    btn = _btn(available=False, unavailable_reason="requires Vulkan")
    assert btn.state is EnterState.UNAVAILABLE
    assert btn.snapshot().detail == "requires Vulkan"


def test_active_state():
    assert _btn(active=True).state is EnterState.ACTIVE


def test_press_idle_opens_confirming():
    btn = _btn()
    assert btn.press() is EnterState.CONFIRMING
    assert btn.pending == {"kind": "switch"}


def test_confirm_moves_to_switching():
    btn = _btn()
    btn.press()
    assert btn.confirm() is EnterState.SWITCHING


def test_cancel_from_confirming_returns_to_idle():
    btn = _btn()
    btn.press()
    assert btn.cancel() is EnterState.IDLE
    assert btn.pending is None


def test_press_not_installed_begins_setup_switching():
    btn = _btn(installed=False)
    assert btn.press() is EnterState.SWITCHING
    assert btn.pending == {"kind": "setup"}


def test_setup_success_without_activation_returns_idle():
    btn = _btn(installed=False)
    btn.press()
    assert btn.succeeded(now_active=False) is EnterState.IDLE


def test_switch_success_marks_active():
    btn = _btn()
    btn.press()
    btn.confirm()
    assert btn.succeeded() is EnterState.ACTIVE
    assert btn.state is EnterState.ACTIVE


def test_failed_then_retry_returns_idle():
    btn = _btn()
    btn.press()
    btn.confirm()
    assert btn.failed("orchestrator timeout") is EnterState.FAILED
    assert btn.failure == "orchestrator timeout"
    assert btn.snapshot().can_retry is True
    assert btn.retry() is EnterState.IDLE
    assert btn.state is EnterState.IDLE


def test_failed_retry_when_uninstalled_returns_not_installed():
    btn = _btn(installed=False)
    btn.press()
    btn.failed("download failed")
    assert btn.retry() is EnterState.NOT_INSTALLED


def test_point_of_no_return_blocks_cancel():
    btn = _btn()
    btn.press()
    btn.confirm()
    btn.point_of_no_return()
    with pytest.raises(InvalidTransition):
        btn.cancel()


def test_cannot_press_in_switching():
    btn = _btn()
    btn.press()
    btn.confirm()
    with pytest.raises(InvalidTransition):
        btn.press()


def test_cannot_confirm_without_pending():
    btn = _btn()
    with pytest.raises(InvalidTransition):
        btn.confirm()


def test_cannot_press_when_unavailable():
    btn = _btn(available=False, unavailable_reason="policy blocked")
    with pytest.raises(InvalidTransition):
        btn.press()


def test_cannot_press_when_active():
    btn = _btn(active=True)
    with pytest.raises(InvalidTransition):
        btn.press()


def test_dry_run_never_enters_switching():
    btn = _btn(dry_run=True)
    assert btn.press() is EnterState.CONFIRMING
    assert btn.confirm() is EnterState.IDLE
    assert btn.state is EnterState.IDLE


def test_dry_run_setup_is_noop():
    btn = _btn(installed=False, dry_run=True)
    btn.press()
    assert btn.state is EnterState.IDLE
    assert btn.pending == {"kind": "setup", "dry_run": True}


def test_only_one_switch_at_a_time():
    btn = _btn()
    btn.press()
    btn.confirm()
    # A second press while switching is rejected.
    with pytest.raises(InvalidTransition):
        btn.press()


def test_update_facts_transitions_idle_to_unavailable():
    btn = _btn()
    btn.update_facts({"available": False, "unavailable_reason": "low disk"})
    assert btn.state is EnterState.UNAVAILABLE


def test_update_facts_to_active():
    btn = _btn()
    btn.update_facts({"active": True})
    assert btn.state is EnterState.ACTIVE


def test_snapshot_labels_cover_all_states():
    cases = [
        (_btn(), EnterState.IDLE),
        (_btn(installed=False), EnterState.NOT_INSTALLED),
        (_btn(available=False, unavailable_reason="x"), EnterState.UNAVAILABLE),
        (_btn(active=True), EnterState.ACTIVE),
    ]
    for btn, expected in cases:
        snap = btn.snapshot()
        assert snap.state is expected
        assert snap.label_key.startswith("enter.")
