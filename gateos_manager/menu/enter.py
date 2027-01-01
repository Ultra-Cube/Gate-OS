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

"""EnterButton state machine for the Gate Menu (PROMPT-2 section 4).

Canonical model shared by the control API and mirrored by the QML
``EnterButton`` component. The machine has seven states:

``not_installed`` -> ``idle`` -> ``confirming`` -> ``switching`` -> ``active``
``idle``/``not_installed`` -> ``unavailable``        (policy/GPU/RAM/disk)
``switching``/``confirming`` -> ``failed``           (with rollback note)
``failed`` -> ``idle`` on retry, -> ``unavailable`` when the reason is permanent

Rules enforced here:

* only one switch at a time (``switching`` blocks new transitions);
* the switch is cancelable until ``point_of_no_return``;
* ``back_to_desktop`` is always reachable from ``active`` and ``switching``
  is the only state that may enter it (handled by the orchestrator, not here).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class EnterState(str, Enum):
    NOT_INSTALLED = "not_installed"
    IDLE = "idle"
    CONFIRMING = "confirming"
    SWITCHING = "switching"
    ACTIVE = "active"
    FAILED = "failed"
    UNAVAILABLE = "unavailable"


# States from which the user may press the button to begin a transition.
_PRESSABLE = frozenset({EnterState.NOT_INSTALLED, EnterState.IDLE, EnterState.FAILED})


@dataclass(frozen=True)
class EnterButtonSnapshot:
    """Immutable view of the button for renderers (QML/API/tests)."""

    state: EnterState
    label_key: str = ""
    detail: str = ""
    busy: bool = False
    cancellable: bool = False
    can_retry: bool = False
    extra: dict[str, Any] = field(default_factory=dict)


class InvalidTransition(RuntimeError):
    """Raised when a transition is not allowed from the current state."""


class EnterButton:
    """Mutable state machine. Feed it facts; ask it for the snapshot.

    ``facts`` is a mapping with optional keys:

    * ``installed`` (bool)      - environment bundle present
    * ``active`` (bool)         - environment is the running one
    * ``available`` (bool)      - policy/GPU/RAM/disk checks pass
    * ``unavailable_reason``    - actionable text when available is False
    * ``setup_supported`` (bool)- on-demand bundle download exists
    """

    def __init__(self, facts: dict[str, Any] | None = None, *, dry_run: bool = False) -> None:
        self._facts = dict(facts or {})
        self._state = EnterState.IDLE
        self._pending: dict[str, Any] | None = None
        self._failure: str = ""
        self._point_of_no_return = False
        self.dry_run = dry_run
        self._recompute_base_state()

    # -- facts ---------------------------------------------------------------

    def update_facts(self, facts: dict[str, Any]) -> None:
        """Refresh environment facts. Recomputes base state unless mid-switch."""
        self._facts.update(facts)
        if self._state not in (EnterState.CONFIRMING, EnterState.SWITCHING):
            self._recompute_base_state()

    def _recompute_base_state(self) -> None:
        if self._state in (EnterState.CONFIRMING, EnterState.SWITCHING):
            return
        if self._state is EnterState.ACTIVE:
            # Stay active unless facts say the environment is gone.
            if self._facts.get("active") is False:
                self._state = EnterState.IDLE
            return
        if self._facts.get("active"):
            self._state = EnterState.ACTIVE
            return
        if self._facts.get("available") is False:
            self._state = EnterState.UNAVAILABLE
        elif self._facts.get("installed") is False:
            self._state = EnterState.NOT_INSTALLED if self._facts.get("setup_supported", True) else EnterState.UNAVAILABLE
        elif self._state is EnterState.FAILED and self._facts.get("installed", True):
            # A transient failure stays visible until retry or facts change.
            return
        else:
            self._state = EnterState.IDLE

    # -- transitions ---------------------------------------------------------

    def press(self) -> EnterState:
        """Primary button press. Returns the new state."""
        if self._state is EnterState.NOT_INSTALLED:
            self._begin_setup()
        elif self._state is EnterState.IDLE:
            self._state = EnterState.CONFIRMING
            self._pending = {"kind": "switch"}
        elif self._state is EnterState.FAILED:
            self.retry()
        elif self._state is EnterState.UNAVAILABLE:
            raise InvalidTransition("enter is unavailable; reason must be shown instead")
        elif self._state is EnterState.ACTIVE:
            raise InvalidTransition("already in this environment")
        else:
            raise InvalidTransition(f"cannot press in state {self._state.value}")
        return self._state

    def _begin_setup(self) -> None:
        if self.dry_run:
            # Dry run reports intent only; nothing is downloaded.
            self._state = EnterState.IDLE
            self._pending = {"kind": "setup", "dry_run": True}
            return
        self._pending = {"kind": "setup"}
        # The bundle download is handled by the updater/orchestrator; the UI
        # observes progress through update_facts(installed=True) on completion.
        self._state = EnterState.SWITCHING

    def confirm(self) -> EnterState:
        """ConfirmSheet 'Enter' pressed."""
        if self._state is not EnterState.CONFIRMING or self._pending is None:
            raise InvalidTransition("nothing to confirm")
        if self.dry_run:
            self._pending = None
            self._state = EnterState.IDLE
            return self._state
        self._state = EnterState.SWITCHING
        return self._state

    def cancel(self) -> EnterState:
        """ConfirmSheet 'Cancel' or Escape. Not allowed past point of no return."""
        if self._point_of_no_return:
            raise InvalidTransition("switch passed the point of no return")
        if self._state is EnterState.CONFIRMING:
            self._pending = None
            self._state = EnterState.IDLE
            self._recompute_base_state()
        elif self._state is EnterState.NOT_INSTALLED and self._pending and self._pending.get("kind") == "setup":
            self._pending = None
            self._state = EnterState.NOT_INSTALLED
        else:
            raise InvalidTransition(f"cannot cancel in state {self._state.value}")
        return self._state

    def point_of_no_return(self) -> None:
        """Called by the orchestrator when rollback is no longer possible."""
        if self._state is not EnterState.SWITCHING:
            raise InvalidTransition("point of no return only applies while switching")
        self._point_of_no_return = True

    def succeeded(self, *, now_active: bool = True) -> EnterState:
        """Switch or setup completed."""
        if self._state not in (EnterState.SWITCHING,):
            raise InvalidTransition("success only applies while switching")
        self._pending = None
        self._point_of_no_return = False
        if now_active:
            self._facts["active"] = True
            self._state = EnterState.ACTIVE
        else:
            # Setup finished but the env is not active yet.
            self._facts["installed"] = True
            self._state = EnterState.IDLE
        return self._state

    def failed(self, reason: str) -> EnterState:
        """Switch or setup failed. Rollback is reported by the orchestrator."""
        if self._state not in (EnterState.SWITCHING, EnterState.CONFIRMING):
            raise InvalidTransition("failure only applies during a transition")
        self._pending = None
        self._point_of_no_return = False
        self._failure = reason or "unknown"
        self._facts["active"] = False
        self._state = EnterState.FAILED
        return self._state

    def retry(self) -> EnterState:
        """Retry button on the failed state."""
        if self._state is not EnterState.FAILED:
            raise InvalidTransition("retry only applies from failed")
        self._failure = ""
        if self._facts.get("installed") is False:
            self._state = EnterState.NOT_INSTALLED
        else:
            self._state = EnterState.IDLE
        return self._state

    # -- queries ---------------------------------------------------------------

    @property
    def state(self) -> EnterState:
        return self._state

    @property
    def pending(self) -> dict[str, Any] | None:
        return dict(self._pending) if self._pending else None

    @property
    def failure(self) -> str:
        return self._failure

    @property
    def cancellable(self) -> bool:
        return self._state in (EnterState.CONFIRMING, EnterState.NOT_INSTALLED) or (
            self._state is EnterState.SWITCHING and not self._point_of_no_return
        )

    def snapshot(self) -> EnterButtonSnapshot:
        state = self._state
        if state is EnterState.NOT_INSTALLED:
            label_key, detail = "enter.setup", "not_installed"
        elif state is EnterState.IDLE:
            label_key, detail = "enter.idle", ""
        elif state is EnterState.CONFIRMING:
            label_key, detail = "enter.confirming", ""
        elif state is EnterState.SWITCHING:
            label_key, detail = "enter.switching", ""
        elif state is EnterState.ACTIVE:
            label_key, detail = "enter.active", ""
        elif state is EnterState.FAILED:
            label_key, detail = "enter.failed", self._failure
        else:
            reason = self._facts.get("unavailable_reason", "")
            label_key, detail = "enter.unavailable", str(reason)
        return EnterButtonSnapshot(
            state=state,
            label_key=label_key,
            detail=detail,
            busy=state in (EnterState.CONFIRMING, EnterState.SWITCHING),
            cancellable=self.cancellable,
            can_retry=state is EnterState.FAILED,
            extra={"pending": self.pending, "dry_run": self.dry_run},
        )
