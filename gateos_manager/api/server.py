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

"""FastAPI control API (experimental)."""
from __future__ import annotations

import os
import uuid
from contextlib import asynccontextmanager, suppress
from pathlib import Path
from typing import Any

from fastapi import Depends, FastAPI, HTTPException, Request, Response, Security
from fastapi.security.api_key import APIKeyHeader
from pydantic import BaseModel

from gateos_manager import __version__ as _GATEOS_VERSION
from gateos_manager.api.auth import (
    _load_token,
    _oidc_enabled,
    rotate_token,
    verify_oidc_token,
    verify_token,
)
from gateos_manager.api.rate_limit import consume as rate_consume
from gateos_manager.api.websocket import _make_message, broadcast_sync
from gateos_manager.api.websocket import router as ws_router
from gateos_manager.logging.structured import info
from gateos_manager.manifest.loader import ManifestValidationError, load_manifest
from gateos_manager.plugins.registry import discover_entrypoint_plugins
from gateos_manager.switch.orchestrator import switch_environment as orchestrate_switch
from gateos_manager.telemetry.emitter import emit as telemetry_emit
from gateos_manager.telemetry.emitter import flush as telemetry_flush
from gateos_manager.telemetry.prometheus import registry as _metrics_registry

api_key_scheme = APIKeyHeader(name="x-token", auto_error=False)


def require_auth(request: Request, x_token: str | None = Security(api_key_scheme)) -> None:
    """Reject unauthenticated callers on endpoints that expose state.

    Read endpoints were open unconditionally: any local process could enumerate
    the environments and scrape the metrics. With no credential configured,
    enforcing mode denies (see gateos_manager.api.auth.verify_token); the
    permissive posture, which is opt-in, allows. A local-only bind for /metrics
    would be the alternative to authenticating it.
    """
    bearer = request.headers.get("Authorization", "").removeprefix("Bearer ").strip() or None
    if not (verify_oidc_token(bearer) or verify_token(x_token)):
        raise HTTPException(status_code=401, detail="Unauthorized")

@asynccontextmanager
async def lifespan(app: FastAPI):  # pragma: no cover - minimal setup
    # Startup logic: discover plugins & load environments
    discover_entrypoint_plugins()
    _load_all(Path("docs/architecture/schemas/environment-manifest.schema.yaml"))
    yield
    # Shutdown logic
    info("api.shutdown")


app = FastAPI(
    title="Gate-OS Control API",
    version=_GATEOS_VERSION,
    description="Control API for Gate-OS (experimental). Token auth with optional rate limits.",
    contact={"name": "Ultra Cube Tech"},
    lifespan=lifespan,
)


@app.middleware("http")
async def _metrics_middleware(request: Request, call_next):
    response = await call_next(request)
    _metrics_registry.inc(
        "gateos_api_requests_total",
        labels={
            "method": request.method,
            "path": request.url.path,
            "status_code": str(response.status_code),
        },
    )
    return response


@app.get("/metrics", tags=["Observability"], dependencies=[Depends(require_auth)],
         summary="Prometheus metrics",
         description="Returns Prometheus text format metrics for scraping.")
def metrics_endpoint() -> Response:
    body = _metrics_registry.text_exposition()
    return Response(content=body, media_type="text/plain; version=0.0.4; charset=utf-8")


app.include_router(ws_router)
from gateos_manager.drivers.api import build_router as _drivers_router  # noqa: E402

app.include_router(_drivers_router(require_auth))


class EnvironmentSummary(BaseModel):
    name: str
    category: str
    brand: str | None = None


class SwitchResponse(BaseModel):
    status: str
    environment: str
    correlation_id: str


class RotateTokenResponse(BaseModel):
    token: str
    message: str


class ShutdownResponse(BaseModel):
    status: str
    message: str

_ENV_CACHE: dict[str, dict[str, Any]] = {}


def _load_all(schema_path: Path) -> None:
    examples = Path("examples/environments")
    if not examples.exists():
        return
    for f in examples.glob("*.yaml"):
        try:
            data = load_manifest(f, schema_path)
            _ENV_CACHE[data["metadata"]["name"]] = data
        except ManifestValidationError:
            continue


