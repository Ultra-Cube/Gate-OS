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

# Gate-OS Audit

**Last updated:** 2026-11-30. **Branch:** `feat/iso-first-boot`.
**Original audit:** Phase 0, 2026-11-01. This revision folds in the security work and CI runs 46437480171 (commit `23943d7`), 46511309433 (commit `9210068`) and 46515608649 (commit `7daa4d8`). Review reports are under [review/](review/EXECUTION-PLAN.md).

This file states what is true. Plans live in [ROADMAP.md](ROADMAP.md). Every row below names an evidence path. A row without evidence would be removed. "Done in code" means implemented with unit tests; none of it is verified on a running Gate-OS system beyond the boot proof.

## Executive finding

Gate-OS is a Python environment-manager prototype with a growing test suite, plus a live-build ISO that builds in CI and boots unattended on BIOS and UEFI. It is pre-alpha. There is no signed release, no real-hardware boot, and no image SBOM. A scripted install to a virtual disk and a boot from that disk pass in CI on BIOS and UEFI, but the Calamares GUI path has never run. The security controls enforce by default in code (`gateos_manager/security/posture.py`) and containers are confined by default (`gateos_manager/security/isolation.py`), but the live image relaxes two controls, no shipped manifest is signed, and no example image is pinned.

## Measured baseline

