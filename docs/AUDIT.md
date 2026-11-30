# Gate-OS Audit

**Last updated:** 2026-11-30. **Branch:** `feat/iso-first-boot`.
**Original audit:** Phase 0, 2026-11-01. This revision folds in the security work and the second CI run (46437480171, commit `23943d7`). Review reports are under [review/](review/EXECUTION-PLAN.md).

This file states what is true. Plans live in [ROADMAP.md](ROADMAP.md). Every row below names an evidence path. A row without evidence would be removed. "Done in code" means implemented with unit tests; none of it is verified on a running Gate-OS system beyond the boot proof.

## Executive finding

Gate-OS is a Python environment-manager prototype with a growing test suite, plus a live-build ISO that builds in CI and boots unattended on BIOS and UEFI. It is pre-alpha. There is no signed release, no installation to disk that has passed a test, no real-hardware boot, and no ISO SBOM. The security controls are now enforcing by default in code (`gateos_manager/security/posture.py`), but the live image relaxes two of them, no shipped manifest is signed, no example image is pinned, and container isolation flags are still not attached by default.

## Measured baseline

| Metric | Value | Date | Evidence |
|---|---|---|---|
| Local tests | 592 passed, 1 skipped (Python 3.14) | 2026-11-30 | local `pytest -q` run reported by the orchestrator |
| Local tests, earlier | 431 passed, 1 skipped (2026-11-29); 403 collected, 401 passed, 2 failed (review round) | 2026-11 | [review/CODE-REVIEW.md](review/CODE-REVIEW.md) section 1.1 |
| Coverage | 92% on `gateos_manager` + `gateos_mcp` + `ultra_ai_mcp`, measured at 476 tests; not re-measured at 592 | 2026-11 | reported by the orchestrator; per-package figures not recorded |
| CI coverage gate | 70% | read 2026-11-30 | `.github/workflows/ci.yml` (`--cov-fail-under=70`), `.github/workflows/publish.yml` |
| ISO build | Passed from the `iso/` live-build tree; artifact `gate-os-0.0.6+ci.19-amd64.iso` | CI run 46437480171, commit `23943d7` | [run jobs](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46437480171/jobs) |
| ISO size | About 1.8 GiB, inside the 3.0 GiB budget | same run | same run, [ADR-0002](decisions/ADR-0002-i0-base-stack.md) |
| BIOS unattended boot | Passed; six serial markers in order, ending `GATEOS-CI-OK` | same run | same run, `scripts/qemu-boot-test.sh` |
| UEFI unattended boot | Passed; same six markers | same run | same run, `iso/mkiso-hybrid.sh` |
| Earlier CI evidence | ISO about 1.79 GiB; BIOS 89 s; UEFI passed | CI run 46300700094, commit `c8a78c9` | [run](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46300700094) |
| Wheel contents | Fixed. The wheel previously held no Python code; CI job `packaging` now installs the built wheel and runs the entry point. | 2026-11-30 | `.github/workflows/ci.yml` job `packaging`; `tests/test_packaging.py` |
| Scripted install proof | **In progress, not yet passing.** Run 46437480171 reached kernel extraction, then QEMU exited at start (exit 3). | same run | CI job "Install proof" in `.github/workflows/build-iso.yml`; [INSTALL-TEST.md](INSTALL-TEST.md) |
| Install to disk via Calamares GUI | Never run end to end. Config exists. | none | `iso/config/includes.chroot/etc/calamares/`, `/usr/local/bin/gateos-post-install` |
| Gate Menu in the image | Not packaged. QML never parsed or run; web simulator never rendered in a browser. | none | [ui-ux/gate-menu.md](ui-ux/gate-menu.md) |
| Real hardware | Not verified | none | none |
| Secure Boot | Not supported (unsigned GRUB) | none | `iso/mkiso-hybrid.sh` |
| Signed release, ISO SBOM | Not done | none | none |

## Claims versus evidence