@app.get("/environments", response_model=list[EnvironmentSummary], dependencies=[Depends(require_auth)])
def list_environments() -> list[EnvironmentSummary]:  # pragma: no cover - thin wrapper
    return [EnvironmentSummary(name=k, category=v["spec"]["profile"]["category"], brand=(v.get("metadata") or {}).get("brand")) for k, v in sorted(_ENV_CACHE.items())]


@app.get("/environments/{name}", dependencies=[Depends(require_auth)])
def get_environment(name: str) -> dict[str, Any]:  # pragma: no cover
    if name not in _ENV_CACHE:
        raise HTTPException(status_code=404, detail="Environment not found")
    return _ENV_CACHE[name]


@app.post(
    "/auth/rotate-token",
    response_model=RotateTokenResponse,
    tags=["Auth"],
    summary="Rotate API token (admin only)",
    description=(
        "Generates a new random API token and replaces the current one. "
        "Requires the current valid token in the x-token header. "
        "The new token is returned once and must be stored by the caller."
    ),
    responses={401: {"description": "Unauthorized"}},
)
def rotate_token_endpoint(
    x_token: str | None = Security(api_key_scheme),
) -> RotateTokenResponse:
    if _load_token() is None and not _oidc_enabled():
        raise HTTPException(status_code=401, detail="Authentication must be configured")
    if not (verify_token(x_token) or verify_oidc_token(x_token)):
        raise HTTPException(status_code=401, detail="Unauthorized")
    new_tok = rotate_token()
    info("auth.token.rotated")
    return RotateTokenResponse(token=new_tok, message="Token rotated successfully")


@app.post("/switch/{name}", response_model=SwitchResponse, tags=["Switch"],
          summary="Switch to environment (token required)",
          description="Switches to the specified environment. Requires x-token header.",
          responses={401: {"description": "Unauthorized"}, 429: {"description": "Rate limit exceeded"}})
def switch_environment(
    name: str,
    request: Request,
    response: Response,
    x_token: str | None = Security(api_key_scheme),
    x_client_id: str | None = None  # retained for backward compatibility (query param usage)
) -> SwitchResponse:
    # Accept either static token or OIDC bearer token
    bearer = request.headers.get("Authorization", "").removeprefix("Bearer ").strip() or None
    authed = verify_oidc_token(bearer) or verify_token(x_token)
    if not authed:
        raise HTTPException(status_code=401, detail="Unauthorized")
    # Prefer explicit function param (query), then header, else anon
    header_client_id = request.headers.get("x-client-id")
    client_key = x_client_id or header_client_id or "anon"
    allowed, limit, remaining, reset_at = rate_consume(f"switch:{client_key}")
    if limit is not None:
        response.headers["X-RateLimit-Limit"] = str(limit)
        response.headers["X-RateLimit-Remaining"] = str(remaining)
        if reset_at is not None:
            response.headers["X-RateLimit-Reset"] = str(int(reset_at))
    if not allowed:
        raise HTTPException(status_code=429, detail="Rate limit exceeded")
    if name not in _ENV_CACHE:
        raise HTTPException(status_code=404, detail="Environment not found")
    correlation_id = request.headers.get("x-correlation-id", str(uuid.uuid4()))
    info("switch.request", environment=name, client=client_key, correlation_id=correlation_id)
    result = orchestrate_switch(name, Path("docs/architecture/schemas/environment-manifest.schema.yaml"), correlation_id=correlation_id)
    _metrics_registry.inc("gateos_switch_total", labels={"env": name, "status": result["status"]})
    broadcast_sync(_make_message("switch_done", active_env=name, payload={"status": result["status"], "correlation_id": correlation_id}))
    return SwitchResponse(status=result["status"], environment=name, correlation_id=correlation_id)


from gateos_manager.api.update_routes import build_router as _build_update_router  # noqa: E402

app.include_router(_build_update_router(require_auth))

# ---------------------------------------------------------------- Gate Menu
# The menu documents are data, not code: GET /menu/{env} serves the merged
# shipped+user-override document; GET /menu/{env}/enter-state serves the
# EnterButton state machine snapshot (gateos_manager.menu.enter).

def _default_menus_dir() -> str:
    # ISO staging installs menus to /usr/share/gateos/menus; the repo checkout
    # keeps them in ./menus for development and tests.
    staged = Path("/usr/share/gateos/menus")
    if staged.is_dir():
        return str(staged)
    return "menus"