| Metric | Value | Date | Evidence |
|---|---|---|---|
| Tests | 673 passed, 1 skipped | 2026-11-30 | `lint-and-validate` in CI (PR #14, #16) and local `pytest -q` |
| Local tests, earlier | 592 passed, 1 skipped (2026-11-30, earlier run); 431 passed, 1 skipped (2026-11-29); 403 collected, 401 passed, 2 failed (review round) | 2026-11 | [review/CODE-REVIEW.md](review/CODE-REVIEW.md) section 1.1 |
| Coverage | 93% on `gateos_manager` + `gateos_mcp` + `ultra_ai_mcp` at 673 tests; the CI gate is 90 and passes | 2026-11-30 | reported by the orchestrator; per-package figures not recorded |
| CI coverage gate | 90, covering `gateos_manager`, `gateos_mcp` and `ultra_ai_mcp`. **Has not run in CI**: `ci.yml` triggers only on `main` and on pull requests. | 2026-11-30 | `.github/workflows/ci.yml` |
| ISO build | Passed from the `iso/` live-build tree; artifact `gate-os-0.0.6+ci.19-amd64.iso` | CI run 46437480171, commit `23943d7` | [run jobs](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46437480171/jobs) |
| ISO size | About 1.8 GiB, inside the 3.0 GiB budget | same run | same run, [ADR-0002](decisions/ADR-0002-i0-base-stack.md) |
| BIOS unattended boot | Passed; six serial markers in order, ending `GATEOS-CI-OK` | same run | same run, `scripts/qemu-boot-test.sh` |
| UEFI unattended boot | Passed; same six markers | same run | same run, `iso/mkiso-hybrid.sh` |
| Earlier CI evidence | ISO about 1.79 GiB; BIOS 89 s; UEFI passed | CI run 46300700094, commit `c8a78c9` | [run](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46300700094) |
| Wheel contents | Fixed. The wheel previously held no Python code; CI job `packaging` now installs the built wheel and runs the entry point. | 2026-11-30 | `.github/workflows/ci.yml` job `packaging`; `tests/test_packaging.py` |
| Scripted install proof | **Passing.** BIOS 471 s and UEFI 503 s under TCG: six install markers (start, partitioned, unpacked, bootloader, post-install, done), then the installed disk booted alone to `GATEOS-BOOT: systemd`, `GATEOS-BOOT: gateos-api`, `GATEOS-INSTALLED-OK`. Passed again in runs 46515608649 and 46698422950. | CI run 46511309433, commit `9210068` | [run jobs](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46511309433/jobs); CI job "Install proof"; [INSTALL-TEST.md](INSTALL-TEST.md) |
| Live boot with the Gate Menu plasmoid in the ISO | BIOS 83 s, UEFI 88 s, six markers ending `GATEOS-CI-OK` | same run | same run |
| Install to disk via Calamares GUI | Never run end to end. Config exists. The install proof uses the scripted installer `auto-install.sh` (gated by `gateos.autoinstall=1`). | none | `iso/config/includes.chroot/etc/calamares/`, `/usr/local/bin/gateos-post-install` |
| Gate Menu in the image | Packaged (Plasma 5.27 / Qt 5.15). **Rendering in plasmashell unverified**: run 46515608649 had an empty probe section; commit `f033c81` adds a 240 s wait, not yet seen in a run. Web simulator never rendered in a browser. | none for rendering | `iso/stage-gate-menu.sh`; `iso/config/hooks/0110-gate-menu.chroot`; [GATE-MENU-EVIDENCE.md](GATE-MENU-EVIDENCE.md); [ui-ux/gate-menu.md](ui-ux/gate-menu.md) |
| Real hardware | Not verified | none | none |
| Secure Boot | Not supported (unsigned GRUB) | none | `iso/mkiso-hybrid.sh` |
| Signed release, image SBOM | Not done | none | none |

## Claims versus evidence

| Claim (where it appeared) | Reality today | Evidence |
|---|---|---|
| "Installable ISO" (old README) | A live ISO builds and boots in QEMU. The scripted installer installs it to a virtual disk and the installed system boots (BIOS and UEFI). The Calamares GUI path has never run, so a user-facing installer is not claimed. | CI run [46511309433](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46511309433/jobs); [INSTALL-TEST.md](INSTALL-TEST.md); `iso/config/includes.chroot/etc/calamares/` |
| "Ubuntu 24.04 LTS ISO builder: shipped" via `gateos_manager/packaging/` (old README) | The shipped build path is `iso/build.sh`. `gateos_manager/packaging/` has no production caller. | [review/CODE-REVIEW.md](review/CODE-REVIEW.md) section 2.1; [BUILDING.md](BUILDING.md) |
| "UEFI boot is expected to fail until I2" (old BUILDING.md) | Corrected. UEFI boots in CI through `iso/mkiso-hybrid.sh`. Secure Boot is not supported. | CI runs 46300700094, 46437480171; [BUILDING.md](BUILDING.md) |
| 403 / 431 tests passing (old README) | 673 passed, 1 skipped on 2026-11-30. | local run |
| 94% coverage (Phase 0 audit) | 93% measured at 673 tests, enforced in CI at 90% across `gateos_manager`, `gateos_mcp`, `ultra_ai_mcp`. | orchestrator measurement |
| Coverage badge (old README) | `coverage.svg` and `coverage.xml` do not exist. Badge removed. | [review/DOCS-REVIEW.md](review/DOCS-REVIEW.md) section 3.6 |
| 95% coverage gate (several docs) | The CI gate is 90 (raised from 70) and has not yet run in CI. | `.github/workflows/ci.yml` |
| "pip install gives the manager" | Was false: the wheel contained no Python code. Fixed and tested in CI. | `.github/workflows/ci.yml` job `packaging` |
| Production-ready security | Not claimed. See the security table below. | this file |
| AppArmor/seccomp enforced | Container confinement is on by default in code: no-new-privileges, `--cap-drop ALL`, read-only root with a noexec tmpfs `/tmp`; manifests opt back out with `capAdd` and `readOnlyRootfs: false`. Memory, CPU and PID limits are attached from manifests. Not verified on a running system. Host AppArmor profile loading not re-checked. | `gateos_manager/security/isolation.py`, `gateos_manager/containers/manager.py` |
| Signed manifests protect switching | `switch_environment` requires signatures by posture. No shipped manifest is signed, so the live image sets `GATEOS_REQUIRE_MANIFEST_SIGNATURES=0`. `perform_switch()` is a test helper and does not call these checks. No key provisioning. | `gateos_manager/switch/orchestrator.py`; `iso/config/includes.chroot/usr/lib/systemd/system/gateos-api.service` |
| Digest-pinned supply chain | `switch_environment` requires digests by posture. All 11 `image:` lines in the 7 example manifests are unpinned (10 use `:latest`, one uses `:1.0.0`, none uses a digest) and some are placeholders, so the live image sets `GATEOS_REQUIRE_DIGESTS=0`. | `gateos_manager/manifest/loader.py`; `examples/environments/*.yaml`; same service file |
| OTA updates verified | SHA-256 and Ed25519 verification follow the posture. Drop-in targets `gateos-api.service`. No rollback exists. | `gateos_manager/updater.py`; `tests/test_update_integrity.py` |
| Plugin signatures | Signatures are verified against the host key directory over the distribution `RECORD`. The probe no longer interpolates entry-point text. Hooks still run in-process. | `gateos_manager/plugins/registry.py`; `tests/test_plugin_entrypoint_discovery.py` |
| API is authenticated | Fails closed when no credential is configured; constant-time token compare; `/environments`, `/environments/{name}` and `/metrics` require auth. `GATEOS_SECURITY_ENFORCE=0` relaxes this. | `gateos_manager/api/auth.py`, `gateos_manager/api/server.py`, `gateos_manager/security/posture.py` |
| WebSocket `/ws/status` is authenticated | Uses the same `verify_token` / `verify_oidc_token` as the HTTP API. A token is still accepted in the query string. | `gateos_manager/api/websocket.py` |
| Seven environments | All 7 manifests exist in `examples/environments/` (business, design, dev, everyday, gaming, media, security), each with `spec.menu.ref`. Images are placeholders or mutable tags; none is signed. 5 AppArmor profiles exist (design, dev, gaming, media, security). | `examples/environments/`, `profiles/apparmor/` |
| Gate Menu | Specified, scaffolded and packaged into the ISO (rendering unverified): `schemas/menu.schema.json`, `schemas/menu-overrides.schema.json`, `menus/<7 envs>/menu.json`, `shell/gate-menu/` QML skeleton, `web/gate-menu/` simulator, 17 icons in `assets/icons`. 91 schema tests and 11 simulator tests pass. [ADR-0003](decisions/ADR-0003-gate-menu-shell.md) is Proposed. | [ui-ux/gate-menu.md](ui-ux/gate-menu.md); `tests/test_menu_schema.py`; `tests/test_web_simulator.py` |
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
| Container isolation flags | Closed | `gateos_manager/security/isolation.py`: no-new-privileges, `--cap-drop ALL`, read-only root with noexec tmpfs `/tmp` by default; `capAdd` and `readOnlyRootfs: false` in manifests. Resource limits (`--memory`, `--cpus`, `--pids-limit`) in `gateos_manager/containers/manager.py`. Done in code with tests; not verified on a running system. |
| OTA integrity | Partially fixed | Verification follows the posture and targets `gateos-api.service`; `tests/test_update_integrity.py`. No rollback. |
| Plugin verification | Closed for signatures and probe | `gateos_manager/plugins/registry.py`. Hooks still run in-process. |
| Shell injection | Closed as far as reviewed | No `shell=True` at review time; the plugin probe no longer interpolates entry-point text. |
| Committed secrets | Clean at review time | Nine-pattern scan found nothing; not re-run. |
| Secure Boot | Open | GRUB is unsigned. |

Missing dependency declarations: `cryptography` is imported directly but only arrives through `python-jose[cryptography]`; PyGObject has no extra. See [review/CODE-REVIEW.md](review/CODE-REVIEW.md) section 4. Not re-checked in this revision.

## Version

Closed 2026-11-30. `pyproject.toml` (0.0.6) is the only version source. `gateos_manager.__version__` is read from package metadata. A committed `gateos_manager.egg-info` that reported 0.0.0 was removed and is now gitignored. The ISO file name takes its version from `pyproject.toml` (`gate-os-0.0.6+ci.19-amd64.iso`).

Still open for the owner: git tags reach `v1.3.0`, so `0.0.x` moves backwards under SemVer. Candidate: `v2.0.0-alpha.1`, once Checkpoint 1 passes. Documents do not state a version; see [CHANGELOG.md](https://github.com/Ultra-Cube/Gate-OS/blob/main/CHANGELOG.md).

## Closed items (2026-11-30)

| Item | Evidence |
|---|---|
| Scripted install proof | CI run [46511309433](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46511309433/jobs) (BIOS 471 s, UEFI 503 s); `scripts/qemu-install-test.sh`, `iso/config/includes.chroot/usr/lib/gateos/auto-install.sh`; [INSTALL-TEST.md](INSTALL-TEST.md) |
| `gateos-auto-install.service` enabled in the image | `iso/config/hooks/0100-gateos-manager.chroot` |
| Gate Menu packaged into the ISO | `iso/stage-gate-menu.sh`; `iso/config/hooks/0110-gate-menu.chroot` |
| Container isolation defaults | `gateos_manager/security/isolation.py` |
| Version single source | `pyproject.toml`; `gateos_manager/__init__.py` |
| CI coverage gate raised from 70 to 90 and widened (gate not yet run in CI) | `.github/workflows/ci.yml` |

## Documentation debt outside this stream's files

Found in [review/DOCS-REVIEW.md](review/DOCS-REVIEW.md) and not changed here because other streams or owners hold these files.

| File | Problem |
|---|---|
| `docs/BUILDING.md` | Corrected in this revision (UEFI passes; install proof passes). |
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

1. Verify Gate Menu rendering: probe lines, then a screenshot.
2. Sign the shipped manifests and pin the example images, then remove the two relaxations in `iso/config/includes.chroot/usr/lib/systemd/system/gateos-api.service`.
3. Run the Calamares GUI path once in a VM.
4. Produce an image SBOM from `*.iso.packages`.
5. Create the signing key and cut `v2.0.0-alpha.1` (human decision).
6. Hardware matrix with at least one real-hardware boot.
7. Secure Boot (shim plus a signed GRUB).
8. Move the WebSocket token out of the query string; keep one auth path.
9. Make `ci.yml` run on this branch so the 90% gate runs before merge.

Other open items: `LICENSE` text versus `GPL-3.0-or-later`; Arabic strings not reviewed by a native speaker.

## Conclusion

Suitable for continued engineering. Not suitable for any release claim. The next evidence the project needs is Gate Menu rendering in a live session, then the Calamares GUI path.

## Findings from the first full CI run (PR #14, 2026-11-30)

The `ci.yml` steps after Ruff had never run on `main`. Running them found:

| Finding | Severity | Resolution | Evidence |
|---|---|---|---|
| python-jose 3.5.0 (PYSEC-2026-4298) and ecdsa (PYSEC-2026-1325) | High | Replaced by PyJWT; OIDC tested end to end | `gateos_manager/api/auth.py`, `tests/test_oidc_end_to_end.py` |
| `gh-action-pypi-publish@release/v1` resolved to a version with GHSA-5xjx-3w67-w9x9 | Critical | Pinned to the v1.14.3 commit | `.github/workflows/publish.yml` |
| Grype v0.79.0 rejected its own database, so the scan never ran | Medium | Syft v1.57.2, Grype v0.122.1 | `.github/workflows/ci.yml` |
| `.gitignore` rule `env/` dropped a Plasma session file from every CI ISO | Medium | Negation rule | `.gitignore` |
| CI step committed coverage badges into branches | Low | Removed | `.github/workflows/ci.yml` |
