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

# Gate-OS — Code and Security Review

**Reviewer role:** code-and-security reviewer
**Repository:** `c:\Users\PC\Desktop\GateOS\Gate-OS-1`
**Review date:** 2026-11 (local clock), commit state: working tree as checked out, no git writes performed
**Host:** Windows 11, PowerShell 7, Python 3.14.3 (`C:\Users\PC\.local\bin\python3.14.exe`)
**Throwaway venv:** `%TEMP%\gateos-review-venv` (created outside the repo; `pip install -e ".[dev]"` succeeded)
**Repo files created by this review:** exactly one — this document.

> Scope note: `docs/AUDIT.md` claims 394 passing tests / 94% coverage and six named security gaps.
> `docs/ROADMAP.md` "Phase 6" marks five of those as `[x]` done. This review establishes which of the
> two documents matches the code today. Short answer: **ROADMAP is closer to the truth about code
> existing, AUDIT is closer to the truth about the code being effective**, because every Phase 6
> control is behind an opt-in environment variable that is unset by default.

---

## 1. Measured baseline

All numbers below come from commands executed in this session. Anything not executed is labelled
NOT-MEASURED with a reason.

| Metric | Documented claim | **Measured today** | Command |
|---|---|---|---|
| Tests collected | 394 (`docs/AUDIT.md`, `docs/checkpoints/CHECKPOINT-0.md`) | **403** | `pytest --collect-only -q` |
| Passed | 394 | **401** | `pytest -q` |
| Failed | 0 | **2** | `pytest -q` |
| Skipped | not stated | **0** | `pytest -q` |
| Errors | not stated | **0** | `pytest -q` |
| Wall time | not stated | **8.22 s** | `pytest -q` |
| Coverage, `gateos_manager` | 94% (1,856 stmts, 112 missed) | **92% (2,016 stmts, 166 missed)** | `pytest --cov=gateos_manager --cov-report=term-missing -q` |
| Coverage, `gateos_mcp` | not stated | **0% (52 stmts, 52 missed)** | `pytest --cov=gateos_mcp --cov=ultra_ai_mcp --cov-report=term-missing -q` |
| Coverage, `ultra_ai_mcp` | not stated | **0% (35 stmts, 35 missed)** | same |
| Combined MCP coverage | not stated | **0% (87 stmts, 87 missed)** | same |
| Ruff errors, `gateos_manager` | `make lint` is expected clean | **44 errors** | `ruff check gateos_manager` |
| Ruff errors, `tests` | not linted by `make lint` | **117 errors** | `ruff check tests` |
| Ruff errors, `gateos_mcp` / `ultra_ai_mcp` | — | **0 / 0** | `ruff check gateos_mcp`, `ruff check ultra_ai_mcp` |
| CI coverage gate | "90–95%" in product docs | **70%** (`--cov-fail-under=70`) | `.github/workflows/ci.yml:47`, `:110`; `publish.yml:26` |

**Verdict on the baseline claim:** both documents are stale. The suite is 403 tests, not 394. Total
coverage is 92%, not 94%, and the figure covers only `gateos_manager` — the two MCP packages
(87 statements) are excluded from every coverage command in the `Makefile` and in CI, and have zero
test coverage. ROADMAP line "current local suite is 403 tests" is correct; its "Phase 0 coverage was
94%" is no longer reproducible.

### 1.1 The two failures (full output)

Both failures are environment artefacts, not product defects, but both are brittle tests.

```text
______________________ test_ws_router_registered_in_app _______________________
    @pytestmark_api
    def test_ws_router_registered_in_app():
        from gateos_manager.api.server import app
>       routes = [r.path for r in app.routes]
                  ^^^^^^
E       AttributeError: '_IncludedRouter' object has no attribute 'path'
tests\test_mobile_companion.py:173: AttributeError
```

Cause: unpinned `fastapi>=0.111.0` / transitive `starlette` resolved to **starlette 1.10.0 /
fastapi 0.165.0**, where `app.routes` yields `_IncludedRouter` wrappers instead of `Route` objects.
The test reaches into a private framework data structure. This is a **dependency-pinning failure**,
reproducible on any platform that resolves current FastAPI — not Windows-specific.

```text
________ TestGeneratePostinstallScript.test_creates_executable_script _________
    def test_creates_executable_script(self, tmp_path):
        out = tmp_path / "postinstall.sh"
        generate_postinstall_script(out, dry_run=False)
        assert out.exists()
>       assert out.stat().st_mode & 0o111
E       AssertionError: assert (33206 & 73)
tests\test_packaging.py:100: AssertionError
```

Cause: POSIX-only. NTFS has no execute bit, so `chmod 0o755` cannot set `0o111`. **Windows-only
failure**; would pass on Linux.

### 1.2 Tests that cannot be meaningfully run on this host

| Area | Status | Reason |
|---|---|---|
| POSIX file permissions | 1 real failure | `tests/test_packaging.py:100` asserts the exec bit; NTFS has none |
| podman/docker lifecycle | runs but proves nothing about a runtime | Every runtime test patches `subprocess.run` (`tests/test_container_manager_runtime.py:69,86,96,105,122,136,150,162,177,189,206,220,231,241`). No container is ever started |
| systemd service lifecycle | same | `tests/test_service_manager_runtime.py:59,68,75,82,93,99,105,190` all patch `subprocess.run`. `ServiceManager.__init__` forces dry-run when `shutil.which("systemctl")` is absent (`gateos_manager/services/__init__.py:40`) |
| CPU governor / sysfs writes | not exercised | `gateos_manager/profile/__init__.py:106-108` writes `/sys/devices/system/cpu/cpu{n}/cpufreq/scaling_governor`; path never exists on Windows. Missed lines 102-126 (76% coverage) |
| GTK4/libadwaita UI | runs against a hand-built `gi` mock | `tests/test_ui_components.py:22-90` constructs a fake `gi` module tree. Real PyGObject behaviour is NOT-MEASURED |
| ISO build / QEMU boot | NOT-MEASURED | `make iso` and `make qemu-boot` need Linux, root, `debootstrap`, `xorriso`, `qemu`. No bootable artefact exists in the tree |
| OIDC positive path | NOT-MEASURED (no test exists) | See §3b — `_verify_jwt_signature` has 0% statement coverage |

### 1.3 Lowest-covered modules (15), with missed line ranges

From `pytest --cov=gateos_manager --cov-report=term-missing -q`:

| # | Module | Stmts | Miss | Cover | Missing lines |
|---|---|---|---|---|---|
| 1 | `gateos_mcp/server.py` | 52 | 52 | **0%** | 2-72 |
| 2 | `ultra_ai_mcp/server.py` | 35 | 35 | **0%** | 2-50 |
| 3 | `gateos_manager/api/auth.py` | 53 | 18 | **66%** | 103, 108-124 |
| 4 | `gateos_manager/telemetry/otlp.py` | 110 | 37 | **66%** | 64, 68, 156, 197-232, 239-248, 269-270, 282-286, 302-322 |
| 5 | `gateos_manager/profile/__init__.py` | 66 | 16 | **76%** | 102-126 |
| 6 | `gateos_manager/updater.py` | 134 | 27 | **80%** | 167, 187-191, 193-194, 197-206, 214-224 |
| 7 | `gateos_manager/switch/orchestrator.py` | 92 | 15 | **84%** | 138-141, 143-146, 148-151, 176-178, 191 |
| 8 | `gateos_manager/plugins/registry.py` | 41 | 6 | **85%** | 82-92 |
| 9 | `gateos_manager/ui/api_client.py` | 45 | 5 | **89%** | 65, 77-80 |
| 10 | `gateos_manager/manifest/loader.py` | 62 | 5 | **92%** | 70-82 |
| 11 | `gateos_manager/security/signing.py` | 73 | 6 | **92%** | 152, 155-156, 161, 164-165 |
| 12 | `gateos_manager/ui/tray.py` | 60 | 5 | **92%** | 34, 68-76 |
| 13 | `gateos_manager/ai_native/policy.py` | 52 | 3 | **94%** | 39, 41, 70 |
| 14 | `gateos_manager/ui/dde_panel.py` | 31 | 2 | **94%** | 26, 53 |
| 15 | `gateos_manager/ui/switch_button.py` | 100 | 6 | **94%** | 116-120, 149-150 |

The coverage number is flattered by `# pragma: no cover` on security-relevant code. `apply_isolation`
(`gateos_manager/security/isolation.py:38`), `_apply_readonly_overlay` (`:53`),
`invoke` (`gateos_manager/plugins/registry.py:38`), `_load_plugin_isolated`
(`gateos_manager/plugins/registry.py:97`), the plugin discovery loop (`:150`), `_load_token`'s file
branch (`gateos_manager/api/auth.py:27`), and `/shutdown` (`gateos_manager/api/server.py:180`) are all
pragma-excluded. Excluded statements do not count as missed, so 92% overstates real exercised
behaviour in exactly the subsystems the AUDIT flagged.

---

## 2. Module map

File counts and LOC measured with `Get-ChildItem -Filter *.py | Get-Content | Measure-Object -Line`.

