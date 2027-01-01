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

# Gate-OS Execution Plan — Multi-Agent Work Division

**Owner:** Orchestrator · **Branch:** `feat/iso-first-boot` · **Objective:** a Gate-OS ISO that boots
unattended in CI (BIOS + UEFI), installs via Calamares, and shows the environment sidebar.

This document is the single source of truth for who does what. It supersedes the task ordering in
`TODO.md` and the per-phase checkboxes in `docs/ROADMAP.md` until the first ISO boots green in CI.

---

## 1. Ground truth established by the review round

Evidence lives in `docs/review/`. Every number below came from a command that was actually run.

| Area | Finding | Source |
|---|---|---|
| Branches | 11 of 12 remote branches are fully merged into `main`; zero unique commits anywhere. Only `gh-pages` diverges (orphan history, 42 commits stale). **No integration work is needed.** | `BRANCH-REVIEW.md` |
| Docs | Six competing phase schemes, four conflicting version numbers in code, six different test-count claims, a permanently broken coverage badge, 14 broken links. | `DOCS-REVIEW.md` |
| ISO | The committed `iso/` tree **cannot build**: `auto/config` is not executable so `lb config` never runs; the binary hook writes the boot menu to the wrong directory; `timeout 0` makes unattended boot impossible; CI still builds the retired v1 repack. | `ISO-READINESS.md` |
| Code | Measured: 403 tests, 401 pass, 2 fail, 92% coverage. No shell injection, no committed secrets, signing is sound. But every Phase 6 security control is **inert by default** and `perform_switch()` bypasses all of them. | `CODE-REVIEW.md` |
| Gate Menu | Only prose exists. Recommendation: Plasma plasmoid in QML with view logic in a Plasma-free module. Minimum ISO subset is 21 tasks. | `GATE-MENU-PLAN.md` |

### Local environment constraint

Docker Desktop fails to start and `wsl.exe` hangs on this machine, so **no Linux image can be built
locally**. The build and boot evidence loop runs entirely on GitHub Actions `ubuntu-24.04` runners.
The repository is public, so run conclusions are readable through the unauthenticated Actions API —
that is the feedback channel for the build-fix iteration.

---

## 2. Work division

Five streams, disjoint file ownership so they can run concurrently without conflicts. No stream
performs git operations; the Orchestrator commits, pushes, and integrates.

| Stream | Role | Owns (exclusive write access) | Must not touch |
|---|---|---|---|
| **A — ISO core** | distro-release-engineer | `iso/**` | `scripts/**`, `Makefile`, `.github/**` |
| **B — CI & boot proof** | qa-test-engineer + release | `scripts/qemu-boot-test.sh`, `.github/workflows/**`, `Makefile`, `docs/BUILDING.md`, `docs/INSTALL.md` | `iso/**`, `gateos_manager/**` |
| **C — Code & security** | backend-python-engineer + security-engineer | `gateos_manager/**`, `tests/**` (except `tests/test_menu_schema.py`), `pyproject.toml`, `setup.cfg` | `.github/**`, `iso/**`, `examples/**`, `docs/**` |
| **D — Documentation truth** | docs-devrel-seo | `README.md`, `TODO.md`, `CHANGELOG.md`, `docs/ROADMAP.md`, `docs/AUDIT.md`, `docs/index.md`, `mkdocs.yml`, `docs/archive/**`, `docs/checkpoints/LOG.md` | `docs/review/**`, `docs/decisions/**`, `docs/BUILDING.md`, `docs/INSTALL.md`, code |
| **E — Gate Menu** | desktop-ui-engineer + ux-visual-designer | `schemas/menu*.json`, `menus/**`, `shell/gate-menu/**`, `tests/test_menu_schema.py`, `docs/decisions/ADR-0003-*`, `examples/**` | `iso/**`, `gateos_manager/**`, `.github/**` |

### A ↔ B interface contract (frozen before work starts)

Both streams are written against this contract so they integrate without a negotiation round.

1. **Entry point.** `sudo bash iso/build.sh --output dist/iso` produces exactly one `*.iso` plus a
   matching `*.iso.sha256` in `dist/iso/`. `iso/build.sh --dry-run` validates configuration and
   exits 0 without building. `iso/build.sh --check-only` runs the lint/preflight checks only.
2. **Artifact name.** `gate-os-<version>-amd64.iso`, version from `pyproject.toml` or
   `$GATEOS_VERSION`.
3. **Serial console.** Kernel cmdline includes `console=ttyS0,115200`. The live session emits these
   markers to the serial console, in this order, one per line:

   ```text
   GATEOS-BOOT: kernel
   GATEOS-BOOT: live-fs
   GATEOS-BOOT: systemd
   GATEOS-BOOT: session
   GATEOS-BOOT: gateos-api
   GATEOS-CI-OK
   ```

   Stream A ships `gateos-ci-marker.service` that emits them; Stream B asserts them in order and
   maps each missing marker to a distinct non-zero exit code.
4. **Boot menu.** Default entry is labelled `live`, menu timeout is 5 seconds, and a `live-serial`
   entry exists for unattended CI boots.
5. **Failure surface.** `iso/build.sh` exits non-zero on any missing kernel, missing initrd, or
   empty boot menu — the build must not produce an unbootable ISO silently.

---

## 3. Execution order

Streams A and B gate the objective; C, D and E run alongside and do not block the boot.

```text
Round 1 (parallel)   A1-A5 ISO config repair   B1-B3 QEMU harness + workflow
                     C1-C6 code & security     D1-D5 docs consolidation
                     E1-E4 menu schema + ADR
Round 2 (serial)     Orchestrator: commit, push, trigger CI, read run conclusion
Round 3 (loop)       Fix → push → re-run until the BIOS job reaches GATEOS-CI-OK
Round 4              UEFI job green
Round 5              Calamares installer tree + install-and-reboot test
Round 6              Gate Menu minimum subset packaged into the ISO
Round 7              SHA256SUMS, SBOM, signature, release notes
```

