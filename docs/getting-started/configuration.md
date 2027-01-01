<!--
╔══════════════════════════════════════════════════════════════════════════╗
║                                                                          ║
║   ██████╗  █████╗ ████████╗███████╗     ██████╗ ███████╗                 ║
║  ██╔════╝ ██╔══██╗╚══██╔══╝██╔════╝    ██╔═══██╗██╔════╝                 ║
║  ██║  ███╗███████║   ██║   █████╗      ██║   ██║███████╗                 ║
║  ██║   ██║██╔══██║   ██║   ██╔══╝      ██║   ██║╚════██║                 ║
║  ╚██████╔╝██║  ██║   ██║   ███████╗    ╚██████╔╝███████║                 ║
║   ╚═════╝ ╚═╝  ╚═╝   ╚═╝   ╚══════╝     ╚═════╝ ╚══════╝                 ║
║                                                                          ║
║ Project   : Gate OS — Modular Operating System                           ║
║ Developer : Ultra Cube Tech — ucubetech.com                              ║
║ Team      : Ultra Zone Team — ultra-zone.ucubetech.com                   ║
║ GitHub Org: github.com/Ultra-Cube                                        ║
║ Repository: github.com/Ultra-Cube/Gate-OS                                ║
║ Copyright : (c) Ultra Cube Tech — All rights reserved                    ║
║ [UCUBETECH-COPYRIGHT]                                                    ║
║                                                                          ║
╚══════════════════════════════════════════════════════════════════════════╝
-->

# Configuration Reference

All Gate-OS runtime behaviour is controlled via environment variables. No config file is required.

> Variables listed here were checked against `gateos_manager/` and `iso/`. Earlier versions of this page also listed `GATEOS_API_HOST`, `GATEOS_API_PORT`, `GATEOS_CONTAINER_PULL_POLICY`, `GATEOS_CURRENT_VERSION`, `GATEOS_MANIFEST_DIR`, `GATEOS_DRY_RUN`, `GATEOS_LOG_FORMAT`, `GATEOS_OTLP_BATCH_SIZE`, `GATEOS_OTLP_LOGS_ENDPOINT`, `GATEOS_UPDATE_BASE_URL` and `GATEOS_REQUIRE_SIGNED_MANIFESTS`. They do not appear in the source and were removed. Use `gateos api --host/--port` (default 127.0.0.1:8088) and `GATEOS_UPDATE_FEED` instead.

---

## OTLP / Telemetry

| Variable | Default | Description |
|---|---|---|
| `GATEOS_OTLP_ENDPOINT` | `http://localhost:4318/v1/traces` | OTLP/HTTP endpoint for trace export |
| `GATEOS_OTLP_DISABLE` | `""` | Set to `1` to disable all OTLP export (air-gapped) |
| `GATEOS_OTLP_TIMEOUT` | `5` | Exporter HTTP timeout in seconds |

---

## Container Runtime

| Variable | Default | Description |
|---|---|---|
| `GATEOS_CONTAINER_RUNTIME` | auto-detect | Force `podman` or `docker` runtime |
| `GATEOS_CONTAINER_DRY_RUN` | `""` | Set to `1` to skip container operations (no runtime required) |

---

## API Server

| Variable | Default | Description |
|---|---|---|
| `GATEOS_API_TOKEN` | (required) | Bearer token for API authentication |
| `GATEOS_API_TOKEN_FILE` | `""` | Path to file containing API token (alternative to env var) |
| `GATEOS_API_RATE_LIMIT` | `60` | Max requests per minute per IP |

---

## OTA Updates

| Variable | Default | Description |
|---|---|---|
| `GATEOS_UPDATE_FEED` | GitHub Releases API (`updater.py`) | URL of the JSON release feed |
| `GATEOS_UPDATE_DISABLE` | `""` | Set to `1` to disable update checks |
| `GATEOS_UPDATE_DIR` | `/var/cache/gateos/updates` | Directory for downloaded update packages |

---

## Security

| Variable | Default | Description |
|---|---|---|
| `GATEOS_KEY_DIR` | `/etc/gateos/keys` | Directory for Ed25519 signing keys |

---

## Logging

| Variable | Default | Description |
|---|---|---|
| `GATEOS_LOG_LEVEL` | `INFO` | Log level: `DEBUG`, `INFO`, `WARNING`, `ERROR` |

---

## Complete Example

```bash
export GATEOS_API_TOKEN="$(openssl rand -hex 32)"
export GATEOS_OTLP_ENDPOINT="http://otel-collector:4318/v1/traces"
export GATEOS_CONTAINER_RUNTIME="podman"
export GATEOS_LOG_LEVEL="DEBUG"

gateos api
```

---

## See Also

- [Quickstart](quickstart.md)
- [Architecture Overview](../architecture/overview.md)
- [API Reference](../api/control-api.md)