| Package | Files | LOC | Public entry points | Responsibility |
|---|---|---|---|---|
| `gateos_manager/` (top level) | 3 | 374 | `cli.main`, `updater.check_for_update/apply_update/schedule_apply/is_newer`, `__version__` | Argparse CLI (`gateos validate/api/gen-token/sign/verify/gen-keypair/check-update/apply-update`) and the OTA updater |
| `gateos_manager/ai_native/` | 2 | 59 | `NativeShellPolicy`, `UiSpecSession`, `PolicyDenied`, `AuditEvent` | JSON-Schema allowlist gate for AI-proposed UI tiles; never executes model code |
| `gateos_manager/api/` | 5 | 442 | `server.app`, `server.run_server`, `auth.verify_token/verify_oidc_token/rotate_token`, `rate_limit.consume`, `websocket.router/manager/broadcast_sync` | FastAPI control plane: `/environments`, `/switch/{name}`, `/auth/rotate-token`, `/shutdown`, `/metrics`, `/ws/status` |
| `gateos_manager/containers/` | 1 | 198 | `ContainerManager.start/stop/status` | podman/docker argv construction and lifecycle; dry-run fallback when no runtime |
| `gateos_manager/logging/` | 1 | 37 | `log`, `info`, `debug`, `warn`, `error` | JSON-lines structured logging to stdout with correlation IDs |
| `gateos_manager/manifest/` | 2 | 133 | `load_manifest`, `ManifestValidationError`, `SUPPORTED_SCHEMA_VERSIONS` | YAML load, JSON-Schema validation, v1.0→v0.2.0 migration, digest-pin check |
| `gateos_manager/packaging/` | 1 | 207 | `build_deb`, `generate_preseed`, `generate_postinstall_script` | `.deb` tree assembly, debian-installer preseed, post-install shell script |
| `gateos_manager/plugins/` | 1 | 145 | `register`, `invoke`, `list_hooks`, `discover_entrypoint_plugins` | Entry-point plugin discovery, signature gate, `pre_switch`/`post_switch`/`shutdown` hooks |
| `gateos_manager/profile/` | 1 | 142 | `ProfileApplicator.apply/restore_defaults` | CPU governor writes to sysfs; GPU/NIC paths are declared but unimplemented |
| `gateos_manager/security/` | 4 | 224 | `validate_security_manifest`, `signing.sign/verify/generate_keypair`, `isolation.isolation_args/apply_isolation/emit_sbom_generated` | Capability allowlist, Ed25519 manifest signing, container isolation argv |
| `gateos_manager/services/` | 1 | 183 | `ServiceManager.start_services/stop_services/status/is_active` | systemd start/stop via `systemctl` argv list |
| `gateos_manager/switch/` | 1 | 164 | `switch_environment`, `perform_switch`, `SwitchContext`, `SwitchError` | 6-step switch orchestration with best-effort rollback |
| `gateos_manager/telemetry/` | 3 | 593 | `emitter.emit/flush`, `otlp.OTLPExporter`, `prometheus.registry/start_metrics_server/stop_metrics_server` | Event emission, OTLP HTTP export with optional TLS CA bundle, in-process Prometheus registry |
| `gateos_manager/ui/` | 9 | 762 | `app.main`, `GateOSAPI`, `StatusBar`, `SwitchButton`, `EnvListPanel`, `AppIndicatorTray`, `DDEPanelPlugin`, `CallbackShellAdapter`, `require_gtk` | GTK4/Adwaita panel, tray, Deepin panel stub, HTTP client to the control API |
| `gateos_manager/watch/` | 1 | 28 | `start_watch` | Optional watchdog observer that re-reads `examples/environments` on change |
| `gateos_mcp/` | 2 | 63 | `server.main`, `server.TOOLS` | Dependency-free MCP stdio stub, 7 read-mostly tools, writes blocked by `GATEOS_MCP_READ_ONLY` |
| `ultra_ai_mcp/` | 2 | 43 | `server.main`, `server.TOOLS` | Offline MCP stub for the Ultra AI contract, 3 preview-only tools |
| **Total production** | **40** | **3,797** | — | — |
| `tests/` | 38 | 3,952 | 403 tests | — |
| `scripts/` (python) | 2 | 281 | `_write_docs.py`, `demo-ai-native.py` | Doc generator and AI-native demo |

### 2.1 Dead and test-only code (evidence: AST definition scan + repo-wide identifier grep)

Method: parsed every module-level and class-level definition with `ast`, then counted `\bname\b`
occurrences in (a) other production modules, (b) `tests/`, (c) `scripts/`.

**Genuinely unreferenced:**

| Symbol | Location | Evidence |
|---|---|---|
| `OTLPExporter.export_batch` | `gateos_manager/telemetry/otlp.py:234` | Only occurrence of the identifier in production code is the definition itself. `gateos_manager/telemetry/emitter.py:53,62,91` references a *different* `export_batch` (the module-level function it imports), and `docs/observability/otlp.md:38` documents it. The class method is never called and sits inside the 197-232/239-248 missed-line block. **Dead.** |
| `_MetricsHandler.do_GET` | `gateos_manager/telemetry/prometheus.py:226` | Dispatched by `http.server` at runtime, so not truly dead, but never executed by any test (inside the uncovered block). Flagged as unverified rather than dead. |

**Production code reachable only from tests** (no production caller — candidates for removal or for
wiring into a real pipeline):

| Symbol | Location | Test references |
|---|---|---|
| `emit_sbom_generated` | `gateos_manager/security/isolation.py:68` | 5 refs in `tests/test_phase13_supply_chain.py`. Repo-wide grep over `*.py`/`*.sh`/`*.yml` finds **no** call site in `scripts/build-iso.sh` or any workflow, so the "SBOM event emitted by the build pipeline" claim is not wired up |
| `perform_switch` | `gateos_manager/switch/orchestrator.py:156` | 12 refs across `tests/test_switch_orchestrator_enhanced.py`, `tests/test_perf_switch_latency.py`. Not called by the CLI or the API. It is a **second activation path with no signature check** — see §3c |
| `build_deb`, `generate_preseed`, `generate_postinstall_script` | `gateos_manager/packaging/__init__.py:34,145,187` | 8/6/8 refs in `tests/test_packaging.py`; no production or script caller |
| `list_hooks` | `gateos_manager/plugins/registry.py:45` | 1 test ref only |
| `Histogram.p99`, `stop_metrics_server` | `gateos_manager/telemetry/prometheus.py:110,264` | 4/6 test refs only |
| `structured.debug` | `gateos_manager/logging/structured.py:44` | 3 test refs; no production caller |
| `DDEPanelPlugin.*`, `CallbackShellAdapter`, `GateOSWindow.do_close_request`, `GateOSApp.do_activate` | `gateos_manager/ui/*` | Framework- or test-driven only |

**False positives I verified and am not reporting as dead:** `_metrics_middleware`,
`metrics_endpoint`, `get_environment`, `rotate_token_endpoint` (`gateos_manager/api/server.py:52,68,117,135`)
and `ws_status` (`gateos_manager/api/websocket.py:115`) are FastAPI-decorated and dispatched by the
router; `EnvRow.env_switch_requested`, `SwitchButton.switch_started/switch_failed` are GObject signal
definitions dispatched by GTK.

---

## 3. Security verification, claim by claim

Verdict scale: **VERIFIED-FIXED** = control is effective in the default configuration.
**PARTIALLY-FIXED** = correct code exists but is inert unless an environment variable is set, or a
parallel path bypasses it. **STILL-OPEN** = no effective control.

| # | Claim | Verdict | Deciding evidence |
|---|---|---|---|
| a | WebSocket `/ws/status` authentication | **PARTIALLY-FIXED** | `gateos_manager/api/websocket.py:128-135` |
| b | JWT/OIDC signature verification | **PARTIALLY-FIXED** | `gateos_manager/api/auth.py:100-124` |
| c | Manifest Ed25519 enforcement on switch | **PARTIALLY-FIXED** | `gateos_manager/switch/orchestrator.py:70-74` vs `:156-183` |
| d | Isolation flags appended to runtime argv | **PARTIALLY-FIXED** | `gateos_manager/containers/manager.py:138` + `gateos_manager/security/isolation.py:20-35` |
| e | Image digest pinning enforcement | **PARTIALLY-FIXED** | `gateos_manager/manifest/loader.py:149-155` |
| f | OTA integrity verification before staging | **PARTIALLY-FIXED** | `gateos_manager/updater.py:160-212` |
| g | Plugin signature verification / out-of-process hooks | **STILL-OPEN** | `gateos_manager/plugins/registry.py:73-77`, `:81-94`, `:163-168` |
| h | Token generation / rotation / rate limiting | **PARTIALLY-FIXED** | `gateos_manager/api/auth.py:40-49`, `:52-78`; `gateos_manager/api/rate_limit.py:33-53`; `gateos_manager/api/server.py:135-149` |
| i | `shell=True` / unquoted interpolation into subprocess | **PARTIALLY-FIXED** | No `shell=True` anywhere; one code-injection sink at `gateos_manager/plugins/registry.py:101-105` |
| j | Committed secrets / key material | **VERIFIED-CLEAN** | 9-pattern scan over the whole tree returned zero matches |

### (a) WebSocket `/ws/status` authentication — PARTIALLY-FIXED

Authentication now runs **before** `ws.accept()`, which is the correct ordering:

```python
# gateos_manager/api/websocket.py:128-135
token_param = ws.query_params.get("token")
auth_header = ws.headers.get("authorization", "")
bearer = auth_header.removeprefix("Bearer ").removeprefix("bearer ").strip() or None
presented = token_param or bearer
if not (verify_oidc_token(presented) or verify_token(presented)):
    await ws.close(code=4401)
    return
```

So the AUDIT statement "unauthenticated `/ws/status` WebSocket" is no longer literally true. But the
gate delegates to `verify_token`, which **fails open**:

```python
# gateos_manager/api/auth.py:40-49
required = _load_token()
if required is None:
    return not _oidc_enabled()      # <- True when neither token nor OIDC configured
return presented == required
```

With no `GATEOS_API_TOKEN`, no `GATEOS_API_TOKEN_FILE`, and no `GATEOS_OIDC_ISSUER` — the shipped
default, and what an ISO would boot with unless the installer provisions a token — any client may
connect. The test suite encodes this as intended behaviour:

```python
# tests/test_phase13_api_security.py:181-189
def test_ws_accepts_no_token_when_auth_disabled(self, monkeypatch):
    monkeypatch.delenv("GATEOS_API_TOKEN", raising=False)
    ...
    with client.websocket_connect("/ws/status") as ws:
        msg = ws.receive_json()
        assert msg["type"] == "status"
```