| Claim (where it appeared) | Reality today | Evidence |
|---|---|---|
| "Installable ISO" (old README) | A live ISO builds and boots in QEMU. A Calamares config and a scripted install test exist, but no install has passed any test. Not yet installable as a claim. | CI run 46437480171; [INSTALL-TEST.md](INSTALL-TEST.md); `iso/config/includes.chroot/etc/calamares/` |
| "Ubuntu 24.04 LTS ISO builder: shipped" via `gateos_manager/packaging/` (old README) | The shipped build path is `iso/build.sh`. `gateos_manager/packaging/` has no production caller. | [review/CODE-REVIEW.md](review/CODE-REVIEW.md) section 2.1; [BUILDING.md](BUILDING.md) |
| "UEFI boot is expected to fail until I2" (old BUILDING.md) | Corrected. UEFI boots in CI through `iso/mkiso-hybrid.sh`. Secure Boot is not supported. | CI runs 46300700094, 46437480171; [BUILDING.md](BUILDING.md) |
| 403 / 431 tests passing (old README) | 592 passed, 1 skipped on 2026-11-30. | local run |
| 94% coverage (Phase 0 audit) | 92% measured at 476 tests across `gateos_manager`, `gateos_mcp`, `ultra_ai_mcp`. | orchestrator measurement |
| Coverage badge (old README) | `coverage.svg` and `coverage.xml` do not exist. Badge removed. | [review/DOCS-REVIEW.md](review/DOCS-REVIEW.md) section 3.6 |
| 95% coverage gate (several docs) | CI enforces 70%. | `.github/workflows/ci.yml` |
| "pip install gives the manager" | Was false: the wheel contained no Python code. Fixed and tested in CI. | `.github/workflows/ci.yml` job `packaging` |
| Production-ready security | Not claimed. See the security table below. | this file |
| AppArmor/seccomp enforced | Not by default. `isolation_args()` returns no flags unless `GATEOS_SECURITY_ENFORCE=1` (the posture default is enforcing, but this function still reads the variable directly), and `cap-drop ALL` and read-only root are not attached by default. Memory, CPU and PID limits are attached from manifests. Host profile loading not wired. | `gateos_manager/security/isolation.py`, `gateos_manager/containers/manager.py` |
| Signed manifests protect switching | `switch_environment` requires signatures by posture. No shipped manifest is signed, so the live image sets `GATEOS_REQUIRE_MANIFEST_SIGNATURES=0`. `perform_switch()` is a test helper and does not call these checks. No key provisioning. | `gateos_manager/switch/orchestrator.py`; `iso/config/includes.chroot/usr/lib/systemd/system/gateos-api.service` |
| Digest-pinned supply chain | `switch_environment` requires digests by posture. All 11 `image:` lines in the 7 example manifests are unpinned (10 use `:latest`, one uses `:1.0.0`, none uses a digest) and some are placeholders, so the live image sets `GATEOS_REQUIRE_DIGESTS=0`. | `gateos_manager/manifest/loader.py`; `examples/environments/*.yaml`; same service file |
| OTA updates verified | SHA-256 and Ed25519 verification follow the posture. Drop-in targets `gateos-api.service`. No rollback exists. | `gateos_manager/updater.py`; `tests/test_update_integrity.py` |
| Plugin signatures | Signatures are verified against the host key directory over the distribution `RECORD`. The probe no longer interpolates entry-point text. Hooks still run in-process. | `gateos_manager/plugins/registry.py`; `tests/test_plugin_entrypoint_discovery.py` |
| API is authenticated | Fails closed when no credential is configured; constant-time token compare; `/environments`, `/environments/{name}` and `/metrics` require auth. `GATEOS_SECURITY_ENFORCE=0` relaxes this. | `gateos_manager/api/auth.py`, `gateos_manager/api/server.py`, `gateos_manager/security/posture.py` |
| WebSocket `/ws/status` is authenticated | Uses the same `verify_token` / `verify_oidc_token` as the HTTP API. A token is still accepted in the query string. | `gateos_manager/api/websocket.py` |
| Seven environments | All 7 manifests exist in `examples/environments/` (business, design, dev, everyday, gaming, media, security), each with `spec.menu.ref`. Images are placeholders or mutable tags; none is signed. 5 AppArmor profiles exist (design, dev, gaming, media, security). | `examples/environments/`, `profiles/apparmor/` |
| Gate Menu | Specified and scaffolded: `schemas/menu.schema.json`, `schemas/menu-overrides.schema.json`, `menus/<7 envs>/menu.json`, `shell/gate-menu/` QML skeleton, `web/gate-menu/` simulator, 17 icons in `assets/icons`. 91 schema tests and 11 simulator tests pass. Not in the ISO. [ADR-0003](decisions/ADR-0003-gate-menu-shell.md) is Proposed. | [ui-ux/gate-menu.md](ui-ux/gate-menu.md); `tests/test_menu_schema.py`; `tests/test_web_simulator.py` |
| Mobile companion | WebSocket API exists. No `mobile/` client directory exists. | [review/DOCS-REVIEW.md](review/DOCS-REVIEW.md) section 6.3 |
| Service unit `gateos-manager.service` (old README) | Only `gateos-api.service` exists. The OTA drop-in now targets it. | `data/systemd/gateos-api.service`; `gateos_manager/updater.py` |
| Switch latency under 3 s | Only a dry-run measurement exists (tens of milliseconds). That is not real-hardware latency. | `tests/test_perf_switch_latency.py` |
| Test suite is clean (lint) | 44 Ruff errors in `gateos_manager`, 117 in `tests` at review time; not re-run. | [review/CODE-REVIEW.md](review/CODE-REVIEW.md) section 1 |
| Branches need integration | 11 of 12 remote branches are fully merged into `main`. Only `gh-pages` diverges. | [review/BRANCH-REVIEW.md](review/BRANCH-REVIEW.md) |

