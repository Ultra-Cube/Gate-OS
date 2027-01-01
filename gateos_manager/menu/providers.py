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

"""Data provider contract for Gate Menu live content (PROMPT-2 section 5).

Providers are read-only by default and always return exactly one of five
states: ``loading``, ``ok``, ``stale``, ``error``, ``unconfigured``. The menu
renders the last cached snapshot first and never blocks on a provider; nothing
polls while the menu is closed because fetching is explicit (``fetch`` is only
called by the renderer while visible, honouring ``refresh.interval_s`` and
``on_focus``).

Privacy: providers needing accounts or the network declare ``permissions``
and a ``privacyClass``; the registry refuses to fetch them until the user has
consented (``consented`` set on the registry or per provider).
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Protocol, runtime_checkable


class ProviderState(str, Enum):
    LOADING = "loading"
    OK = "ok"
    STALE = "stale"
    ERROR = "error"
    UNCONFIGURED = "unconfigured"


# Permissions that require explicit opt-in before any fetch.
_OPT_IN_PERMISSIONS = frozenset({"network", "accounts", "cloud", "location", "microphone"})


@dataclass(frozen=True)
class ProviderResult:
    """One provider fetch outcome. ``data`` is JSON-serialisable."""

    state: ProviderState
    data: Any = None
    error: str = ""
    fetched_at: float = 0.0
    stale_after_s: float = 0.0

    @property
    def ok(self) -> bool:
        return self.state in (ProviderState.OK, ProviderState.STALE)


@runtime_checkable
class Provider(Protocol):
    """Structural contract every provider implements."""

    id: str
    title: str
    permissions: tuple[str, ...]
    privacy_class: str
    refresh_interval_s: float
    refresh_on_focus: bool
    offline_fallback: str

    def fetch(self, context: dict[str, Any]) -> ProviderResult: ...


class ProviderError(RuntimeError):
    """Raised inside fetch; converted to ProviderState.ERROR by the registry."""


class MockProvider:
    """Deterministic provider for tests, the web simulator and menu previews.

    ``script`` maps a call index to either a ProviderResult, an exception, or a
    plain payload (wrapped as OK). An empty script always returns UNCONFIGURED.
    """

    def __init__(
        self,
        provider_id: str,
        *,
        title: str = "Mock",
        script: list[Any] | None = None,
        permissions: tuple[str, ...] = (),
        privacy_class: str = "public",
        refresh_interval_s: float = 0.0,
        refresh_on_focus: bool = True,
        offline_fallback: str = "placeholder",
        delay_s: float = 0.0,
    ) -> None:
        self.id = provider_id
        self.title = title
        self.permissions = permissions
        self.privacy_class = privacy_class
        self.refresh_interval_s = refresh_interval_s
        self.refresh_on_focus = refresh_on_focus
        self.offline_fallback = offline_fallback
        self._script = list(script or [])
        self._calls = 0
        self._delay = delay_s
        self.last_context: dict[str, Any] | None = None

    @property
    def call_count(self) -> int:
        return self._calls

    def fetch(self, context: dict[str, Any]) -> ProviderResult:
        self._calls += 1
        self.last_context = dict(context)
        if self._delay:
            time.sleep(self._delay)
        if not self._script:
            return ProviderResult(ProviderState.UNCONFIGURED, error="no script")
        item = self._script[min(self._calls - 1, len(self._script) - 1)]
        if isinstance(item, ProviderResult):
            return item
        if isinstance(item, Exception):
            raise item
        return ProviderResult(ProviderState.OK, data=item, fetched_at=time.time())


class ConsentRequired(PermissionError):
    """Raised when a provider needs opt-in consent that has not been given."""


@dataclass
class ProviderRegistry:
    """Registry + cache. Fetching is explicit; the registry never polls."""

    providers: dict[str, Provider] = field(default_factory=dict)
    consented: set[str] = field(default_factory=set)
    _cache: dict[str, ProviderResult] = field(default_factory=dict)
    _fetched_monotonic: dict[str, float] = field(default_factory=dict)

    def register(self, provider: Provider) -> None:
        self.providers[provider.id] = provider

    def consent(self, provider_id: str) -> None:
        self.consented.add(provider_id)

    def revoke(self, provider_id: str) -> None:
        self.consented.discard(provider_id)
        self._cache.pop(provider_id, None)

    def _needs_consent(self, provider: Provider) -> bool:
        return bool(set(provider.permissions) & _OPT_IN_PERMISSIONS) and provider.id not in self.consented

    def needs_consent(self, provider_id: str) -> bool:
        """True when the provider exists, is enabled, and still lacks opt-in."""
        provider = self.providers.get(provider_id)
        return provider is not None and self._needs_consent(provider)

    def fetch(self, provider_id: str, context: dict[str, Any] | None = None) -> ProviderResult:
        """Fetch one provider. Returns a result for every outcome; never raises
        for provider-internal failures (they become ERROR results)."""
        provider = self.providers.get(provider_id)
        if provider is None:
            return ProviderResult(ProviderState.UNCONFIGURED, error=f"unknown provider {provider_id}")
        if getattr(provider, "enabled", True) is False:
            return ProviderResult(ProviderState.UNCONFIGURED, error="provider disabled")
        if self._needs_consent(provider):
            return ProviderResult(ProviderState.UNCONFIGURED, error="consent required")
        now = time.monotonic()
        last = self._fetched_monotonic.get(provider_id)
        interval = float(getattr(provider, "refresh_interval_s", 0.0) or 0.0)
        cached = self._cache.get(provider_id)
        if cached is not None and interval > 0 and last is not None and (now - last) < interval:
            return cached
        try:
            result = provider.fetch(context or {})
        except ConsentRequired:
            return ProviderResult(ProviderState.UNCONFIGURED, error="consent required")
        except Exception as exc:  # provider bugs must not crash the menu
            result = ProviderResult(ProviderState.ERROR, error=str(exc)[:200], fetched_at=time.time())
        if result.state is ProviderState.OK:
            self._cache[provider_id] = result
            self._fetched_monotonic[provider_id] = now
        return result

    def cached(self, provider_id: str) -> ProviderResult | None:
        return self._cache.get(provider_id)


def result_to_wire(result: ProviderResult) -> dict[str, Any]:
    """Serialise for the API/QML boundary."""
    return {
        "state": result.state.value,
        "data": result.data,
        "error": result.error,
        "fetched_at": result.fetched_at,
        "stale_after_s": result.stale_after_s,
    }
