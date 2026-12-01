"""FastAPI control API (experimental)."""
from __future__ import annotations

import uuid
from contextlib import asynccontextmanager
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


class EnvironmentSummary(BaseModel):
    name: str
    category: str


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
    return [EnvironmentSummary(name=k, category=v["spec"]["profile"]["category"]) for k, v in sorted(_ENV_CACHE.items())]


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