_MENU_ROOT = Path(os.environ.get("GATEOS_MENUS_DIR", _default_menus_dir()))
# env id -> on-disk directory (only non-identity mappings)
_MENU_ENV_DIRS = {"dev": "development"}
_MENU_DIR_ENVS = {v: k for k, v in _MENU_ENV_DIRS.items()}


def _menu_env_ids() -> list[str]:
    if not _MENU_ROOT.is_dir():
        return []
    ids = []
    for p in _MENU_ROOT.glob("*/menu.json"):
        directory = p.parent.name
        ids.append(_MENU_DIR_ENVS.get(directory, directory))
    return sorted(ids)


def _menu_path(env: str) -> Path | None:
    if env not in _menu_env_ids():
        return None
    directory = _MENU_ENV_DIRS.get(env, env)
    candidate = _MENU_ROOT / directory / "menu.json"
    return candidate if candidate.is_file() else None


def _active_environment() -> str | None:
    """Best-effort active env: state file written by the orchestrator, else env."""
    for candidate in (Path("/run/gateos/active-env"), Path("/var/lib/gateos/active-env")):
        try:
            if candidate.is_file():
                name = candidate.read_text(encoding="utf-8").strip()
                if name:
                    return name
        except OSError:
            continue
    return os.environ.get("GATEOS_ACTIVE_ENV") or None


@app.get("/menu", tags=["Menu"], dependencies=[Depends(require_auth)])
def list_menus() -> dict[str, Any]:  # pragma: no cover - thin wrapper
    return {"environments": _menu_env_ids(), "active": _active_environment()}


@app.get("/menu/{env}", tags=["Menu"], dependencies=[Depends(require_auth)])
def get_menu(env: str) -> dict[str, Any]:
    from gateos_manager.menu.model import load_with_overrides

    path = _menu_path(env)
    if path is None:
        raise HTTPException(status_code=404, detail="Menu not found")
    return load_with_overrides(path)


@app.get("/menu/{env}/enter-state", tags=["Menu"], dependencies=[Depends(require_auth)])
def get_enter_state(env: str) -> dict[str, Any]:
    """EnterButton snapshot for one environment (7-state machine)."""
    from gateos_manager.menu.enter import EnterButton

    if env not in _menu_env_ids():
        raise HTTPException(status_code=404, detail="Menu not found")
    active = _active_environment()
    # Manifests are seeded to /etc/gateos/environments on the ISO; fall back to
    # the repo checkout for development.
    env_dir = Path(os.environ.get("GATEOS_ENVIRONMENTS_DIR", "/etc/gateos/environments"))
    if not env_dir.is_dir():
        env_dir = Path("examples/environments")
    manifest = env_dir / f"{env}.yaml"
    facts = {
        "installed": manifest.is_file(),
        "active": active == env,
        "available": True,
        "setup_supported": False,   # on-demand bundles are not implemented yet
        "unavailable_reason": "",
    }
    btn = EnterButton(facts)
    snap = btn.snapshot()
    return {
        "environment": env,
        "state": snap.state.value,
        "label_key": snap.label_key,
        "detail": snap.detail,
        "busy": snap.busy,
        "cancellable": snap.cancellable,
        "can_retry": snap.can_retry,
        "active_environment": active,
        "facts": facts,
    }


_PROVIDER_REGISTRIES: dict[str, Any] = {}


def _provider_registry(env: str, doc: dict[str, Any]) -> Any:
    """Lazily build (and cache) the provider registry for an environment."""
    from gateos_manager.menu.providers_builtin import build_registry

    registry = _PROVIDER_REGISTRIES.get(env)
    if registry is None:
        registry = build_registry(env, doc)
        _PROVIDER_REGISTRIES[env] = registry
    return registry


def _session_home() -> str:
    # The API runs as gateosd; the interactive user's home is injected so
    # per-user .desktop entries (flatpak/user apps) are visible too.
    return os.environ.get("GATEOS_USER_HOME") or os.path.expanduser("~")