Secondary issues on the same surface:

- Accepting the token as a **query parameter** (`?token=`) puts the credential in access logs,
  browser history and `Referer` headers. `websocket.py:129`.
- `GET /environments` (`gateos_manager/api/server.py:112`) and `GET /environments/{name}` (`:117`)
  have **no auth dependency at all** — full manifests, including mount sources and container specs,
  are readable unauthenticated regardless of token configuration. `tests/test_auth.py:6-12` asserts
  this as intended.
- `GET /metrics` (`gateos_manager/api/server.py:66-71`) is unauthenticated, exposing per-path request
  counters and switch history.

### (b) JWT/OIDC signature verification — PARTIALLY-FIXED

The length-based acceptance is gone. `verify_oidc_token` now requires three dot-separated segments
and delegates to real verification:

```python
# gateos_manager/api/auth.py:88-98
if not _oidc_enabled():
    return False
if not bearer or bearer.count(".") != 2:
    return False
return _verify_jwt_signature(bearer)
```

There is **no `verify_signature=False`** anywhere in the tree (grepped). The verification body does
fetch JWKS and does pass `audience` and `issuer`:

```python
# gateos_manager/api/auth.py:118-123
key = _jose_jwk.construct(key_data)
_jose_jwt.decode(token, key, algorithms=[header.get("alg", "")],
                 audience=client_id, issuer=issuer)
return True
```

Three defects keep this from being VERIFIED-FIXED:

1. **Algorithm taken from the untrusted token header** — `algorithms=[header.get("alg", "")]`
   (`auth.py:120`). The allowed-algorithm list is supposed to be server policy; sourcing it from the
   attacker-supplied header defeats the purpose and is the classic algorithm-confusion pattern
   (CWE-347). A fixed allowlist such as `["RS256", "ES256"]` is required.
2. **Audience not required to be non-empty** — `client_id = os.getenv("GATEOS_OIDC_CLIENT_ID", "")`
   (`auth.py:112`). When `GATEOS_OIDC_CLIENT_ID` is unset, `audience=""` is passed. Issuer is
   configured but there is no scheme check: `GATEOS_OIDC_ISSUER=http://...` is accepted and the JWKS
   is fetched over plaintext HTTP (`auth.py:115`, and the test suite itself uses
   `http://localhost:8080/realms/gateos`).
3. **The whole function is untested.** Coverage: `gateos_manager/api/auth.py 53 18 66% — 103, 108-124`.
   Lines 108-124 are the entire body of `_verify_jwt_signature`. Every OIDC test in
   `tests/test_phase13_api_security.py:109-131` asserts *rejection* (`"x"*40`, `"short"`, `None`).
   **No test ever presents a validly signed JWT**, so there is no evidence the accept path works at
   all — only that it does not crash on garbage. The broad `except Exception: return False`
   (`auth.py:125-126`) means a misconfiguration is indistinguishable from an invalid token.

ROADMAP's "Real JWT/OIDC validation ... baseline `[x]`" is therefore overstated: real code exists,
never-executed, with an exploitable algorithm policy.

### (c) Manifest Ed25519 enforcement on the switch path — PARTIALLY-FIXED

Enforcement exists on the orchestrated path, behind a flag:

```python
# gateos_manager/switch/orchestrator.py:70-74
if os.getenv('GATEOS_REQUIRE_MANIFEST_SIGNATURES') == '1':
    try:
        verify(manifest_path)
    except SigningError as exc:
        raise SwitchError(f'Manifest signature required: {exc}') from exc
```

The signing primitive itself is sound: Ed25519 over a SHA-256 digest of the manifest bytes
(`gateos_manager/security/signing.py:144-147`), tamper detection tested at
`tests/test_security_hardening.py:181-190`, and 64-byte signature length asserted at `:163`.

Why this is not closed:

1. **Default off.** `GATEOS_REQUIRE_MANIFEST_SIGNATURES` is unset in the Makefile, in every workflow,
   and in the packaging output (grepped: the only occurrences are `orchestrator.py:70` and
   `tests/test_switch_orchestrator_enhanced.py:68`). Unsigned manifests load silently.
2. **`perform_switch()` bypasses it entirely.** The second activation path reads and starts a
   manifest with **no call to `verify`** and no schema validation of the signature state:

   ```python
   # gateos_manager/switch/orchestrator.py:156-183 (abridged)
   def perform_switch(manifest_path, schema_path=None):
       path = Path(manifest_path)
       text = path.read_text()
       manifest = json.loads(text) if path.suffix == '.json' else next(iter(yaml.safe_load_all(text)))
       manager = ContainerManager()
       started_raw = manager.start(manifest)
   ```

   It even skips `load_manifest`, so the digest-pin check in (e) and `validate_security_manifest` are
   both skipped. It is documented as "used in tests" but it is exported production API and is the
   function the latency benchmark exercises.
3. **No key-provisioning story.** `_DEFAULT_KEY_DIR` is `/etc/gateos/keys`
   (`signing.py:34`); nothing in `gateos_manager/packaging/__init__.py` or `scripts/build-iso.sh`
   installs `signing.pub`, so enabling the flag on a fresh image fails closed on every switch.

### (d) Container isolation flags in the podman/docker argv — PARTIALLY-FIXED

This is the claim where ROADMAP is most nearly right. A new `isolation_args()` builds real flags and
they **are** concatenated into the argv:

```python
# gateos_manager/security/isolation.py:20-35
def isolation_args(spec):
    if os.getenv('GATEOS_SECURITY_ENFORCE') != '1':
        return []
    security = spec.get('security') or {}
    args = ['--security-opt', 'no-new-privileges:true']
    apparmor = security.get('appArmorProfile') or os.getenv('GATEOS_SECURITY_PROFILE')
    seccomp = security.get('seccompProfile')
    if apparmor: args += ['--security-opt', f'apparmor={apparmor}']
    if seccomp:  args += ['--security-opt', f'seccomp={seccomp}']
    if os.getenv('GATEOS_SECURITY_READONLY') == '1' or spec.get('readOnlyRootfs'):
        args += ['--read-only', '--tmpfs', '/tmp:rw,noexec,nosuid,nodev']
    if security.get('isolationLevel') == 'strict' or security.get('networkNamespace') == 'none':
        args += ['--network', 'none']
    return args
```

```python
# gateos_manager/containers/manager.py:138
cmd += isolation_args(spec)
```

AppArmor, seccomp, `--read-only` and network-namespace coverage is therefore real, and
`tests/test_containers_and_watch.py:39-51` asserts `--read-only`, `apparmor=gateos-env-security` and
`seccomp=gateos-security` appear in the returned list. Remaining gaps:

1. **Line 22 is a hard default-off gate.** Without `GATEOS_SECURITY_ENFORCE=1`, `isolation_args`
   returns `[]` and the argv built at `manager.py:131-146` contains **zero** security flags — not
   even `no-new-privileges`. Nothing in the Makefile, `.github/workflows/*`, `profiles/`, or the
   packaging output sets that variable.
2. **No cgroup limits anywhere.** A grep for `--memory|--cpus|cpu_quota|cgroup|pids-limit|ulimit`
   across `gateos_manager/` returned **no matches**. A compromised or runaway environment container
   can exhaust host memory, CPU and PIDs. The claim "cgroup limits" has no implementation.
3. **`apply_isolation()` is still the telemetry stub the AUDIT described.** `isolation.py:38-57`
   emits events and calls `_apply_readonly_overlay`, which is explicitly a no-op
   (`isolation.py:53-66`, `# pragma: no cover - stub`). It is also called twice per container
   (`manager.py:124` in the dry-run branch and `manager.py:145` in the runtime branch), duplicating
   events. The *useful* work moved to `isolation_args`; `apply_isolation` should be deleted or made
   to do something.
4. **Privileged containers are only warned about.** `isolation.py:49-50` logs
   `security.isolation.privileged` and proceeds. There is no deny path, and nothing strips a
   `--privileged` request.
5. **`--security-opt apparmor=<value>` is interpolated unvalidated** from the manifest
   (`isolation.py:29`). It is passed as a list element so there is no shell injection, but a manifest
   can set `apparmor=unconfined` and silently disable the control while appearing enforced.
6. **Host profile loading is not wired.** `profiles/apparmor/*` and `profiles/seccomp/*.json` exist
   and are well-tested as *files* (`tests/test_security_hardening.py:41-134` checks
   `deny /etc/shadow`, `SCMP_ACT_ERRNO` default, blocked `init_module`/`finit_module`/`kexec_load`),
   but nothing calls `apparmor_parser`, and `scripts/load-apparmor-profiles.sh` is not invoked from
   the packaging post-install script. The seccomp flag passes a bare name
   (`seccomp=gateos-security`), not a path to the JSON — podman expects a profile file path, so this
   argv is likely to fail at runtime. Untested: no test runs a real container.

### (e) Image digest pinning vs mutable tags — PARTIALLY-FIXED

The check is implemented correctly and the regex is strict (64 hex chars):

```python
# gateos_manager/manifest/loader.py:27
_DIGEST_RE = re.compile(r".+@sha256:[a-fA-F0-9]{64}$")

# gateos_manager/manifest/loader.py:149-155
pin_warnings = _check_digest_pins(data)
if pin_warnings:
    if require_digest_pins is None:
        require_digest_pins = os.getenv("GATEOS_REQUIRE_DIGESTS") == "1"
    if require_digest_pins:
        raise ManifestValidationError("digest pin required: " + "; ".join(pin_warnings))
    data.setdefault("_warnings", []).extend(pin_warnings)
```

Two blockers:

