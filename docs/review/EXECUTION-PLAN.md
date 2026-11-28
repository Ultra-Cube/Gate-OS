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

   ```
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

```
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