_DESKTOP_DIRS = (
    "/usr/share/applications",
    "/var/lib/flatpak/exports/share/applications",
    os.path.join(_session_home(), ".local/share/applications"),
    os.path.join(_session_home(), ".local/share/flatpak/exports/share/applications"),
)
_INSTALLED_CACHE: dict[str, Any] = {"at": 0.0, "ids": []}
_INSTALLED_TTL_S = 30.0


def _installed_desktop_ids() -> list[str]:
    """desktopIds with a .desktop file visible to the session user."""
    import time

    now = time.monotonic()
    if now - _INSTALLED_CACHE["at"] < _INSTALLED_TTL_S:
        return list(_INSTALLED_CACHE["ids"])
    ids: set[str] = set()
    for base in _DESKTOP_DIRS:
        b = Path(base)
        if not b.is_dir():
            continue
        try:
            for f in b.glob("*.desktop"):
                ids.add(f.name)
        except OSError:
            continue
    _INSTALLED_CACHE["at"] = now
    _INSTALLED_CACHE["ids"] = sorted(ids)
    return _INSTALLED_CACHE["ids"]


@app.get("/apps/installed", tags=["Menu"], dependencies=[Depends(require_auth)])
def installed_apps() -> dict[str, Any]:
    """desktopIds whose .desktop entry exists — feeds visibleWhen.appInstalled."""
    return {"installed": _installed_desktop_ids()}


def _schema_file(name: str) -> Path:
    """Locate a staged schema on the ISO, falling back to the repo checkout."""
    staged = Path("/usr/share/gateos/schemas") / name
    if staged.is_file():
        return staged
    return Path("schemas") / name


def _overrides_schema_path() -> Path:
    return _schema_file("menu-overrides.schema.json")


def _overrides_validator():
    """Draft 2020-12 validator for menu-overrides with local $ref resolution.

    The overrides schema references the menu schema by its canonical $id
    (https://gate-os.ucubetech.com/schemas/menu.v1.1.json). A Registry maps
    that URI to the staged/local file so validation never hits the network.
    """
    import json

    from jsonschema import Draft202012Validator
    from referencing import Registry, Resource
    from referencing.jsonschema import DRAFT202012

    overrides = json.loads(_overrides_schema_path().read_text(encoding="utf-8"))
    menu = json.loads(_schema_file("menu.schema.json").read_text(encoding="utf-8"))
    registry = Registry().with_resources([
        (menu["$id"], Resource(menu, DRAFT202012)),
        (overrides["$id"], Resource(overrides, DRAFT202012)),
    ])
    return Draft202012Validator(overrides, registry=registry)


def _overrides_file_for(menu_doc: dict[str, Any]) -> Path | None:
    """Resolve the per-user overrides path declared by the menu document."""
    spec = menu_doc.get("userOverrides")
    if isinstance(spec, str) and spec.startswith("~/"):
        home = os.environ.get("GATEOS_USER_HOME") or os.path.expanduser("~")
        return Path(home) / spec[2:]
    return None