1. **Default is warn-only** (`loader.py:152`); the warning is appended to `data["_warnings"]` and
   nothing in `switch_environment` or the API reads `_warnings`, so it is never surfaced to the user.
2. **Every shipped manifest violates the policy.** Measured with
   `Select-String -Path examples/environments/*.yaml -Pattern 'image:'` — **8 of 8 images use mutable
   tags, 7 of them `:latest`**:

   | Manifest | Image |
   |---|---|
   | `examples/environments/design.yaml:15` | `ghcr.io/library/blender:latest` |
   | `design.yaml:20` | `ghcr.io/linuxcontainers/gimp:latest` |
   | `design.yaml:22` | `ghcr.io/linuxcontainers/krita:latest` |
   | `design.yaml:24` | `ghcr.io/ultra-cube/gateos-asset-exporter:latest` |
   | `dev.yaml:13` | `ghcr.io/ultra-cube/dev-suite:1.0.0` |
   | `gaming.yaml:11` | `ghcr.io/ultra-cube/proton:latest` |
   | `security.yaml:13` | `kalilinux/kali-rolling:latest` |
   | `security.yaml:19` | `ghcr.io/example/burp-suite:latest` |

   Turning on `GATEOS_REQUIRE_DIGESTS=1` today makes **all five shipped environments fail to load**.
   The control and the content are mutually exclusive, so "secure mode" is not a shippable
   configuration. `ghcr.io/example/burp-suite` is also a placeholder registry path that cannot pull.
3. `perform_switch` never calls `load_manifest`, so the check does not apply on that path at all
   (§3c).

### (f) OTA integrity verification before staging — PARTIALLY-FIXED

SHA-256 and Ed25519 code both exist (`gateos_manager/updater.py:178-212`), and secure mode refuses to
proceed without the artefacts:

```python
# gateos_manager/updater.py:160-165
require_verify = os.getenv('GATEOS_UPDATE_REQUIRE_VERIFY') == '1'
if require_verify and not release.sha256_url:
    raise UpdateError('Secure update mode requires a SHA-256 manifest URL')
if require_verify and (not release.sig_url or not _DEFAULT_UPDATE_PUBLIC_KEY.exists()):
    raise UpdateError('Secure update mode requires an Ed25519 signature and public key')
```

In the **default** configuration the signature is never checked:

```python
# gateos_manager/updater.py:204
if release.sig_url and require_verify:      # <- signature verification requires the flag
```

and if the release feed simply omits a `.sha256` asset, the hash check is skipped too
(`updater.py:178` `if release.sha256_url:` … `elif require_verify:` at `:200`). The staging marker is
then written unconditionally:

```python
# gateos_manager/updater.py:211-212
marker = dest.with_suffix('.ready')
marker.write_text(release.version)
```

and `schedule_apply()` turns that marker into a root-level `dpkg -i` at next boot:

```python
# gateos_manager/updater.py:262-266
dropin.write_text(
    '[Service]\n'
    f'ExecStartPre=/usr/bin/dpkg -i {deb_file}\n' ...
```

The test suite codifies the insecure default. `tests/test_updater_extended.py:122-140` builds a
release with `sha256_url=''` and `sig_url=''` and asserts the `.ready` marker is written:

```python
mock_retrieve.assert_called_once_with(rel.download_url, dest)
assert marker.exists()
assert marker.read_text() == '2.0.0'
```

Additional gaps: `_verify_ed25519` (`updater.py:214-224`) is in the missed-lines block — **never
executed by any test**; `download_url` comes straight from the feed JSON with no scheme or host
allowlist (`updater.py:116-118`, used at `:174`), so a compromised or redirected feed chooses the
download origin; the update public key path (`updater.py:41`) is `/etc/gateos/keys/signing.pub`,
which nothing installs; and there is no rollback implementation despite the module docstring
promising one.

### (g) Plugin signature verification and hook execution — STILL-OPEN

The default check is **non-cryptographic**. Presence of any file whose name ends in `.sig` inside the
plugin's own distribution is accepted as proof of signing:

```python
# gateos_manager/plugins/registry.py:70-77
sig_files = [f for f in dist.files or [] if str(f).endswith('.sig')]
if sig_files:
    if os.getenv('GATEOS_REQUIRE_PLUGIN_SIGNATURES') != '1':
        return True                      # <- "signed" because a filename ends in .sig
```

The test suite asserts exactly this behaviour as correct:

```python
# tests/test_phase13_plugin_sandbox.py:63-71
def test_returns_true_when_dist_has_sig_file(self, monkeypatch):
    monkeypatch.setenv("GATEOS_ALLOW_UNSIGNED_PLUGINS", "false")
    mock_dist.files = [MagicMock(__str__=lambda s: "RECORD.sig")]
    ...
    assert result is True
```

Even with `GATEOS_REQUIRE_PLUGIN_SIGNATURES=1`, the cryptographic path has a **trust-anchor
inversion**: the verifying public key is read from the plugin's own distribution, so a malicious
plugin ships its own keypair and verifies against itself:

```python
# gateos_manager/plugins/registry.py:81-94
public_key_files = [f for f in dist.files or [] if str(f).endswith('gateos-signing.pub')]
...
record    = dist.locate_file(record_files[0]).read_bytes()
signature = base64.b64decode(dist.locate_file(sig_files[0]).read_text().strip(), validate=True)
public_key = serialization.load_pem_public_key(dist.locate_file(public_key_files[0]).read_bytes())
public_key.verify(signature, record)
return True
```

The key must come from a Gate-OS-controlled trust store (`/etc/gateos/keys/signing.pub`, the same
anchor `security/signing.py` already uses), never from the artefact being verified. Lines 82-92 are
also in the missed-lines block — the crypto path is **never executed by a test**.

**In-process vs out-of-process:** untrusted plugins still load in-process by default:

```python
# gateos_manager/plugins/registry.py:163-168
if isolate:
    if _load_plugin_isolated(ep) is not True:
        continue
    continue                 # <- isolate mode registers nothing; plugins are inert
plugin = ep.load()           # <- default: arbitrary code in the manager process
```

So the configuration is binary and neither option is correct: default = full in-process trust;
`GATEOS_PLUGIN_ISOLATE=1` = plugins exist but do nothing (asserted at
`tests/test_phase13_plugin_sandbox.py:95-108`, which checks `discover_entrypoint_plugins() == []`).
There is no RPC/IPC channel, so "out-of-process hook execution" is unimplemented — ROADMAP admits
this in the same line it marks `[x]`.

Finally, `invoke()` swallows every exception from every hook
(`gateos_manager/plugins/registry.py:38-43`), so a hook that fails to apply a security control is
indistinguishable from one that succeeded.

### (h) Token generation, rotation and rate limiting — PARTIALLY-FIXED

**Generation** is sound: `secrets.token_hex(32)` → 256 bits (`gateos_manager/api/auth.py:63`), asserted
to be 64 lowercase hex chars at `tests/test_phase13_api_security.py:30-36`.

Weaknesses:

1. **Non-constant-time comparison.** `return presented == required` (`auth.py:49`) is a
   short-circuiting byte compare over a secret. Use `secrets.compare_digest`.
2. **Rotation does not persist by default.** When `GATEOS_API_TOKEN_FILE` is unset, `rotate_token`
   writes to `os.environ` only (`auth.py:75`), so the rotated token is lost on restart and any other
   process keeps using the old one. There is no token TTL, no expiry, no revocation list, and no
   support for more than one valid token, so rotation always implies a hard cutover.
3. **No rate limit on the auth endpoint.** `rotate_token_endpoint`
   (`gateos_manager/api/server.py:135-149`) performs an unlimited-attempt token comparison;
   `rate_consume` is only called on `/switch/{name}` (`server.py:162`). `/shutdown` (`server.py:180`)
   is likewise unlimited. The static token is therefore online-brute-forceable.
4. **The rate limiter is bypassable by the caller.** The bucket key is attacker-chosen:

   ```python
   # gateos_manager/api/server.py:159-162
   header_client_id = request.headers.get("x-client-id")
   client_key = x_client_id or header_client_id or "anon"
   allowed, limit, remaining, reset_at = rate_consume(f"switch:{client_key}")
   ```

   Varying `x-client-id` per request gives each request its own fresh bucket. The key must be derived
   from an authenticated identity or the peer address.
5. **Rate limiting is off by default** (`gateos_manager/api/rate_limit.py:28-31`: `limit = None`
   unless `GATEOS_API_RATE_LIMIT` is set) and the bucket dict is never evicted
   (`rate_limit.py:24`) — an unbounded in-memory map keyed by a client-controlled string is itself a
   memory-exhaustion vector.
6. **Functional auth bug that will bite on a real image:** the UI client sends the static token as
   `Authorization: Bearer <token>` (`gateos_manager/ui/api_client.py:52-56`), but `/switch/{name}`
   only feeds the `Authorization` header to `verify_oidc_token` and only feeds the `x-token` header
   to `verify_token` (`server.py:156-157`). With a static token configured and OIDC disabled,
   **the shipped GTK panel can never authenticate a switch** — it will always receive 401. No test
   covers the UI→API pair end to end.

### (i) `subprocess` with `shell=True` or unquoted interpolation — PARTIALLY-FIXED

**No `shell=True` exists in the repository.** Measured: grep for `shell\s*=\s*True` across all
`*.py`, `*.sh`, `*.yml`, `*.yaml` returned zero matches. No `os.system` or `os.popen` either. Every
production `subprocess.run` passes an argv **list**:

- `gateos_manager/containers/manager.py:147-152` (`run`), `:190-193` (`stop`), `:197-200` (`rm`)
- `gateos_manager/services/__init__.py:96-100` (`["systemctl", "is-active", "--quiet", service_name]`)
- `gateos_manager/updater.py:267-272` (`['systemctl', 'daemon-reload']`)
- `gateos_manager/packaging/__init__.py:139` (`["dpkg-deb", "--build", ...]`)

