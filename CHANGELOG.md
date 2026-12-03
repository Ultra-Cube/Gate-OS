# Changelog

All notable changes to Gate-OS are recorded here. Format: [Keep a Changelog](https://keepachangelog.com/en/1.0.0/). Versioning: [Semantic Versioning](https://semver.org/).

> **Version reconciliation note (2026-11-29).** This file merges two changelogs that previously disagreed (`CHANGELOG.md` and `docs/changelog.md`, now archived at `docs/archive/docs/changelog.md`). Entries below are kept as originally written. Test counts, coverage percentages and dates in historical entries are the figures recorded at the time and were **not re-verified**. The version mismatch described there was closed on 2026-11-30; see the "Version" section of [docs/AUDIT.md](docs/AUDIT.md). No signed release exists.

---

## [2.0.0-alpha.2] - 2026-12-03 - Steel Gate developer pre-release

Fixes a black desktop in alpha.1 on machines without a GPU, and checks the screen in CI from now on.

### Fixed

- **Black screen in alpha.1 on VMs without a GPU.** The live session started on X11, because casper's `/etc/sddm.conf` overrides the SDDM drop-in, and `kwin_x11` crashed on llvmpipe. On Wayland, `kwin_wayland` could not create its framebuffer on QEMU std VGA (bochs-drm). The session now starts on Plasma Wayland (`gateos-sddm-session.service`), and a systemd user environment generator selects KWin's software compositor when the machine has no GPU render node. Machines with a GPU are unaffected.
- Gate Menu tiles and sidebar entries were drawn empty in the `org.kde.desktop` style; they now have explicit `IconLabel` content items.
- Full-colour app icons were tinted into black squares; only `gateos:` icons are tinted now.
- The Everyday Browser tile launches Falkon, which the image ships (Firefox is a snap stub on noble).
- `scripts/dev-check.sh` had CRLF line endings; `*.sh` is now forced to LF.

### Added

- The boot proof measures the screen and fails if the desktop is less than 20% lit (exit 16), then opens the Gate Menu with Meta+Alt+G and keeps a screenshot. Real screenshots are in `docs/images/` and the README.
- The Gate Menu widget has the global shortcut Meta+Alt+G.
- README restored in full, and an index of all documents in `docs/README.md`.

## [2.0.0-alpha.1] - 2026-11-30 - Steel Gate developer pre-release

The first installable Gate-OS image, published as a GitHub pre-release once it passed the boot and install proofs on BIOS and UEFI. It is not GPG-signed, and Secure Boot is not supported. See [docs/INSTALL.md](docs/INSTALL.md).

### Changed (release)

- Version is now `2.0.0a1` (PEP 440; tag `v2.0.0-alpha.1`), read from `pyproject.toml` everywhere.
- The seven environment manifests are signed with the project key (`keys/signing.pub`, also in the image at `/etc/gateos/keys/`). The image now enforces signatures; the relaxation in `gateos-api.service` is gone. Image digest pinning is still relaxed because the example images are placeholders.
- Arabic text in the menus, the installer slideshow and the simulator was reviewed against one glossary ([docs/i18n/ARABIC-GLOSSARY.md](docs/i18n/ARABIC-GLOSSARY.md)).
- CI actions updated (checkout v7, setup-python v7, setup-node v7, upload-artifact v7, download-artifact v8, cache v6).

### Security (release)

- OIDC verification moved from python-jose (PYSEC-2026-4298, no fixed release) and its dependency ecdsa (PYSEC-2026-1325) to PyJWT. `pip-audit --strict` now reports no known vulnerabilities in the dependency set.
- `publish.yml` pinned `pypa/gh-action-pypi-publish` to the v1.14.3 commit. The mutable `release/v1` ref resolved to a version affected by the critical GHSA-5xjx-3w67-w9x9; Grype found it.
- Syft v1.57.2 and Grype v0.122.1. The old Grype rejected its own vulnerability database, so the scan had never actually run.

### Fixed (release)

- The Plasma session env file (`etc/skel/.config/plasma-workspace/env/90-gateos-menu.sh`) was hidden by the `env/` virtualenv rule in `.gitignore` and was missing from every CI-built ISO.
- `ci.yml` passes for the first time. Before, it had stopped at Ruff on `main`. yamllint and markdownlint got project configs, `mkdocs build --strict` went from 189 warnings to 0, and the CI step that committed coverage badges is removed.

### Added (release)

- A release job publishes the ISO, `SHA256SUMS`, the SPDX SBOM and the package list. It runs only on `v*` tags, after the boot and install proofs pass.
- `tests/test_signed_manifests.py` fails as soon as a manifest is edited without being re-signed.

Evidence for the items below is in [docs/AUDIT.md](docs/AUDIT.md) [docs/checkpoints/CHECKPOINT-I1.md](docs/checkpoints/CHECKPOINT-I1.md) and [docs/checkpoints/CHECKPOINT-I3.md](docs/checkpoints/CHECKPOINT-I3.md).

### Added

- `iso/` live-build tree (Ubuntu 24.04 noble, amd64, KDE Plasma live session, `gateos-manager` preinstalled) replacing the retired repack path `scripts/build-iso.sh` (ADR-0002).
- `iso/mkiso-hybrid.sh`: re-masters the binary tree with a standalone GRUB so the ISO boots on UEFI as well as BIOS. Secure Boot is not supported (unsigned GRUB).
- CI stages for preflight, ISO build and unattended QEMU boot tests (BIOS and UEFI) with six ordered serial markers ending in `GATEOS-CI-OK`.
- Calamares configuration and `gateos` branding under `iso/config/includes.chroot/etc/calamares/`, and the post-install hook `/usr/local/bin/gateos-post-install`. Never run end to end.
- Scripted install proof, passing on BIOS and UEFI: `scripts/qemu-install-test.sh`, `scripts/ci/run-install-test.sh`, `/usr/lib/gateos/auto-install.sh` (runs only with `gateos.autoinstall=1`), CI job "Install proof", documented in `docs/INSTALL-TEST.md`. It does not run the Calamares GUI.
- The Gate Menu plasmoid is packaged into the ISO by `iso/stage-gate-menu.sh` and the hook `iso/config/hooks/0110-gate-menu.chroot`, converted to Plasma 5.27 / Qt 5.15 (the versions noble ships). A one-time autostart seeds it into the panel. Rendering is unverified.
- Non-gating Gate Menu probe (`/usr/lib/gateos/gate-menu-probe.sh` and `gateos-gate-menu-relay.service`) that reports `GATEOS-MENU:` lines on the serial console, and a bounded 240 s wait in `scripts/qemu-boot-test.sh` to collect them. See `docs/GATE-MENU-EVIDENCE.md`.
- Container confinement by default: no-new-privileges, `--cap-drop ALL`, read-only root with a `noexec` tmpfs `/tmp`. Manifests can add capabilities back with `capAdd` or keep a writable root with `readOnlyRootfs: false` (`gateos_manager/security/isolation.py`).
- `docs/checkpoints/CHECKPOINT-I3.md`.
- `gateos_manager/security/posture.py`: one place that decides whether security controls enforce. `GATEOS_SECURITY_ENFORCE=0` relaxes it.
- Container resource limits (`--memory`, `--cpus`, `--pids-limit`) taken from manifests.
- Gate Menu groundwork: `schemas/menu.schema.json`, `schemas/menu-overrides.schema.json`, `menus/<env>/menu.json` for seven environments, manifests for all seven environments in `examples/environments/` with `spec.menu.ref`, [ADR-0003](docs/decisions/ADR-0003-gate-menu-shell.md) (Proposed), a QML skeleton in `shell/gate-menu/` (never parsed or run), 17 icons in `assets/icons`, and a web simulator in `web/gate-menu/` (never rendered in a browser). 91 schema tests and 11 simulator tests. Not packaged into the ISO.
- CI job `packaging` that installs the built wheel and runs the entry point.
- Review reports under `docs/review/`; `docs/BUILDING.md`, `docs/INSTALL.md`, `docs/INSTALL-TEST.md`.

### Changed

- Documentation consolidated: one roadmap (`docs/ROADMAP.md`, with the I0-I9 ISO breakdown), one changelog (this file), one task board (`TODO.md`). Superseded documents moved to `docs/archive/`.
- README rewritten with evidence-qualified status and no unverified badges.
- Security controls follow the posture and are enforcing unless `GATEOS_SECURITY_ENFORCE=0`. The live image's `gateos-api.service` sets `GATEOS_REQUIRE_MANIFEST_SIGNATURES=0` and `GATEOS_REQUIRE_DIGESTS=0` because no shipped manifest is signed and example images are placeholders.
- OTA verification follows the posture; the OTA drop-in now targets `gateos-api.service`.
- The API reports `gateos_manager.__version__` instead of a hard-coded string. `__version__` is now read from package metadata, so `pyproject.toml` (0.0.6) is the only version source.
- CI coverage gate raised from 70 to 90 and widened to `gateos_mcp` and `ultra_ai_mcp`. It has not yet run in CI: `ci.yml` triggers only on `main` and on pull requests.
- The build hook enables `gateos-auto-install.service`; the unit is a no-op without `gateos.autoinstall=1`.

### Fixed

- Gate Menu tiles failed to load: a custom `locale` property shadowed the FINAL `Control.locale`. Renamed to `localeName`, and a static guard test was added.
- Image SBOM found no package manifest: Ubuntu-mode live-build names it `filesystem.manifest`.
- The built wheel contained no Python code. It now does, and CI installs it and runs the entry point.
- A committed `gateos_manager.egg-info` reported version 0.0.0; it was removed and is now gitignored.
- The live-build tree failed to build in the earlier review (non-executable `auto/config`, wrong boot-menu directory, `timeout 0`); it now builds in CI.

### Security

- API authentication fails closed when no credential is configured; token comparison is constant-time.
- OIDC: algorithm pinned to configuration (default RS256), audience required.
- `/environments`, `/environments/{name}` and `/metrics` require authentication.
- Plugin signatures are verified with the host key directory over the distribution `RECORD`; the plugin probe no longer interpolates entry-point text.
- `switch_environment` enforces manifest signatures and digest pins according to the posture.
- Still open: manifests are unsigned; images are not pinned; WebSocket auth uses the same `verify_token` and still accepts a query-string token; Secure Boot is unsupported.

### Verified

- Gate Menu QML loads without errors in the live session, run 46698422950 (qml-errors 0, BIOS and UEFI).
- Image SBOM, SPDX 2.3, 1,174 packages, uploaded with the ISO.
- Gate Menu in the live session, run 46591948194: plugin installed, plasmashell running, widget in the panel, 7 menus present, on BIOS and UEFI. QML rendering without errors is not yet verified.
- Local test suite on 2026-11-30: 624 passed, 1 skipped (Python 3.14). Coverage 92% on `gateos_manager`, `gateos_mcp` and `ultra_ai_mcp` at 624 tests. The CI gate (90) has not run in CI.
- CI run 46511309433 (commit `9210068`, first ISO with the Gate Menu plasmoid): all proofs passed. Live boot BIOS (83 s) and UEFI (88 s) reached `GATEOS-CI-OK`. Install proof BIOS (471 s) and UEFI (503 s), under TCG: six `GATEOS-INSTALL` markers, then the installed disk booted alone and reached `GATEOS-BOOT: systemd`, `GATEOS-BOOT: gateos-api` and `GATEOS-INSTALLED-OK`. Evidence: [job annotations](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46511309433/jobs).
- CI run 46515608649 (commit `7daa4d8`): all proofs passed again; its Gate Menu probe section was empty because the harness stopped at `GATEOS-CI-OK`. Commit `f033c81` adds the bounded wait.
- CI run 46437480171 (commit `23943d7`): ISO built from `iso/`; artifact `gate-os-0.0.6+ci.19-amd64.iso`, about 1.8 GiB, inside the 3.0 GiB budget; BIOS and UEFI boot proofs passed with six serial markers ending in `GATEOS-CI-OK`. Evidence: [job annotations](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46437480171/jobs).
- CI run 46300700094 (commit `c8a78c9`): first BIOS and UEFI boot proof.

### Not verified

- The Calamares GUI install (the install proof uses the scripted installer), Gate Menu rendering in plasmashell, the web simulator in a browser, real hardware, Secure Boot, a signed release, an image SBOM, the CI coverage gate.

---

## Tagged releases on the v1.x line (from the former docs/changelog.md)

Git tags 1.0.0-beta, 1.1.0, 1.2.0 and 1.3.0 exist. 1.3.0 has no entry here; its tag message reads 'Phase 12 complete - real hw profiles, schema v0.2.0, DDE integration'.

## [1.2.0] — 2026-03-06

### Added

- **Coverage Sprint**: test suite expanded from 228 to **308 tests** (87% → **95% coverage**)
- `test_container_manager_runtime.py` — 28 tests; `ContainerManager` coverage 50% → 99%
- `test_service_manager_runtime.py` — 25 tests; `ServiceManager` coverage 67% → 100%
- `test_cli_extended.py` — 35 tests; CLI coverage 73% → 96%
- `test_updater_extended.py` — 10 tests; Updater coverage 80% → 100%
- `@otlp_span("switch.pipeline")` decorator on `switch_environment()` in `orchestrator.py`
- `otlp_span()` context manager / decorator in `gateos_manager/telemetry/otlp.py`

### Changed

- Architecture diagrams updated with Mermaid C4, sequence, module boundary, and API flow diagrams
- `docs/architecture/overview.md` rewritten with real component descriptions
- `docs/roadmap/milestones.md` updated to reflect delivered milestones M1–M29

### Fixed

- Dry-run mode now correctly detected when `systemctl` is absent (WSL environments)
- OTLP batch export timeout configurable via `GATEOS_OTLP_TIMEOUT`

---

## [1.1.0] — 2025-12-15

### Added

- OTA update commands: `gateos check-update`, `gateos apply-update`
- `schedule_apply()` with systemd drop-in strategy and flag-file fallback
- Plugin system: entry-point discovery, `pre_switch`/`post_switch`/`shutdown` hooks
- WebSocket control API (`/ws` endpoint) with `SWITCH_ENV`, `STATUS_UPDATE`, `ERROR` messages
- Prometheus metrics registry: Counter, Gauge, Histogram
- Rate limiting on REST API (per-IP sliding window)
- `gateos plugins list` CLI command
- Mobile companion API documentation (`docs/mobile/companion-api.md`)

### Changed

- FastAPI server promoted from prototype to production-ready with bearer token auth
- Manifest YAML schema updated to `v1.0` (stable) — added `hooks` and `security_policy` sections

### Fixed

- Container rollback now correctly calls `stop` on containers started in the same switch
- Service manager `is_active()` now handles `systemctl` timeout gracefully

---

## [1.0.0] — 2025-09-01

### Added (initial release)

- Core environment switching pipeline: validate → pre-hooks → services → hardware → containers → post-hooks → telemetry
- YAML manifest support with JSON Schema validation
- Podman-first container runtime (Docker fallback)
- systemd service management (start/stop required/optional)
- Hardware profile: CPU governor, GPU power mode stub, NIC priority
- Ed25519 manifest signing: `gen-keypair`, `sign`, `verify`
- Capability allowlist security policy
- OTLP/HTTP JSON telemetry exporter
- FastAPI REST API: `GET /environments`, `GET /environment/{name}`, `POST /switch`
- CLI: `validate`, `list`, `switch`, `sign`, `verify`, `gen-keypair`, `api`
- Automatic rollback on switch failure
- AppArmor integration stubs (`apply_isolation()`)
- SBOM generation (Syft) and vulnerability scan (Grype) in CI
- MkDocs Material documentation site

---

## [0.1.0-beta] — 2025-07-01

### Added (beta)

- Project scaffolding: Python package, pyproject.toml, Makefile, pre-commit
- Initial manifest loader and schema stub
- Basic CLI skeleton
- CI/CD pipeline: pytest, ruff, flake8, coverage gate
- Architecture decision records (ADRs)
- Phase 0–3 milestones completed

---

---

## Pre-release line 0.0.x (from the former CHANGELOG.md)

Tags 0.0.3 and 0.0.4 exist. No tag exists for  .0.5 or  .0.6.

## [0.0.6] — 2026-03-05

### Added

- `tests/test_perf_switch_latency.py` — 4 benchmark tests (`@pytest.mark.benchmark`):
  1-container, 3-container, 10-container, and 10× repeated-switch stability runs.
  All complete well under the 3 s SLA in dry-run mode (typically < 50 ms).
- `pyproject.toml` `[tool.pytest.ini_options]` — registered `benchmark` marker to suppress
  `PytestUnknownMarkWarning`; added default `addopts = "--tb=short"`.

### Changed

- `gateos_manager/containers/manager.py` — production-grade improvements:
  - Module-level `_START_TIMEOUT` (default 30 s) and `_STOP_TIMEOUT` (default 15 s) constants,
    overridable via `GATEOS_CONTAINER_START_TIMEOUT` / `GATEOS_CONTAINER_STOP_TIMEOUT` env vars.
  - `_start_single()` now captures stderr, checks `returncode`, and emits `status=error`
    on non-zero exit instead of silently succeeding.
  - `subprocess.TimeoutExpired` handled separately with a `status=timeout` telemetry event.
  - Container labelling: `--label gateos.env=<manifest_name>` and
    `--label gateos.managed=true` added to every `podman run` call.
  - Top-level `manifest.mounts` applied to every container via `-v source:target[:ro]`.
  - Per-container `spec.mounts` extends top-level mounts using the same `-v` syntax.
  - `_stop_single()` uses `podman rm --force` (was plain `rm`) so cleanup always succeeds
    even when the container has already exited; stop timeout applied here too.
  - `_start_single()` signature extended with `manifest_name` and `top_mounts` keyword args;
    `start()` passes these through.
  - Clarified docstring: added manifest contract example with `mounts` field + timeout docs.
- `pyproject.toml` — version bumped `0.0.5 → 0.0.6`.

### Fixed

- `_stop_single()` could silently leave orphaned containers if `podman rm` hit a non-zero exit
  (e.g. container already removed). Now uses `--force` flag to guarantee cleanup.
- Unchecked `subprocess.run` return codes in `_start_single()` could mark a failed container
  launch as `running`. Fixed by checking `result.returncode`.

### Test Results

- **68 tests passing** (up from 64 in v0.0.5)
- New tests: +4 (performance benchmarks)

---

## [0.0.5] — 2026-03-05

### Added

- `TODO.md` — living task board with all work phases (Phase 0–9) and per-task status (✅/🔄/⏳/📋).
- `Makefile` — developer shortcuts: `make setup`, `make test`, `make test-cov`, `make lint`, `make lint-fix`, `make validate`, `make api`, `make token`, `make check`, `make clean`.
- `.gitignore` — covers Python pycache/eggs, venv, Node `package-lock.json`, Gate-OS runtime dirs, secrets.
- `gateos_manager/services/__init__.py` — `ServiceManager` class: start/stop systemd services from manifest `spec.services`, dry-run fallback when `systemctl` unavailable, required vs optional service distinction, `ServiceError` on critical failures, full telemetry events.
- `gateos_manager/profile/__init__.py` — `ProfileApplicator` class: applies CPU governor via sysfs, GPU mode stub, NIC priority stub, `restore_defaults()` for rollback; dry-run mode.
- `tests/test_service_manager.py` — 8 tests: dry-run start/stop, empty services, no-name skip, status, required failure raises, optional failure silent.
- `tests/test_profile_applicator.py` — 8 tests: CPU governor (valid/unknown), GPU stub, NIC stub, empty/absent performance key, all-settings, restore defaults.
- `tests/test_switch_orchestrator_enhanced.py` — 5 tests: SwitchContext defaults, correlation ID, perform_switch with services, missing manifest error.

### Changed

- `gateos_manager/switch/orchestrator.py` — full rewrite from stub to real pipeline: `SwitchContext` dataclass (tracks started containers/services/profile for rollback); activation steps (pre_switch → services → profile → containers → post_switch); `_rollback()` best-effort recovery; `ManifestValidationError` import removed (covered by base `Exception`).
- `pyproject.toml` — version bumped `0.0.4 → 0.0.5`; `httpx>=0.27.0` added to `[dev]` (required by FastAPI `TestClient`); description updated.
- `scripts/setup-dev-env.sh` — complete rewrite: fixed duplicated shebang/content, added apt auto-install fallback for Ubuntu, Python 3.10+ version validation, venv creation check, post-install test run for verification.
- `CONTRIBUTING.md` — `Getting Started` section replaced with full Ubuntu 24.04 prerequisites, `make` targets reference table.
- `docs/plan/project-plan.md` — Ubuntu 24.04 LTS base OS confirmed with rationale; 3-phase installable OS roadmap (Alpha May 2026, Beta Aug 2026, v1.0 Q4 2026); team adoption plan (Step 1–4); milestones M12–M17 added; risk register expanded.

### Fixed

- Missing `httpx` dependency caused `FastAPI TestClient` import failure in 3 test files (`test_api_server.py`, `test_auth.py`, `test_rate_limit.py`).
- `setup-dev-env.sh` had duplicated `#!/usr/bin/env bash` and conflicting logic.

### Test Results

- **64 tests passing** (up from 43 in v0.0.4)
- New tests: +21 (ServiceManager: 8, ProfileApplicator: 8, SwitchContext: 5)

## [0.0.4] - 2025-08-24

### Added (0.0.4)

- Telemetry batch size threshold test and stabilization of batching logic coverage.
- Multi-client rate limit isolation test.
- Additional negative security capability tests (multiple invalid caps mixed with valid).
- PyPI publish workflow using trusted publishing (OIDC) on tags `v*`.

### Changed (0.0.4)

- Control API now honors `x-client-id` header for per-client rate limiting
	(previously only query param / fallback caused bucket collision).
- Raised overall test count and coverage (43 passing tests) and stabilized telemetry batch size test timing.
- Version bumped to 0.0.4.

### Fixed (0.0.4)

- Rate limiting incorrectly aggregating different clients due to missing header extraction; now resolved.
- Flaky assertion in telemetry batch size test (timing variance) relaxed to acceptable range.

### Notes (0.0.4)

Quality hardening release prior to next feature expansion (isolation profiles &
API shutdown endpoint planned). Focus on correctness of rate limiting, telemetry
batching behavior, and publish pipeline readiness.

## [0.0.3] - 2025-08-24

### Added (0.0.3)

- Graceful telemetry batch flush on process exit.
- Integration test for successful container switch path.
- Release automation script.
- Schema version negotiation (manifest `schemaVersion` support, v1.0 packaged schema).
- Plugin entry point discovery (group `gateos.plugins`) with opt-out env var.
- Security policy unit tests (capability allowlist) & plugin discovery tests.
- Schema version negotiation tests (valid/missing/unsupported cases).

### Changed (0.0.3)

- Coverage threshold increased to 65%.
- Added manifest versioning & plugin discovery documentation.

### Notes (0.0.3)

Foundation hardening of extensibility (plugins) and governance around manifest evolution.

## [0.0.2] - 2025-08-24

### Added (Pre-release Enhancements)

- Expanded root README with comprehensive documentation index.
- CHANGELOG initialized.

### Notes

Documentation and scaffolding improvements ahead of first tag.

## [0.0.1] - 2025-08-24

### Added (Initial Release)

- Environment manifest loader & schema validation.
- Security capability allowlist enforcement.
- FastAPI Control API with token auth, rate limiting, correlation IDs, Pydantic models.
- Telemetry emitter (stdout/file + OTLP HTTP + optional batching) & structured JSON logging.
- Plugin registry with pre_switch, post_switch, shutdown hooks; sample plugin.
- ContainerManager with runtime detection (podman/docker) & dry-run mode, isolation stubs.
- Hot reload watcher (optional) for manifest directory.
- Tests for manifests, API, plugins, logging, containers, watch, failure shutdown hook.
- Documentation set (architecture, product, roadmap, security, contribution, UI/UX, API spec).

### Notes (Initial Release)

Early scaffold; API and module interfaces may change without deprecation.

---

[1.2.0]: https://github.com/Ultra-Cube/Gate-OS/compare/v1.1.0...v1.2.0
[1.1.0]: https://github.com/Ultra-Cube/Gate-OS/compare/v1.0.0...v1.1.0
[0.0.1]: https://github.com/Ultra-Cube/Gate-OS/releases/tag/v0.0.1