## Security findings

Verdicts as of 2026-11-30. "Closed" means done in code with tests, not verified on a running system. The earlier verdicts are in [review/CODE-REVIEW.md](review/CODE-REVIEW.md) section 3.

| Area | Verdict | Evidence and remaining gap |
|---|---|---|
| Security posture | Closed | `gateos_manager/security/posture.py`: unset means enforcing; only an explicit `0/false/no/off` relaxes it, and each relaxation is logged once. |
| API auth, fail-closed | Closed | `gateos_manager/api/auth.py` `verify_token`; `tests/test_auth.py`, `tests/test_security_c2_api.py`. |
| Token compare | Closed | `secrets.compare_digest` in `gateos_manager/api/auth.py`. Rotation persistence and rate-limit key not re-checked in this revision. |
| JWT/OIDC | Closed | Algorithm pinned to config (`GATEOS_OIDC_ALGORITHMS`, default RS256), audience required; `tests/test_phase13_api_security.py`. |
| Read endpoints | Closed | `/environments`, `/environments/{name}`, `/metrics` use `require_auth` in `gateos_manager/api/server.py`. |
| WebSocket auth | Partially fixed | Same `verify_token`; token still accepted in the query string (`gateos_manager/api/websocket.py`); no separate hardening. |
| Manifest signature on switch | Partially fixed | Enforced by posture in `switch_environment`. Relaxed on the live image; no shipped manifest is signed; `perform_switch()` is a test helper without these checks. |
| Image digest pinning | Partially fixed | Enforced by posture in `switch_environment`. Relaxed on the live image; example images not pinned. |
| Container isolation flags | Still open | `gateos_manager/security/isolation.py` still keys on `GATEOS_SECURITY_ENFORCE=1`; no `cap-drop ALL`, no read-only root by default. Resource limits (`--memory`, `--cpus`, `--pids-limit`) are closed (`gateos_manager/containers/manager.py`). |
| OTA integrity | Partially fixed | Verification follows the posture and targets `gateos-api.service`; `tests/test_update_integrity.py`. No rollback. |
| Plugin verification | Closed for signatures and probe | `gateos_manager/plugins/registry.py`. Hooks still run in-process. |
| Shell injection | Closed as far as reviewed | No `shell=True` at review time; the plugin probe no longer interpolates entry-point text. |
| Committed secrets | Clean at review time | Nine-pattern scan found nothing; not re-run. |
| Secure Boot | Open | GRUB is unsigned. |

Missing dependency declarations: `cryptography` is imported directly but only arrives through `python-jose[cryptography]`; PyGObject has no extra. See [review/CODE-REVIEW.md](review/CODE-REVIEW.md) section 4. Not re-checked in this revision.
## Version discrepancy

Two version strings remain in the tracked code, and git tags disagree with both. Checked 2026-11-30.