All have explicit `timeout=` and `check=False` with return-code handling. Container `command` strings
are `shlex.split` before being appended (`manager.py:145`), which is the right call.

One genuine injection sink remains — not a shell, a **Python code** injection:

```python
# gateos_manager/plugins/registry.py:101-105
cmd = [
    sys.executable,
    '-c',
    f"import importlib; ep = importlib.import_module('{ep.value.split(':')[0]}'); print('ok')",
]
```

`ep.value` comes from third-party package metadata. A distribution declaring an entry point such as
`gateos.plugins: x = a'); __import__('os').system('...'); ('` breaks out of the string literal and
executes arbitrary code in the "isolation" subprocess. The subprocess runs with `sys.executable` and
an environment that still forwards `PATH`, `HOME`, `LANG` and every `GATEOS_*` variable
(`registry.py:106-110`), so it is a weak boundary at best. Pass the module name via `argv` and
`importlib.import_module(sys.argv[1])`, and validate it against `str.isidentifier()` per dotted
segment first.

Lower-severity observation: `gateos_manager/containers/manager.py:155-158` logs the runtime's raw
`stderr` into the structured log. `gateos_manager/logging/structured.py` has **no redaction** (unlike
`gateos_manager/telemetry/otlp.py:79-82`, which maintains a `password/secret/token/api_key/
authorization/credential/private_key` denylist). Because container `-e KEY=VALUE` pairs are built from
`spec['env']` (`manager.py:133-134`), a podman error echoing the command line would write environment
secrets to stdout logs.

### (j) Committed secrets and key material — VERIFIED-CLEAN

Scanned every file under the repository root (excluding `.git/`, `site/`, `*.egg-info/`, binaries, and
files over 2 MB) for nine patterns. **Zero matches:**

| Pattern | Matches |
|---|---|
| `BEGIN [A-Z ]*PRIVATE KEY` | 0 |
| `BEGIN CERTIFICATE` | 0 |
| `AKIA[0-9A-Z]{16}` (AWS access key ID) | 0 |
| `ghp_[A-Za-z0-9]{36}` (GitHub PAT, classic) | 0 |
| `github_pat_` (GitHub PAT, fine-grained) | 0 |
| `xox[baprs]-` (Slack) | 0 |
| `AIza[0-9A-Za-z_-]{35}` (Google API key) | 0 |
| `eyJ[A-Za-z0-9_-]{20,}` (base64url JWT header) | 0 |
| `(?i)(password\|secret\|api_key\|apikey)\s*[:=]\s*['\"]<8+ literal chars>['\"]` | 0 |

A separate file-extension sweep for `*.pem`, `*.key`, `*.pub`, `*.p12`, `*.pfx`, `*.crt`, `*.jks`,
`.env`, `*.env` outside `.git/` also returned **nothing**. Credentials are consistently read from
environment variables or files at runtime. No secret values are reproduced in this report.

---

## 4. Dependency reality

Method: parsed every `import` / `from … import` in `gateos_manager/`, `gateos_mcp/`, `ultra_ai_mcp/`,
`scripts/` with `ast`, filtered out `sys.stdlib_module_names` and first-party packages, then compared
against `pyproject.toml`.

### 4.1 Imports vs declarations

| Module imported | Where imported | Declared in `pyproject.toml` | Finding |
|---|---|---|---|
| `yaml` (PyYAML) | `manifest/loader.py:12`, `switch/orchestrator.py:177` | core `PyYAML>=6.0` | OK |
| `jsonschema` | `manifest/loader.py:11`, `ai_native/policy.py:8` | core `jsonschema>=4.21.0` | OK |
| `jose` | `api/auth.py:108-109` | core `python-jose[cryptography]>=3.3.0` | OK, and guarded inside `try` |
| `cryptography` | `security/signing.py:24-29`, `updater.py:217-219`, `plugins/registry.py:79` | **not declared directly** — arrives only via the `[cryptography]` extra of `python-jose` | **Missing declaration.** A direct import of a transitive dependency. `security/signing.py` guards with `try/except ImportError` + `_require_crypto()`, but `plugins/registry.py:79` and `updater.py:217` import it inside broad `except Exception` / `except (ValueError, OSError, InvalidSignature)` handlers — in `registry.py` an `ImportError` is caught by `except Exception: pass` at `:95-96` and then falls through to `_allow_unsigned()`, i.e. **a missing `cryptography` silently downgrades plugin verification**. Add `cryptography>=42` to core deps. |
| `fastapi` | `api/server.py:10-12`, `api/websocket.py:29` | `[api]` and `[dev]` extras only | Correct for an optional server, and `cli.py:67-71` catches `ImportError` with a helpful message. But `api/websocket.py` has **no guard**, so importing it directly without the extra raises a raw `ImportError` |
| `pydantic` | `api/server.py:12` | `[api]`, `[dev]` | OK (same extra as FastAPI) |
| `uvicorn` | `api/server.py:205` | `[api]`, `[dev]` | OK, imported lazily inside `run_server` |
| `watchdog` | `watch/reloader.py:9-10` | `[watch]`, `[dev]` | OK, guarded with `try/except ImportError` and an `Observer is None` check at `:28` |
| `gi` (PyGObject) | `ui/__init__.py:28`, `ui/app.py`, `ui/env_list.py`, `ui/status_bar.py`, `ui/switch_button.py`, `ui/tray.py` | **not declared in any extra** | **Missing declaration** for a declared console script. `[project.scripts] gateos-ui = "gateos_manager.ui.app:main"` exists, but `pip install gateos-manager` installs the entry point with no way to satisfy it. Guarded (`ui/__init__.py:27-36`, `require_gtk()` at `:43-50`), so it degrades with a clear message rather than crashing — acceptable because PyGObject is normally a distro package, but it should be documented as a system requirement and ideally offered as a `[ui]` extra |
| `dde_plugin_manager` | `ui/dde_panel.py:24` | not declared, not on PyPI | Acceptable — Deepin-only, guarded |
| `httpx` | tests only (via `fastapi.testclient`) | `[dev]` | OK |
| `coverage-badge` | nothing imports it; no Makefile or workflow target invokes `coverage-badge` (grepped) | `[dev]` | **Unused declaration** |
| `ruff` | tool, not imported | `[dev]` | OK |

### 4.2 Optional imports without guards

| Location | Import | Guard |
|---|---|---|
| `gateos_manager/api/websocket.py:29` | `from fastapi import APIRouter, WebSocket, WebSocketDisconnect` | **None.** Module-level, unguarded, in a package whose FastAPI dependency is optional |
| `gateos_manager/plugins/registry.py:79` | `from cryptography.hazmat.primitives import serialization` | Wrapped by `except Exception: pass` at `:95-96`, which **fails open** to `_allow_unsigned()` instead of failing closed |
| `gateos_manager/updater.py:217-219` | `cryptography` imports inside `_verify_ed25519` | `except (ValueError, OSError, InvalidSignature)` does **not** catch `ImportError`, so a missing `cryptography` raises an uncaught `ImportError` out of `apply_update` instead of `UpdateError` |
| `gateos_manager/security/signing.py:24-33` | `cryptography` | Correct: sets `_CRYPTO_AVAILABLE=False` and `_require_crypto()` raises `SigningError` |

### 4.3 Pinning

**Every dependency is unpinned at the top.** All 16 entries use `>=` with no upper bound; the only
upper bounds in the file are the two `docs` extras (`mkdocs-material>=9.5,<10`,
`mkdocs-git-revision-date-localized-plugin>=1.2,<2`). There is no lockfile, no
`constraints.txt`, and no `requirements.txt` in the repo root (despite
`docs/architecture/supply-chain.md` referencing a "pinned `requirements.txt`").

This is not theoretical: it caused one of the two measured test failures. `fastapi>=0.111.0` resolved
to **0.165.0** with **starlette 1.10.0**, in which `app.routes` no longer yields objects with a
`.path` attribute, breaking `tests/test_mobile_companion.py:173`. `ruff>=0.1.0` is the widest range in
the file and resolved to **0.17.6**, which is why `ruff check` now reports 44 errors in
`gateos_manager` and 117 in `tests` against a configuration written for an older ruff.

Resolved versions in this review's venv, for reproducibility: `pytest 9.2.0`, `pytest-cov 7.1.0`,
`pytest-asyncio 1.5.0`, `coverage 7.17.5`, `fastapi 0.165.0`, `starlette 1.10.0`, `pydantic 2.14.4`,
`uvicorn 0.55.0`, `httpx 0.29.0`, `PyYAML 6.0.4`, `jsonschema 4.26.0`, `python-jose 3.5.0`,
`cryptography 50.0.2`, `ruff 0.17.6`, `watchdog 7.1.1`.

---

## 5. Test quality, not just count

I read 14 test files in full or in substantial part (more than the 12 requested):
`test_security_hardening.py`, `test_phase13_api_security.py`, `test_phase13_plugin_sandbox.py`,
`test_phase13_supply_chain.py`, `test_container_manager_runtime.py`, `test_updater_extended.py`,
`test_switch_orchestrator_enhanced.py`, `test_perf_switch_latency.py`, `test_auth.py`,
`test_beta_release.py`, `test_ui_components.py`, `test_containers_and_watch.py`,
`test_mobile_companion.py`, `test_packaging.py`.