def _stored_overrides_for(menu_doc: dict[str, Any]) -> dict[str, Any] | None:
    target = _overrides_file_for(menu_doc)
    if target is None or not target.is_file():
        return None
    try:
        import json

        data = json.loads(target.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else None
    except (OSError, ValueError):
        return None


def _validated_overrides_payload(env: str, shipped: dict[str, Any], payload: dict[str, Any]) -> dict[str, Any]:
    """Normalise and schema-validate an overrides patch for ``env``.

    Shared by the write (PUT) and preview (POST .../preview) endpoints so a
    draft that previews cleanly is guaranteed to save cleanly.
    """
    import jsonschema

    if payload.get("environment") not in (None, env):
        raise HTTPException(status_code=422, detail="override environment mismatch")
    payload = dict(payload)
    payload.setdefault("environment", env)
    payload.setdefault("schemaVersion", "gateos.menu-overrides.v1")
    payload.setdefault("baseRevision", shipped.get("revision", 1))
    try:
        _overrides_validator().validate(payload)
    except FileNotFoundError:
        raise HTTPException(status_code=500, detail="overrides schema not installed") from None
    except jsonschema.ValidationError as exc:
        raise HTTPException(status_code=422, detail=f"invalid overrides: {exc.message}") from None
    return payload


@app.get("/menu/{env}/overrides", tags=["Menu"], dependencies=[Depends(require_auth)])
def get_menu_overrides(env: str) -> dict[str, Any]:
    """Return the stored user-override patch for an environment ({} if none)."""
    from gateos_manager.menu.model import load_menu

    path = _menu_path(env)
    if path is None:
        raise HTTPException(status_code=404, detail="Menu not found")
    stored = _stored_overrides_for(load_menu(path))
    return stored if stored is not None else {}


@app.post("/menu/{env}/overrides/preview", tags=["Menu"], dependencies=[Depends(require_auth)])
def preview_menu_overrides(env: str, payload: dict[str, Any]) -> dict[str, Any]:
    """Merge a draft overrides patch over the shipped menu without writing it.

    EditMode calls this after every mutation so the UI live-previews exactly
    what PUT /menu/{env}/overrides would persist.
    """
    from gateos_manager.menu.model import apply_overrides, load_menu

    path = _menu_path(env)
    if path is None:
        raise HTTPException(status_code=404, detail="Menu not found")
    shipped = load_menu(path)
    patch = _validated_overrides_payload(env, shipped, payload)
    return apply_overrides(shipped, patch)


@app.put("/menu/{env}/overrides", tags=["Menu"], dependencies=[Depends(require_auth)])
def put_menu_overrides(env: str, payload: dict[str, Any]) -> dict[str, Any]:
    """Write the sparse user-override overlay for an environment.

    Validates against schemas/menu-overrides.schema.json, requires the
    document's environment to match, then stores it at the path declared by
    the menu's ``userOverrides`` field (GATEOS_USER_HOME-aware). Returns the
    re-merged menu document. This is the write path EditMode will use.
    """
    import json

    from gateos_manager.menu.model import load_menu, load_with_overrides

    path = _menu_path(env)
    if path is None:
        raise HTTPException(status_code=404, detail="Menu not found")
    shipped = load_menu(path)
    payload = _validated_overrides_payload(env, shipped, payload)

    target = _overrides_file_for(shipped)
    if target is None:
        raise HTTPException(status_code=409, detail="menu declares no userOverrides path")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with suppress(OSError):
        target.chmod(0o600)
    info("menu.overrides.write", environment=env, path=str(target))
    return load_with_overrides(path)


@app.get("/menu/{env}/providers", tags=["Menu"], dependencies=[Depends(require_auth)])
def get_menu_providers(env: str) -> dict[str, Any]:
    """Provider declarations for an environment menu, each annotated with its
    last runtime state (``runtime.state``). Placeholder providers report
    ``unconfigured`` until fetched; fetching is explicit via the refresh
    endpoint so listing stays cheap and never blocks on a provider."""
    from gateos_manager.menu.model import load_with_overrides
    from gateos_manager.menu.providers import result_to_wire

    path = _menu_path(env)
    if path is None:
        raise HTTPException(status_code=404, detail="Menu not found")
    doc = load_with_overrides(path)
    registry = _provider_registry(env, doc)
    providers = []
    for decl in doc.get("providers") or []:
        entry = dict(decl)
        pid = decl.get("id", "")
        entry["consented"] = pid in registry.consented
        entry["consent_required"] = registry.needs_consent(pid)
        cached = registry.cached(pid)
        entry["runtime"] = result_to_wire(cached) if cached is not None else {
            "state": "unconfigured", "data": None, "error": "", "fetched_at": 0.0,
        }
        providers.append(entry)
    return {"environment": env, "providers": providers}


@app.post("/menu/{env}/providers/{provider_id}/consent", tags=["Menu"], dependencies=[Depends(require_auth)])
def set_provider_consent(env: str, provider_id: str, body: dict[str, Any]) -> dict[str, Any]:
    """Grant or revoke opt-in consent for a permissioned provider. Consent is
    persisted per environment so it survives restarts; revoking also drops the
    cached result."""
    from gateos_manager.menu.model import load_with_overrides
    from gateos_manager.menu.providers import result_to_wire
    from gateos_manager.menu.providers_builtin import set_consent

    path = _menu_path(env)
    if path is None:
        raise HTTPException(status_code=404, detail="Menu not found")
    doc = load_with_overrides(path)
    registry = _provider_registry(env, doc)
    provider = registry.providers.get(provider_id)
    if provider is None:
        raise HTTPException(status_code=404, detail="Provider not found")
    granted = bool(body.get("granted"))
    set_consent(env, provider_id, granted)
    if granted:
        registry.consent(provider_id)
        # Warm the cache so the UI gets data (or a real error) immediately.
        result = registry.cached(provider_id) or registry.fetch(
            provider_id, {"env": env})
    else:
        registry.revoke(provider_id)
        result = registry.cached(provider_id)
    return {"environment": env, "provider": provider_id, "granted": granted,
            "result": result_to_wire(result) if result is not None else {
                "state": "unconfigured", "data": None, "error": "",
                "fetched_at": 0.0, "stale_after_s": 0.0}}


@app.post("/menu/{env}/providers/{provider_id}/refresh", tags=["Menu"], dependencies=[Depends(require_auth)])
def refresh_menu_provider(env: str, provider_id: str) -> dict[str, Any]:
    """Explicit provider fetch (called by the renderer only while the menu is
    visible). Honours the registry's consent and refresh-interval rules."""
    from gateos_manager.menu.model import load_with_overrides
    from gateos_manager.menu.providers import result_to_wire

    path = _menu_path(env)
    if path is None:
        raise HTTPException(status_code=404, detail="Menu not found")
    doc = load_with_overrides(path)
    registry = _provider_registry(env, doc)
    context = {"env": env, "repo": os.environ.get("GATEOS_DEV_REPO", "")}
    result = registry.fetch(provider_id, context)
    return {"environment": env, "provider": provider_id, "result": result_to_wire(result)}


class MenuLaunchRequest(BaseModel):
    desktop_id: str


@app.post("/menu/launch", tags=["Menu"], dependencies=[Depends(require_auth)])
def launch_menu_app(body: MenuLaunchRequest) -> dict[str, Any]:
    """Launch an installed application by .desktop id (GM-15). The id is
    validated and resolved from XDG application dirs; no command string is
    accepted."""
    from gateos_manager.menu.launch import launch_desktop_id

    result = launch_desktop_id(body.desktop_id)
    if result["reason"] == "invalid":
        raise HTTPException(status_code=400, detail="Invalid desktop id")
    if result["reason"] == "not_found":
        raise HTTPException(status_code=404, detail="Application not found")
    # Reply with fixed fields only; internal error text stays in the audit log.
    return {
        "ok": bool(result["ok"]),
        "launcher": result["launcher"],
        "desktop_id": result["desktop_id"],
        "reason": str(result["reason"]),
    }


@app.post("/shutdown", response_model=ShutdownResponse, tags=["Control"], summary="Graceful shutdown (token required)",
          description="Flushes telemetry batches and emits a shutdown event. Intended for controlled test/CI usage.",
          responses={401: {"description": "Unauthorized"}})
def shutdown(request: Request, x_token: str | None = Security(api_key_scheme)) -> ShutdownResponse:  # pragma: no cover - thin wrapper
    if not verify_token(x_token):
        raise HTTPException(status_code=401, detail="Unauthorized")
    correlation_id = request.headers.get("x-correlation-id", str(uuid.uuid4()))
    telemetry_emit("api.shutdown.request", correlation_id=correlation_id)
    telemetry_flush()  # ensure any queued batched telemetry exported
    info("api.shutdown.flush", correlation_id=correlation_id)
    telemetry_emit("api.shutdown.complete", correlation_id=correlation_id)
    return ShutdownResponse(status="ok", message="flushed telemetry & accepted shutdown request")


# (Deprecated on_event handler replaced by lifespan context)


def run_server(host: str, port: int, schema_path: Path) -> None:  # pragma: no cover
    # Discover plugins before loading environments
    discover_entrypoint_plugins()
    _load_all(schema_path)
    # Optional hot reload controlled via env flag
    import os
    if os.getenv("GATEOS_WATCH_ENABLED") == "1":
        from gateos_manager.watch.reloader import start_watch
        env_dir = Path("examples/environments")
        if env_dir.exists():
            def _reload():  # pragma: no cover - watcher side-effect
                _ENV_CACHE.clear()
                _load_all(schema_path)
                info("env.cache.reloaded", count=len(_ENV_CACHE))
            start_watch(env_dir, _reload)
    import uvicorn  # local import so optional dep

    uvicorn.run(app, host=host, port=port, log_level="info")