The build-fix loop in Round 3 is the expensive part: each iteration costs a full CI image build.
Streams A and B therefore front-load static validation (`lb config` dry runs, `shellcheck`,
`bash -n`, and a config linter) so that avoidable failures are caught before a runner starts.

---

## 4. Definition of done for the objective

- [ ] CI job builds an ISO from the `iso/` live-build tree, not `scripts/build-iso.sh`.
- [ ] Squashfs size is measured and reported against the 3.0 GiB budget from ADR-0002.
- [ ] BIOS boot reaches `GATEOS-CI-OK` with no keystroke.
- [ ] UEFI boot reaches `GATEOS-CI-OK` with no keystroke.
- [ ] Calamares installs to a virtual disk and the installed system reboots to a session.
- [ ] Environment sidebar is visible in the live session and one switch succeeds with rollback on
      forced failure.
- [ ] `SHA256SUMS`, SBOM and release notes are produced as CI artifacts.
- [ ] No claim in any public document lacks a linked artifact.

Signing-key creation and secret provisioning stay human-only steps and are the single approval the
Orchestrator will ask for at the release gate.

---

## 5. Progress (2026-11-30)

Sections 1 to 4 above are the plan as written on 2026-11-29 and are not edited. This section records what happened since. Evidence: [CI run 46437480171](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46437480171/jobs), commit `23943d7`; report [../checkpoints/CHECKPOINT-I1.md](../checkpoints/CHECKPOINT-I1.md).

| Stream | State |
|---|---|
| A, ISO core | Done for the live boot. The `iso/` tree builds in CI. `iso/mkiso-hybrid.sh` adds UEFI. Calamares config, branding and `gateos-post-install` written, never run end to end. |
| B, CI and boot proof | BIOS and UEFI boot proofs pass. The scripted install proof (`scripts/qemu-install-test.sh`, `scripts/ci/run-install-test.sh`, CI job "Install proof") exists and is not yet passing: QEMU exited at start (exit 3) after kernel extraction. A `packaging` job now installs the built wheel and runs the entry point. |
| C, Code and security | Posture module (`gateos_manager/security/posture.py`) makes controls enforcing by default. Done with tests: fail-closed API auth, constant-time compare, pinned OIDC algorithm and required audience, auth on read endpoints, plugin signature verification, container resource limits, posture-driven OTA and switch checks. Open: isolation defaults, signed manifests, pinned images, WebSocket query-string token, version strings. The wheel previously contained no Python code; fixed. |
| D, Documentation | Roadmap, audit, changelog, task board, install and building guides updated to this state. |
| E, Gate Menu | Schemas, seven `menus/<env>/menu.json`, seven manifests, ADR-0003 (Proposed), QML skeleton, web simulator, 17 icons, 91 schema tests and 11 simulator tests. QML never parsed or run; simulator never rendered in a browser; not in the ISO. |

### Definition of done (section 4), as of 2026-11-30

- [x] CI builds an ISO from the `iso/` live-build tree.
- [x] Squashfs size reported against the 3.0 GiB budget (artifact about 1.8 GiB).
- [x] BIOS boot reaches `GATEOS-CI-OK` with no keystroke.
- [x] UEFI boot reaches `GATEOS-CI-OK` with no keystroke.
- [ ] Calamares installs to a virtual disk and the installed system reboots. Scripted proof passes (see section 6); the Calamares GUI path has never run.
- [ ] Environment sidebar visible in the live session; switch with rollback.
- [ ] `SHA256SUMS`, SBOM and release notes as CI artifacts.
- [ ] No claim in any public document lacks a linked artifact. Maintained by the documentation stream; open until the items above close.

The "Next" list is in [../ROADMAP.md](../ROADMAP.md).

## 6. Progress (2026-11-30, installable ISO)

Evidence: [CI run 46511309433](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46511309433/jobs) (commit `9210068`) and [CI run 46515608649](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46515608649/jobs) (commit `7daa4d8`); report [../checkpoints/CHECKPOINT-I3.md](../checkpoints/CHECKPOINT-I3.md).

| Stream | State |
|---|---|
| A, ISO core | The build hook enables `gateos-auto-install.service`. The Gate Menu is packaged by `iso/stage-gate-menu.sh` and hook `0110-gate-menu.chroot` (Plasma 5.27 / Qt 5.15). |
| B, CI and boot proof | All proofs passed in run 46511309433: live boot BIOS 83 s and UEFI 88 s; install proof BIOS 471 s and UEFI 503 s (install, then boot from the installed disk alone to `GATEOS-INSTALLED-OK`). Passed again in run 46515608649. The install proof uses the scripted installer; the Calamares GUI has never run. The 90% coverage gate has not run in CI because `ci.yml` triggers only on `main` and pull requests. |
| C, Code and security | Done with tests: container confinement by default (`gateos_manager/security/isolation.py`), version single source (`pyproject.toml`). Coverage 92% on 624 tests (local); 624 passed, 1 skipped. Open: signed manifests, pinned images, WebSocket query-string token. |
| D, Documentation | Roadmap, audit, changelog, task board, install and building guides, install-test and checkpoint I3 updated. |
| E, Gate Menu | Packaged into the ISO with a non-gating probe. Rendering in plasmashell unverified; run 46515608649 had an empty probe section and commit `f033c81` adds a bounded 240 s wait. |

Updated Definition of done items: the scripted install-and-reboot is done; Calamares GUI, sidebar visibility and switch with rollback, `SHA256SUMS`/SBOM/release notes remain open.