| Test file | Tests | Judgement |
|---|---|---|
| `test_security_hardening.py` | 19 | **Strong on signing, weak on enforcement.** The Ed25519 tests are genuine: real keypair, real signature, tamper detection (`:181-190`), 64-byte length check (`:163`), missing-sig error (`:193-198`), CLI round-trip (`:218-253`). The AppArmor/seccomp half only asserts **file contents** (`deny /etc/shadow` at `:62`, `SCMP_ACT_ERRNO` default at `:126-134`). Nothing verifies a profile is loaded or applied |
| `test_phase13_api_security.py` | 19 | **Mostly real, with one codified vulnerability.** Token rotation and `/auth/rotate-token` 401 paths are genuine HTTP assertions. All five OIDC tests assert only *rejection* — the accept path is untested (§3b). `test_ws_accepts_no_token_when_auth_disabled` (`:181-189`) asserts fail-open as desired behaviour |
| `test_phase13_plugin_sandbox.py` | 13 | **Asserts the weakness as the contract.** `test_returns_true_when_dist_has_sig_file` (`:63-71`) asserts a filename ending in `.sig` means "signed". `test_isolate_mode_does_not_load_plugin_in_process` (`:95-108`) asserts `discover_entrypoint_plugins() == []`, i.e. isolation = no plugins. `metadata.distribution` is mocked throughout; the crypto branch (`registry.py:82-92`) is never run |
| `test_phase13_supply_chain.py` | 10 | **Good unit tests of the wrong unit.** The nine `_check_digest_pins` cases are precise (short digest rejected at `:85-94`, empty image ignored at `:75-77`). But no test calls `load_manifest` with `GATEOS_REQUIRE_DIGESTS=1`, so the *enforcement* branch (`loader.py:153-154`) is untested, and no test notices that all 8 shipped images violate the policy. The two SBOM tests assert only that a mocked `emit` was called |
| `test_container_manager_runtime.py` | 23 | **Mock-shaped, argv-focused.** All 14 runtime tests patch `subprocess.run` and assert membership in `mock_run.call_args[0][0]`. That is the right thing to assert for argv construction, and it catches regressions in mounts/ports/env/`shlex`. But **no test asserts a single isolation flag appears in the argv** — the `--read-only`/`apparmor=`/`seccomp=` assertions live in `test_containers_and_watch.py:39-51` and test `isolation_args()` in isolation, never the integrated `cmd` at `manager.py:138`. Zero real containers |
| `test_updater_extended.py` | 11 | **Asserts the insecure default.** `test_apply_update_real_download_success` (`:122-140`) stages a package with no checksum and no signature and asserts the `.ready` marker is written. Only one secure-mode test exists (`:144-150`), and it checks the *error message*, not verification. `_verify_ed25519` has no test at all. `urlretrieve` is mocked, so no byte is ever hashed |
| `test_switch_orchestrator_enhanced.py` | 6 | **4 of 6 are trivial.** `test_switch_context_defaults`, `test_switch_context_correlation_id`, `test_switch_context_with_data` just construct a dataclass and read fields back. `test_switch_requires_manifest_signature_in_secure_mode` (`:67-74`) is a real negative test. No test covers the signature *success* path, and no test covers the rollback block (`orchestrator.py:138-151`, in the missed-lines range) |
| `test_perf_switch_latency.py` | 4 | **The weakest file relative to its claim.** Sets `GATEOS_CONTAINER_DRY_RUN=1` / `GATEOS_PROFILE_DRY_RUN=1` at module scope (`:21-22`), then asserts `perform_switch` completes in under 3 s. In dry-run, `perform_switch` does a `json.loads` and writes to an in-memory dict — the measured "10-container switch" times a dictionary update. This cannot support the "P95 switch latency < 3 s" claim in `docs/business/vision-mission.md:36`. It also uses `perform_switch`, the path with no signature or digest checks |
| `test_auth.py` | 4 | Real HTTP assertions on token precedence (file over env), correctly distinguishing 401-before-404. `test_auth_disabled_allows_without_token_header` (`:6-12`) documents that `/environments` is unauthenticated |
| `test_beta_release.py` | 20 | Version parsing tests are genuine and precise. The `check_for_update` tests feed hand-built `MagicMock` HTTP responses, which is appropriate for feed parsing. Contains 3 near-trivial assertions |
| `test_ui_components.py` | 52 | **Highest count, lowest value density.** 692 LOC of which ~70 lines are a hand-written fake `gi` module tree (`:22-90`). 68 lines match `assert_called`/`assert True`/`pass`. It tests that the code calls the mock the way the mock expects — it would not catch a GTK4 API change, a layout error, or a signal-wiring mistake. These 52 tests are 13% of the suite count and a large share of the 92% coverage figure |
| `test_containers_and_watch.py` | 4 | Small but the single most valuable security test in the suite: `test_isolation_args_attach_runtime_policy` (`:39-51`) asserts real flag strings |
| `test_mobile_companion.py` | 12 | Real WebSocket connect/echo tests through `TestClient`. One test (`:173`) reaches into `app.routes` private structure and is now broken by starlette 1.10 |
| `test_packaging.py` | 14 | Asserts file contents of generated control/preseed/postinst files — genuine. `dpkg-deb` is mocked (`:59`), so no `.deb` is ever built or installed. One POSIX-only permission assertion (`:100`) |

**Pattern:** the suite is well-built for *argv and string construction* and for *rejection* paths, and
systematically avoids three things: (1) the accept/success path of every cryptographic control,
(2) any integration across a process or network boundary, and (3) any assertion that a secure-mode
environment variable produces a secure outcome end to end. Several tests pin the insecure default as
the expected contract, which means **turning on the Phase 6 controls would require changing tests** —
a structural obstacle to closing these findings.

### 5.1 Top 10 untested risk areas

Ranked by impact on a bootable ISO and on the security claims.

| # | Risk area | Why it matters | Current evidence |
|---|---|---|---|
| 1 | **ISO builds and boots** | The core product claim. `scripts/build-iso.sh` (13.7 KB) and `scripts/qemu-boot-test.sh` have **no test and no CI job**; `dist/iso/` holds no artefact | NOT-MEASURED (needs Linux + root + `debootstrap`/`xorriso`/`qemu`) |
| 2 | **AppArmor/seccomp actually constrain a container** | Profiles are tested as text only; `seccomp=gateos-security` is passed as a bare name, not a file path, so the argv is likely invalid for podman | No test starts a container |
| 3 | **The OIDC accept path** | `_verify_jwt_signature` (`auth.py:108-124`) has 0% coverage and takes `alg` from the token header | 5 tests, all negative |
| 4 | **Plugin signature crypto path** | `registry.py:82-92` uncovered; trust anchor is inside the artefact being verified | `metadata.distribution` always mocked |
| 5 | **OTA end-to-end with real bytes** | `_verify_ed25519` (`updater.py:214-224`) uncovered; `urlretrieve` always mocked; `dpkg -i` drop-in never executed; no rollback implementation | `tests/test_updater_extended.py` |
| 6 | **Switch rollback** | `_rollback` (`orchestrator.py:138-151`) is in the missed-lines block. A failed switch leaving containers up and the CPU governor pinned is the worst user-visible failure mode | `test_switch_failure_shutdown_hook.py` has 1 test |
| 7 | **CPU governor / sysfs writes** | `profile/__init__.py:102-126` uncovered (76%); real behaviour needs root on Linux. GPU mode and NIC priority are documented and unimplemented | NOT-MEASURED on this host |
| 8 | **UI → API authentication** | The functional 401 bug in §3h(6) exists precisely because no test exercises `GateOSAPI` against the real `app` | `test_ui_components.py` mocks the HTTP layer; `test_auth.py` never uses `GateOSAPI` |
| 9 | **MCP servers** | `gateos_mcp/server.py` and `ultra_ai_mcp/server.py` are at **0% coverage, 87 statements**, excluded from every coverage command. `gateos_mcp` contains a path-traversal guard (`server.py:32`) and a write-blocking gate (`:38`) that nothing verifies | 0 tests |
| 10 | **Real systemd lifecycle and service conflicts** | Every `systemctl` call is mocked; `ServiceManager` silently forces dry-run when `systemctl` is absent (`services/__init__.py:40`), so a packaging mistake that removes `systemctl` from `PATH` would look like success | `test_service_manager_runtime.py` fully mocked |

### 5.2 Related non-security findings worth recording

- **`make lint` is narrower than CI believes.** The `lint` target runs `ruff check gateos_manager`
  only (`Makefile`), leaving `tests/` (117 errors), `gateos_mcp/` and `ultra_ai_mcp/` unlinted.
- **ISO checksum verification does now exist**, contradicting the AUDIT line "ISO downloads are not
  checksum-verified": `scripts/build-iso.sh:97-105` downloads `SHA256SUMS` from
  `releases.ubuntu.com` and runs `sha256sum -c -`, dying if no line matches. **But** the SHA256SUMS
  file itself is not GPG-verified against the Ubuntu signing key, so the integrity chain terminates
  at TLS. The output ISO gets a `.sha256` (`:267-270`) but is not signed.
- **`verify()` claims a "canonical payload"** (`security/signing.py:138`) but hashes raw file bytes
  (`:144-147`). Any whitespace or key-order change to a YAML manifest invalidates the signature. This
  is safe, just mis-documented, and it makes signing brittle against formatters and `_migrate_v1_to_v02`.
- **`apply_isolation` is invoked twice per container start** (`containers/manager.py:124` and `:145`),
  double-emitting `security.isolation.apply` telemetry.

---

## 6. Adjudication: AUDIT vs ROADMAP