| Source | Value |
|---|---|
| `pyproject.toml` line 7 | `0.0.6` |
| `gateos_manager/__init__.py:3` | `1.0.0-beta` |
| `gateos_manager/api/server.py:60` | `_GATEOS_VERSION`, imported from `gateos_manager.__version__` (so the API reports `1.0.0-beta`) |
| `gateos_manager/updater.py` | uses `gateos_manager.__version__` for version comparison and the User-Agent |
| git tags | `v0.0.3`, `v0.0.4`, `v1.0.0-beta`, `v1.1.0`, `v1.2.0`, `v1.3.0` (from [review/DOCS-REVIEW.md](review/DOCS-REVIEW.md) section 3.1; not re-listed) |

Fixed since the earlier revision: the API no longer hard-codes `0.0.3`; the OTA drop-in targets `gateos-api.service` (`gateos_manager/updater.py`, `tests/test_updater_extended.py`). The ISO file name takes its version from `pyproject.toml` (`gate-os-0.0.6+ci.19-amd64.iso`), so the image name and the API disagree.

Still to do (code owner; this stream does not edit code):

1. Decide the version. Tags already reach `v1.3.0`, so a `0.0.x` value moves backwards under SemVer. Candidate: the roadmap's `v2.0.0-alpha.1`, once Checkpoint 1 passes.
2. Make `pyproject.toml` the single source and have `gateos_manager/__init__.py` read it (for example `importlib.metadata.version("gateos-manager")` with a fallback constant).
3. Do not state a version in documents; link to [CHANGELOG.md](../CHANGELOG.md).
## Documentation debt outside this stream's files

Found in [review/DOCS-REVIEW.md](review/DOCS-REVIEW.md) and not changed here because other streams or owners hold these files.

| File | Problem |
|---|---|
| `docs/BUILDING.md` | Corrected in this revision (UEFI passes; install proof section added). |
| `docs/index.md` | Badges and status table state 198 tests and v1.0.0-beta. |
| `docs/README.md` | Draft from 2025-08-23, duplicates `docs/index.md`. |
| `docs/contributing.md`, `docs/release-checklist.md`, `docs/plan/requirements.md`, `docs/product/features.md`, `docs/business/vision-mission.md`, `docs/architecture/supply-chain.md`, `docs/architecture/overview.md` | State 95% coverage or older test counts. |
| `docs/ui-ux/gate-menu.md`, ADR-0002, `docs/re/findings/s1*.md`, `s2*.md` | Reuse `M11`/`M13` identifiers that mean different things elsewhere. |
| `docs/re/decisions/0001-builder-backend.md` | Collides with ADR-0001 numbering. |
| `docs/roadmap/0.0.5-plan.md`, `docs/release/v1.0.0-beta.md`, `docs/mobile/companion-api.md`, `project-template/` | Stale or generic; candidates for archive. |
| `docs/installation/guide.md` | Replaced by a pointer to [INSTALL.md](INSTALL.md). |

## License and dependency evidence

Runtime dependencies are PyYAML, jsonschema and python-jose. FastAPI, Uvicorn, Pydantic and watchdog are extras. The repository license is GPL-3.0-or-later. The third-party register is [LICENSES-AND-THIRD-PARTY.md](LICENSES-AND-THIRD-PARTY.md). Container images, ISO packages, fonts, icons, proprietary clients and Android/GApps components still need classification before any distribution.

## Prioritized backlog

1. Get the scripted install proof green (QEMU exits at start, exit 3, in run 46437480171).
2. Package the Gate Menu plasmoid into the ISO and add a screenshot check.
3. Isolation defaults: `cap-drop ALL`, read-only root, and read the posture instead of `GATEOS_SECURITY_ENFORCE=1` in `isolation.py`.
4. Sign the shipped manifests and pin the example images, then remove the two relaxations in `gateos-api.service`.
5. Move the WebSocket token out of the query string; keep one auth path.
6. Raise the CI coverage gate to the measured value; re-measure at 592 tests.
7. Unify version strings.
8. Produce `SHA256SUMS`, an ISO SBOM and a signature; log one real-hardware boot (I9). Key creation is a human step.
## Conclusion

Suitable for continued engineering. Not suitable for any release claim. The next evidence the project needs is a passing scripted install-and-reboot in CI, then the Calamares GUI path.