| AUDIT gap | ROADMAP Phase 6 says | Code today |
|---|---|---|
| "OIDC accepts long bearer strings and the optional JWT path disables signature verification" | `[x]` Real JWT/OIDC validation | **AUDIT is stale on the symptom, right on the substance.** Length acceptance is gone, `verify_signature=False` does not exist. But the code is untested and takes `alg` from the token header |
| "`apply_isolation()` … does not attach AppArmor/seccomp, namespace, or read-only-root flags" | `[x]` flags attach in enforced mode | **ROADMAP is right, with its own caveat honoured.** `isolation_args()` is real and reaches the argv at `manager.py:138`. `apply_isolation()` itself is still the stub AUDIT described. Default-off; cgroup limits do not exist at all |
| "Manifest signatures are not required by the switch path" | `[x]` digest enforcement; "manifest signature enforcement remains" | **Both partly right.** Enforcement exists at `orchestrator.py:70`, default off, and `perform_switch` bypasses it |
| "OTA staging does not verify SHA-256 or Ed25519 … before marking an update ready" | `[x]` SHA-256 in secure mode; "Ed25519 … remains" | **AUDIT describes the default path accurately.** Verification code exists but neither check runs unless the feed provides the assets *and* `GATEOS_UPDATE_REQUIRE_VERIFY=1` |
| "Plugin signature checks are not cryptographic and untrusted plugins can load in-process" | `[x]` Cryptographic verification in secure mode | **AUDIT is correct today.** Default check is a filename suffix (`registry.py:73-77`); the crypto path trusts a key shipped inside the plugin; in-process loading is still the default |
| "unauthenticated `/ws/status` WebSocket" | not listed | **AUDIT stale on the literal claim, correct in effect.** A gate exists at `websocket.py:128`; it fails open with no token configured, and `/environments`, `/environments/{name}` and `/metrics` remain unauthenticated unconditionally |
| "394 passed, 94% coverage" | "403 tests, Phase 0 coverage was 94%" | **403 / 92%.** ROADMAP's count is right, its coverage figure is not |

**Single-sentence answer to the brief:** ROADMAP is right that the code was written; AUDIT is right
that the controls are not in force, because all five Phase 6 items are gated on environment variables
that nothing in the Makefile, the workflows, the `.deb` packaging, or the ISO scripts ever sets.

---

## 7. Ordered remediation backlog

Ordered by (exploitability × blast radius) ÷ effort. Each item names the change, the exact location,
and an acceptance test that must fail before the fix and pass after.

### P0 — must close before any beta or ISO claim

**1. Make the OIDC algorithm list server policy, not token-controlled**

- *Where:* `gateos_manager/api/auth.py:120` — replace `algorithms=[header.get("alg", "")]` with a
  module constant such as `_ALLOWED_ALGS = ("RS256", "RS512", "ES256")`, read from
  `GATEOS_OIDC_ALGORITHMS` with that default. Reject empty `GATEOS_OIDC_CLIENT_ID` at `:112` instead
  of passing `audience=""`. Require `https://` for `GATEOS_OIDC_ISSUER` / `GATEOS_OIDC_JWKS_URL`
  unless `GATEOS_OIDC_ALLOW_INSECURE=1`.
- *Acceptance test:* new `tests/test_oidc_verification.py` that (a) generates an RSA keypair, serves a
  JWKS from a local `http.server` or a patched `urlopen`, mints a valid RS256 token and asserts
  `verify_oidc_token(tok) is True`; (b) mints a token with `alg: none` and a `kid` present in the
  JWKS and asserts `False`; (c) mints an HS256 token signed with the RSA public key bytes and asserts
  `False`; (d) mints a valid token with a wrong `aud` and asserts `False`; (e) asserts
  `verify_oidc_token` returns `False` when `GATEOS_OIDC_CLIENT_ID` is unset. Coverage of
  `api/auth.py` must reach 100% with no `pragma: no cover` added.

**2. Anchor plugin signature verification in a Gate-OS trust store and make it the default**

- *Where:* `gateos_manager/plugins/registry.py:73-94`. Delete the `if os.getenv('GATEOS_REQUIRE_
  PLUGIN_SIGNATURES') != '1': return True` shortcut at `:74-75`. Load the public key from
  `GATEOS_KEY_DIR` / `/etc/gateos/keys/signing.pub` (the anchor `security/signing.py:34` already
  uses), never from `dist.files`. Narrow `except Exception: pass` at `:95-96` so `ImportError` on
  `cryptography` fails **closed**.
- *Acceptance test:* build two throwaway wheels in `tmp_path` — one whose `RECORD` is signed by the
  trust-store key, one that ships its own `gateos-signing.pub` plus a self-made signature. Assert the
  first loads and the second is rejected. Rewrite
  `tests/test_phase13_plugin_sandbox.py::test_returns_true_when_dist_has_sig_file` to assert
  `False` for a bare `RECORD.sig`. Assert `_verify_plugin_signature` returns `False` when
  `cryptography` is unavailable (`monkeypatch` the import).

**3. Remove the Python code-injection sink in plugin isolation**

- *Where:* `gateos_manager/plugins/registry.py:101-105`. Replace the f-string `-c` payload with
  `[sys.executable, "-c", "import importlib,sys; importlib.import_module(sys.argv[1])", module_name]`
  and validate `module_name` with `all(p.isidentifier() for p in module_name.split("."))` before the
  call, rejecting anything else.
- *Acceptance test:* a test that constructs an `EntryPoint` whose `value` is
  `"a'); open(sentinel,'w').write('pwned'); ('"` (sentinel path under `tmp_path`), calls
  `_load_plugin_isolated`, and asserts the sentinel file does **not** exist and the function returns
  `False`.

**4. Add cgroup resource limits to the container argv**

- *Where:* `gateos_manager/security/isolation.py:20-35` — append `--memory`, `--memory-swap`,
  `--cpus`, `--pids-limit` from `spec['resources']` with conservative defaults, and emit them
  unconditionally (not only under `GATEOS_SECURITY_ENFORCE`). Extend
  `gateos_manager/manifest/schemas/environment-manifest-v*.yaml` with the `resources` block.
- *Acceptance test:* extend `tests/test_containers_and_watch.py` to assert `--memory`, `--cpus` and
  `--pids-limit` with the expected values appear in `isolation_args(spec)`, **and** add a test in
  `tests/test_container_manager_runtime.py` that patches `subprocess.run` and asserts those flags are
  present in `mock_run.call_args[0][0]` — closing the current gap where no test checks the integrated
  argv.

**5. Verify OTA integrity unconditionally**

- *Where:* `gateos_manager/updater.py:160-212`. Invert the logic: a missing `sha256_url` or `sig_url`
  is a hard `UpdateError` unless `GATEOS_UPDATE_ALLOW_UNVERIFIED=1` is explicitly set. Change
  `:204` from `if release.sig_url and require_verify:` to always verify. Add an `https://`-only
  host allowlist for `download_url` (`:174`). Catch `ImportError` in `_verify_ed25519` (`:216-224`)
  and convert to `UpdateError`. Write the `.ready` marker only after both checks pass.
- *Acceptance test:* a test that generates a real Ed25519 keypair, writes a fake `.deb` to
  `tmp_path`, computes its real SHA-256 and a real detached signature, serves all three through a
  patched `urlopen`/`urlretrieve`, and asserts the marker is written. Then three negative tests:
  corrupted bytes → `UpdateError('SHA-256 verification failed')` and no marker; signature from a
  different key → `UpdateError` and no marker; absent `sha256_url` → `UpdateError` with the default
  (no env vars set). Rewrite `test_apply_update_real_download_success` accordingly.

**6. Close the WebSocket and read-endpoint fail-open**

- *Where:* `gateos_manager/api/auth.py:40-49` — stop returning `True` when nothing is configured.
  Require either a token or OIDC; refuse to start otherwise unless `GATEOS_API_DEV_INSECURE=1` is set
  and a loud warning is logged. Replace `presented == required` at `:49` with
  `secrets.compare_digest`. Add `Security(api_key_scheme)` to `list_environments`
  (`gateos_manager/api/server.py:112`), `get_environment` (`:117`) and `metrics_endpoint` (`:68`).
  Drop the `?token=` query-parameter path (`websocket.py:129`) in favour of the header, or at minimum
  stop logging the raw path. Make the `gateos-api.service` unit provision
  `GATEOS_API_TOKEN_FILE` with a 0600 file at install time
  (`gateos_manager/packaging/__init__.py`).
- *Acceptance test:* assert `/ws/status` closes with 4401, and `/environments`,
  `/environments/{name}`, `/metrics` return 401, when **no** environment variables are set — the
  inverse of today's `test_ws_accepts_no_token_when_auth_disabled` and `test_auth_disabled_allows_
  without_token_header`, both of which must be rewritten. Add a timing-independence test asserting
  `secrets.compare_digest` is the comparison used.

### P1 — close before the beta gate

**7. Enforce manifest signatures by default and delete the bypass**

- *Where:* `gateos_manager/switch/orchestrator.py:70` — invert to
  `GATEOS_ALLOW_UNSIGNED_MANIFESTS != '1'`. Either delete `perform_switch` (`:156-183`) or route it
  through `load_manifest` + `verify`. Install `signing.pub` from
  `gateos_manager/packaging/__init__.py` and sign `examples/environments/*.yaml` in the release
  pipeline.
- *Acceptance test:* assert `switch_environment('dev', ...)` raises `SwitchError` for an unsigned
  manifest with **no** environment variables set, and succeeds after `sign()`; assert
  `perform_switch` on an unsigned manifest also raises. Add a test that exercises the
  `_rollback` block (`:138-151`) by making `container_mgr.start` raise, asserting services are
  stopped and `restore_defaults` is called.

**8. Make digest pinning satisfiable, then enforce it**

- *Where:* pin all 8 images in `examples/environments/{design,dev,gaming,security}.yaml` to
  `@sha256:<hex64>` (and replace the placeholder `ghcr.io/example/burp-suite`), then invert
  `gateos_manager/manifest/loader.py:152` to enforce unless
  `GATEOS_ALLOW_MUTABLE_TAGS=1`. Surface `data["_warnings"]` through the API and the CLI.
- *Acceptance test:* a test that iterates `examples/environments/*.yaml`, calls
  `load_manifest(f, schema, require_digest_pins=True)` and asserts no
  `ManifestValidationError` — i.e. the shipped content complies with the shipped policy. Add a
  negative test asserting a `:latest` image raises with default env.

**9. Fix the rate limiter key and extend coverage to auth endpoints**

- *Where:* `gateos_manager/api/server.py:159-162` — derive the bucket key from the authenticated
  subject (token hash or OIDC `sub`) plus `request.client.host`, never from `x-client-id`. Call
  `rate_consume` in `rotate_token_endpoint` (`:135`) and `shutdown` (`:180`). Add bucket eviction and
  a size cap in `gateos_manager/api/rate_limit.py:24`. Ship a non-`None` default limit.
- *Acceptance test:* with `GATEOS_API_RATE_LIMIT=2`, issue 5 `/switch` requests each with a distinct
  `x-client-id` and assert the 3rd returns 429; issue 5 `/auth/rotate-token` requests with a wrong
  token and assert 429 before the 5th; assert `len(rate_limit._buckets)` stays bounded after 10,000
  distinct keys.

**10. Pin dependencies and declare the real ones**

- *Where:* `pyproject.toml` — add `cryptography>=42,<51` to core `dependencies`; add upper bounds to
  all 16 entries (`fastapi>=0.111,<1`, `starlette` pinned transitively via a
  `constraints.txt`, `ruff>=0.5,<0.13`); drop the unused `coverage-badge`; add a `[ui]` extra or a
  documented system requirement for PyGObject; guard the module-level `fastapi` import in
  `gateos_manager/api/websocket.py:29`. Commit a lockfile and have CI install from it.
- *Acceptance test:* `pip install -e .` in a clean venv followed by
  `python -c "import gateos_manager.security.signing, gateos_manager.updater"` succeeds without the
  `[dev]` extras; `python -c "import gateos_manager.api.websocket"` raises a *clear* error, not a bare
  `ImportError`; `pytest -q` passes with 0 failures on both Linux and the pinned set, which fixes
  `tests/test_mobile_companion.py:173` (rewrite it to use
  `[getattr(r, 'path', None) for r in app.routes]` or `app.router.routes`).

### P2 — quality and claim hygiene

**11. Load AppArmor/seccomp profiles on the host and pass a seccomp *path***

- *Where:* `gateos_manager/security/isolation.py:31` — resolve `seccompProfile` to an absolute path
  under `/usr/share/gateos/profiles/seccomp/` (podman expects a file). Call
  `scripts/load-apparmor-profiles.sh` from the `.deb` post-install
  (`gateos_manager/packaging/__init__.py:87-94`). Reject, don't warn, on `spec['privileged']`
  (`isolation.py:49-50`) and on `apparmor=unconfined`.
- *Acceptance test:* assert `isolation_args({'security': {'seccompProfile': 'gateos-security'}})`
  yields a path ending `profiles/seccomp/gateos-security.json`; assert `apparmor=unconfined` raises;
  assert the generated postinst text contains the profile-load invocation. A Linux CI job should run
  `apparmor_parser -Q profiles/apparmor/*` for a real syntax check.

**12. Fix the UI→API authentication mismatch**

- *Where:* `gateos_manager/ui/api_client.py:52-56` should send `x-token`, or
  `gateos_manager/api/server.py:156-157` should fall back to `verify_token(bearer)`. Pick one and
  cover it.
- *Acceptance test:* an integration test that sets `GATEOS_API_TOKEN`, runs the FastAPI app under
  `TestClient`, points `GateOSAPI` at it, and asserts `switch_environment(name)` does **not** raise
  `APIError('HTTP 401 ...')`.

**13. Bring the MCP servers under test and coverage**

- *Where:* add `--cov=gateos_mcp --cov=ultra_ai_mcp` to the `Makefile` `test-cov` target and to
  `.github/workflows/ci.yml:47`. Write `tests/test_mcp_servers.py`.
- *Acceptance test:* drive `gateos_mcp.server.main` over stdin with `initialize`, `tools/list` and
  `tools/call` frames; assert `describe_environment` with `name="../../../etc/passwd"` returns
  `{"error": "path outside workspace"}` (covering the guard at `server.py:32`), and that
  `switch_environment` returns `status: blocked` with `GATEOS_MCP_READ_ONLY` unset (`:38`). Combined
  coverage for both packages ≥ 85%.

**14. Replace the dry-run latency benchmark with a measurement that means something**

- *Where:* `tests/test_perf_switch_latency.py` — either mark it clearly as a dry-run overhead floor
  and stop citing it, or add a Linux CI job that runs a real podman switch and records P95. Remove the
  "P95 switch latency < 3 s" claim from `docs/business/vision-mission.md:36` until measured.
- *Acceptance test:* the benchmark asserts against a measured baseline committed as data, and CI
  publishes the number as an artefact.

**15. Reconcile the documentation numbers and the coverage gate**

- *Where:* `docs/AUDIT.md` (394/94%), `docs/checkpoints/CHECKPOINT-0.md:10`, `CHECKPOINT-1.md:22`,
  `CHECKPOINT-2.md:12,19`, `CHECKPOINT-3.md:16`, `CHECKPOINT-4.md:19`, `CHECKPOINT-6.md:24`,
  `docs/ai-workspace/CHECKPOINT-A.md:17`, `docs/architecture/overview.md:12` (228 tests / 87%),
  `docs/architecture/supply-chain.md:66` (308 tests / 95%), `docs/plan/requirements.md:69`
  (95% gate / 308 tests), `docs/business/vision-mission.md:83` and `docs/product/features.md:122`
  (both "95%"). Nine different numbers are in circulation; none matches the measured 403/92%. Raise
  `--cov-fail-under` from 70 (`ci.yml:47,110`, `publish.yml:26`) toward the documented target, or
  change the documents.
- *Acceptance test:* a CI step that parses `coverage.xml` and fails if any committed markdown states a
  coverage percentage differing from the measured value by more than one point.

**16. Delete or wire up the dead and test-only code**

- *Where:* remove `OTLPExporter.export_batch` (`gateos_manager/telemetry/otlp.py:234`). Call
  `emit_sbom_generated` (`gateos_manager/security/isolation.py:68`) from the Syft step in
  `.github/workflows/ci.yml`, or delete it. Decide whether `gateos_manager/packaging/` is production
  code (then call it from `scripts/release.sh`) or test fixtures (then move it). Remove
  `structured.debug` or use it. Remove the `# pragma: no cover` markers on
  `apply_isolation`, `_apply_readonly_overlay`, `invoke`, `_load_plugin_isolated`, the plugin
  discovery loop, `_load_token`'s file branch and `/shutdown`, and test them instead.
- *Acceptance test:* `ruff check gateos_manager gateos_mcp ultra_ai_mcp tests` reports 0 errors
  (from 161 today); a repeat of this review's AST-plus-grep scan reports no unreferenced
  definitions; `grep -rn "pragma: no cover" gateos_manager/security gateos_manager/plugins
  gateos_manager/api` returns nothing.

---

## 8. Reproducing this review

```powershell
# Interpreter (the Windows Store `python` shim is a non-functional stub: exit 9009)
& "C:\Users\PC\.local\bin\python3.14.exe" --version          # Python 3.14.3

# Throwaway venv OUTSIDE the repo
& "C:\Users\PC\.local\bin\python3.14.exe" -m venv "$env:TEMP\gateos-review-venv"
& "$env:TEMP\gateos-review-venv\Scripts\python.exe" -m pip install --upgrade pip
& "$env:TEMP\gateos-review-venv\Scripts\python.exe" -m pip install -e ".[dev]"

# Baseline
& "$env:TEMP\gateos-review-venv\Scripts\python.exe" -m pytest --collect-only -q   # 403 collected
& "$env:TEMP\gateos-review-venv\Scripts\python.exe" -m pytest -q                  # 2 failed, 401 passed
& "$env:TEMP\gateos-review-venv\Scripts\python.exe" -m pytest --cov=gateos_manager --cov-report=term-missing -q   # TOTAL 2016 166 92%
& "$env:TEMP\gateos-review-venv\Scripts\python.exe" -m pytest --cov=gateos_mcp --cov=ultra_ai_mcp --cov-report=term-missing -q  # TOTAL 87 87 0%
& "$env:TEMP\gateos-review-venv\Scripts\python.exe" -m ruff check gateos_manager   # 44 errors
& "$env:TEMP\gateos-review-venv\Scripts\python.exe" -m ruff check tests            # 117 errors
```

No repository source file was modified. No git write operation was performed (`git status --porcelain`
showed only `?? docs/review/` before this file was written). The venv lives in `%TEMP%` and can be
deleted with `Remove-Item -Recurse "$env:TEMP\gateos-review-venv"`.

### Items explicitly NOT-MEASURED

| Item | Reason |
|---|---|
| ISO build (`make iso`) | Requires Linux, root, `debootstrap`/`unsquashfs`/`xorriso`/`grub-mkrescue` |
| QEMU/OVMF boot (`make qemu-boot`) | No ISO artefact exists in `dist/iso/`; requires qemu + OVMF |
| Real podman/docker container isolation | No container runtime on this host; every test mocks `subprocess.run` |
| Real systemd service transitions | No `systemctl` on Windows; `ServiceManager` forces dry-run |
| CPU governor sysfs writes | `/sys/devices/system/cpu/*/cpufreq/scaling_governor` does not exist |
| Real GTK4/libadwaita rendering | PyGObject not installed and not declared; tests use a hand-built `gi` mock |
| AppArmor profile syntax (`apparmor_parser -Q`) | Linux-only tool |
| `pip-audit` / CVE status of the resolved dependency set | `pip-audit` is not a declared dependency and is not installed; installing it was out of scope |
| Runtime behaviour of `_verify_jwt_signature`, `_verify_ed25519`, the plugin crypto branch | No test exercises them and I did not add tests (no repo source changes permitted) |
| Whether `seccomp=<bare-name>` is accepted by podman | Needs a live podman; flagged as likely-invalid from the podman CLI contract, not verified |
