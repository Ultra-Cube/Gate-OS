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

# Gate-OS Roadmap (plan of record)

This is the only plan of record. `TODO.md` points here; the older plans (`docs/archive/docs/roadmap/milestones.md`, `docs/archive/docs/plan/project-plan.md`, the former `TODO.md` phase table) are archived and not current.

Rules for this file:

- A box is ticked only when a reproducible artifact, test, or log is linked next to it.
- Targets are not achievements. Anything labeled "target" has no measurement behind it yet.
- Status lives in two places only: this file (what is planned) and [AUDIT.md](AUDIT.md) (what is true).

**Released 2026-11-30: v2.0.0-alpha.1** as a [GitHub pre-release](https://github.com/Ultra-Cube/Gate-OS/releases/tag/v2.0.0-alpha.1), from tag run 46928837135. That run repeated preflight, build, and the boot and install proofs on BIOS and UEFI before the release job ran. The ISO is 1,955,266,560 bytes, and its SHA-256 is `f3ce7beb5720bd5d9eae70666691eee8d72d19be84ed2bf3ed0aa1df32baf082`. Size risk: GitHub release assets must stay under 2 GiB, which leaves about 190 MB of headroom for the next release.

> **2026-11-30, runs 46591948194 / 46698422950:** all CI jobs green. The Gate Menu probe on BIOS and UEFI reports: installed, plasmashell running, in panel, 7 menus, **qml-errors 0**. Image SBOM produced (1,174 packages, SPDX 2.3). Not yet verified: how the menu looks and behaves when opened. See [GATE-MENU-EVIDENCE.md](GATE-MENU-EVIDENCE.md).

## Identifier scheme

| Identifier | Meaning | Defined in |
|---|---|---|
| Phase 0-6 | Steel Gate programme phases (this file, section "Programme phases") | this file |
| I0-I9 | ISO build breakdown (this file, section "ISO breakdown") | this file |
| ADR-nnnn | Architecture decisions | [decisions/](decisions/ADR-0001-ubuntu-wayland-installer.md) |
| Checkpoint n | Gate review log | [checkpoints/LOG.md](checkpoints/LOG.md) |

Version numbers come from git tags and `pyproject.toml`, never from documents. The single source is `pyproject.toml`; see [AUDIT.md](AUDIT.md#version).

## Evidence summary (2026-11-30)

Run annotations (the boot-proof evidence) are readable without a token at [https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46437480171/jobs](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46437480171/jobs); per-job annotations are at `/check-runs/<job id>/annotations` under the same API root.

| Item | Result | Evidence |
|---|---|---|
| Test suite | 673 passed, 1 skipped | `lint-and-validate` in CI, 2026-11-30 |
| Coverage | 93% on `gateos_manager` + `gateos_mcp` + `ultra_ai_mcp` at 673 tests; CI gate 90 passes on `main` | `lint-and-validate` in CI |
| ISO build from `iso/` live-build tree | Passed; artifact `gate-os-0.0.6+ci.19-amd64.iso`, about 1.8 GiB, inside the 3.0 GiB budget of ADR-0002 | [CI run 46437480171](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46437480171/jobs), commit `23943d7` |
| BIOS unattended boot proof | Passed, six serial markers in order ending in `GATEOS-CI-OK` | same run |
| UEFI unattended boot proof | Passed, same six markers. `iso/mkiso-hybrid.sh` re-masters the binary tree with a standalone GRUB. | same run; `iso/mkiso-hybrid.sh` |
| Wheel packaging | Fixed: the wheel previously contained no Python code. CI job `packaging` installs the built wheel and runs the entry point. | `.github/workflows/ci.yml` job `packaging`; `tests/test_packaging.py` |
| Scripted install proof | **Passing** on BIOS (471 s) and UEFI (503 s) under TCG: six install markers, then the installed disk booted alone to GATEOS-BOOT: systemd, GATEOS-BOOT: gateos-api, GATEOS-INSTALLED-OK. Passed again in run 46515608649 (commit 7daa4d8). | [CI run 46511309433](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46511309433/jobs), commit 9210068; [INSTALL-TEST.md](INSTALL-TEST.md) |
| Live boot with the Gate Menu plasmoid in the ISO | BIOS 83 s and UEFI 88 s, six markers ending GATEOS-CI-OK | same run |
| Install to disk through the Calamares GUI | Never run end to end. The install proof uses the scripted installer `auto-install.sh` (gated by `gateos.autoinstall=1`), not Calamares. | Config in `iso/config/includes.chroot/etc/calamares/` only |
| Gate Menu on the ISO | Packaged (`iso/stage-gate-menu.sh`, hook `0110-gate-menu.chroot`, Plasma 5.27 / Qt 5.15). **Rendering in plasmashell unverified.** Run 46515608649 had an empty probe section; commit `f033c81` adds a bounded 240 s wait, not yet seen in a run. Web simulator never rendered in a browser. | [ui-ux/gate-menu.md](ui-ux/gate-menu.md); [GATE-MENU-EVIDENCE.md](GATE-MENU-EVIDENCE.md) |
| Real hardware | Not verified | none |
| Container isolation defaults | Done in code with tests: no-new-privileges, `--cap-drop ALL`, read-only root with noexec tmpfs `/tmp`; manifests may use `capAdd` or `readOnlyRootfs: false` | `gateos_manager/security/isolation.py` |
| Version single source | Done: `pyproject.toml` (0.0.6) is the only source; `gateos_manager.__version__` reads package metadata | `gateos_manager/__init__.py`; `pyproject.toml` |
| Signed release, image SBOM | Not done | none |

Earlier evidence: CI run 46300700094 (commit `c8a78c9`) passed the first BIOS and UEFI boot proof.

## Next (2026-11-30)

1. Verify Gate Menu rendering: collect the `GATEOS-MENU:` probe lines from a run, then a screenshot ([GATE-MENU-EVIDENCE.md](GATE-MENU-EVIDENCE.md)).
2. Sign the manifests and digest-pin the images, then remove the two relaxations (`GATEOS_REQUIRE_MANIFEST_SIGNATURES=0`, `GATEOS_REQUIRE_DIGESTS=0`) from `iso/config/includes.chroot/usr/lib/systemd/system/gateos-api.service`.
3. Run the Calamares GUI path once in a VM, by hand or with an automated QMP screenshot.
4. Produce an image SBOM from `*.iso.packages`.
5. Create the signing key and cut the `v2.0.0-alpha.1` pre-release. This is a human decision.
6. Hardware matrix.
7. Secure Boot (shim plus a signed GRUB).

Closed since the previous list: install proof green, Gate Menu packaged into the ISO, isolation defaults, CI coverage gate raised to 90 (not yet run in CI), version strings unified.

## ISO breakdown (I0-I9)

I0, I1, I2, I3, I4, I7, I8 and I9 follow the usage in [ADR-0002](decisions/ADR-0002-i0-base-stack.md) and `docs/re/findings/`. I5 and I6 are not named in those sources; the assignments below are this roadmap's choice and may change by ADR.

| ID | Goal | Exit gate | Status |
|---|---|---|---|
| I0 | Base stack decisions: live-build, KDE Plasma (Wayland default, X11 fallback), Calamares, boot chain, 3.0 GiB size budget | ADR-0002 accepted; S3, S4, S10 findings complete | Findings complete. ADR-0002 still says "Proposed"; acceptance recorded nowhere. |
| I1 | Live ISO builds from `iso/` and boots unattended on BIOS and UEFI | CI build green, size within budget, six serial markers in order | **Done for the CI proof** (runs 46300700094, [46437480171](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46437480171/jobs) and [46511309433](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46511309433/jobs)). Screenshot needles not yet added. |
| I2 | Installer: Calamares with `gateos-branding`, module sequence from S4, post-install hook, unattended install test | Install to a virtual disk, reboot, session reaches `GATEOS-CI-OK` | Scripted install proof **passes** on BIOS and UEFI (run [46511309433](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46511309433/jobs); [INSTALL-TEST.md](INSTALL-TEST.md)). Calamares config, branding and `gateos-post-install` exist in `iso/`; the Calamares GUI path has never run. |
| I3 | Shell: Gate Menu and environment sidebar (Plasma look-and-feel and plasmoid), one switch with rollback | Sidebar visible in live session, forced-failure rollback demonstrated | Plasmoid packaged into the ISO (Plasma 5.27 / Qt 5.15); rendering unverified. Sidebar visibility and forced-failure rollback not demonstrated ([ui-ux/gate-menu.md](ui-ux/gate-menu.md), [ADR-0003](decisions/ADR-0003-gate-menu-shell.md), Proposed). Plan: [review/GATE-MENU-PLAN.md](review/GATE-MENU-PLAN.md). |
| I4 | Android layer (Waydroid) for Everyday | Launcher test in QEMU or on hardware | Study only: `docs/re/findings/s7-waydroid.md`. |
| I5 | Gaming environment (Proton, GPU profile) | Environment starts and stops under the switch pipeline on the ISO | Manifest exists (`examples/environments/gaming.yaml`); GPU mode is a stub. |
| I6 | Development and Design environments | Same gate as I5 | Manifests exist for both; images are mutable tags. |
| I7 | Media (Kodi) and Business (Odoo) environments | Same gate as I5, plus Odoo health check | Studies only. No Media manifest, no Business manifest. |
| I8 | Optional AI-native layer (Ultra AI contract) | Offline mock contract end to end | Offline mock and schemas exist; nothing on the ISO. |
| I9 | Release: signed ISO, `SHA256SUMS`, ISO SBOM, release notes, hardware matrix | Signature verifies from a published key; SBOM attached; at least one real-hardware boot logged | Not started. Key creation is a human step. |

## Programme phases

### Phase 0 - Audit and ground truth

- [x] Build shared AI workspace and protocol.
- [x] Measure baseline (394 tests at the time; 673 passed, 1 skipped on 2026-11-30).
- [x] Produce claims-vs-reality audit ([AUDIT.md](AUDIT.md)).
- [x] Start third-party license register ([LICENSES-AND-THIRD-PARTY.md](LICENSES-AND-THIRD-PARTY.md)).
- [x] Prioritize security, release, ISO, docs, and UI backlog.
- [x] Checkpoint 0 backlog sign-off (see [checkpoints/LOG.md](checkpoints/LOG.md); the report itself says approval was pending).

### Phase 1 - Installable Gate-OS alpha (I0-I2, I9 parts)

Owner: distro-release-engineer. Reviewers: linux-systems-engineer, QA, security, license.

- [x] ADR: Ubuntu LTS, kernel flavor, Wayland session, desktop shell, installer ([ADR-0001](decisions/ADR-0001-ubuntu-wayland-installer.md), [ADR-0002](decisions/ADR-0002-i0-base-stack.md)).
- [x] ISO builds from the `iso/` live-build tree in CI (I1). Evidence: [run 46300700094](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46300700094).
- [x] ISO size measured and within the 3.0 GiB budget: 1.79 GiB. Same run.
- [x] BIOS unattended boot proof green, six markers ending in `GATEOS-CI-OK`. Same run; repeated in [run 46437480171](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46437480171/jobs).
- [x] UEFI unattended boot proof green. Same runs. `iso/mkiso-hybrid.sh` provides the UEFI entry; Secure Boot is not supported.
- [x] `docs/INSTALL.md` and `docs/BUILDING.md`.
- [ ] Reproducible base image with pinned package inputs. Package manifest is recorded per build; archive snapshot pinning is not done.
- [ ] Gate-OS service, environment registry seed, and Everyday environment on the image.
- [ ] Environment sidebar and minimal switch flow with rollback on the image (I3). Plasmoid is packaged; rendering is unverified.
- [ ] Calamares installer with safe post-install hooks (I2). Config, branding and `gateos-post-install` are written; the Calamares GUI path has never run.
- [x] QEMU install-and-reboot test (scripted installer). Evidence: [run 46511309433](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46511309433/jobs), BIOS 471 s and UEFI 503 s; harness scripts/qemu-install-test.sh; [INSTALL-TEST.md](INSTALL-TEST.md). Does not cover the Calamares GUI.
- [ ] Checksum, ISO SBOM, signature, and license gate for the image.
- [ ] Checkpoint 1: `v2.0.0-alpha.1` candidate only after the unticked items above have evidence.

### Phase 2 - Identity and documentation

- [x] Honest README rewrite and attribution block.
- [x] One roadmap, one changelog, one task board; superseded plans archived (2026-11-29).
- [x] MkDocs nav only lists files that exist.
- [x] License matrix started and linked from the README.
- [ ] Metadata, issue and PR templates, governance and support docs, repository topics.
- [ ] Remove or correct stale claims in files outside this stream's ownership (see "Open documentation debt" in [AUDIT.md](AUDIT.md)).
- [ ] Checkpoint 2: `mkdocs build --strict` on a runner with MkDocs installed.

### Phase 3 - Integration specification

- [x] `docs/architecture/INTEGRATION.md` layered model and failure modes.
- [x] Manifest v2 target fields documented.
- [x] Switch pipeline timing targets labeled as targets.
- [x] Upstream matrix and per-environment shell strategy documented.
- [x] Resource isolation and controlled data bridge documented.
- [ ] Schema implementation and security review before claiming integration complete.
- [ ] Checkpoint 3.

### Phase 4 - Concept UI and Gate Menu

- [x] Design token source and CSS mockup output.
- [ ] Light, dark and high-contrast, LTR and RTL mockups for desktop, sidebar and the seven environments.
- [ ] AI surfaces, installer, first-run, and failure/rollback states.
- [x] Gate Menu minimum subset packaged into the ISO (I3). Evidence: `iso/stage-gate-menu.sh`, `iso/config/hooks/0110-gate-menu.chroot`; ISO built in [run 46511309433](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46511309433/jobs). Rendering unverified.
- [x] CI workflow for Playwright-rendered gallery added; rendered evidence not yet retained.
- [ ] Checkpoint 4.

### Phase 5 - Optional AI-native layer (I8)

- [x] UI-spec and connector schemas.
- [x] Native pre-approved renderer and preview, accept and revert flow.
- [x] Local policy gate and audit log. Generated web-app sandbox remains future work.
- [x] Offline mock contract and end-to-end demo.
- [ ] Test coverage for `gateos_mcp` and `ultra_ai_mcp` (0% when [review/CODE-REVIEW.md](review/CODE-REVIEW.md) was written; both packages are in the 92% measured at 624 tests, per-package figures not recorded).
- [ ] Checkpoint 5.

### Phase 6 - Hardening and release (I9)

Ticks below record what is done in code with tests, as of 2026-11-30 ([AUDIT.md](AUDIT.md) has the evidence paths). Nothing here is verified on a running Gate-OS system beyond the boot proof. The earlier review verdicts are in [review/CODE-REVIEW.md](review/CODE-REVIEW.md) section 3.

- [x] API authentication fails closed with no credential; constant-time token compare. Evidence: `gateos_manager/api/auth.py` (`verify_token`, `secrets.compare_digest`), `gateos_manager/security/posture.py`, `tests/test_auth.py`, `tests/test_security_c2_api.py`.
- [x] OIDC: algorithm pinned to configuration (default RS256), audience required, accept path tested. Evidence: `gateos_manager/api/auth.py` (`allowed_algorithms`).
- [x] Read endpoints `/environments`, `/environments/{name}` and `/metrics` require auth. Evidence: `gateos_manager/api/server.py`.
- [x] Plugin signatures verified against the host key directory over `RECORD`; the probe no longer interpolates entry-point text. Evidence: `gateos_manager/plugins/registry.py`, `tests/test_plugin_entrypoint_discovery.py`.
- [x] Container resource limits (`--memory`, `--cpus`, `--pids-limit`) from manifests. Evidence: `gateos_manager/containers/manager.py`.
- [x] OTA verification follows the posture; the drop-in targets `gateos-api.service`. Evidence: `gateos_manager/updater.py`, `tests/test_update_integrity.py`.
- [x] `switch_environment` enforces manifest signatures and digest pins by posture. Evidence: `gateos_manager/switch/orchestrator.py`, `tests/test_security_c2_switch.py`.
- [ ] Digest pins and manifest signatures on the live image: relaxed. `gateos-api.service` sets `GATEOS_REQUIRE_MANIFEST_SIGNATURES=0` and `GATEOS_REQUIRE_DIGESTS=0` because no shipped manifest is signed and example images are placeholders.
- [x] Container isolation defaults: no-new-privileges, `--cap-drop ALL`, read-only root with noexec tmpfs `/tmp`; `capAdd` and `readOnlyRootfs: false` in manifests opt back out. Evidence: `gateos_manager/security/isolation.py` and its tests.
- [ ] WebSocket auth: uses the same `verify_token`; not separately hardened.
- [ ] OTA rollback: none.
- [x] Coverage target at least 90%, measured and published as a CI artifact (93%, `coverage-xml` artifact). Gate raised to 90 and widened to `gateos_mcp` and `ultra_ai_mcp`; 92% measured locally on 624 tests; the gate has not run in CI (`ci.yml` triggers only on `main` and pull requests).
- [x] CI dependency audit, SBOM and vulnerability evidence artifacts for the Python code, gated PyPI test/audit workflow.
- [x] Operational `make docs`, `make iso`, `make qemu-boot` targets. Check `make iso` against `docs/BUILDING.md` before relying on it.
- [ ] Signed ISO, image SBOM, release notes, upgrade notes (I9).
- [ ] Hardware compatibility matrix with at least one real-hardware boot.
- [ ] Secure Boot support (requires a signed boot chain; the GRUB binary on the ISO is unsigned).
- [ ] Checkpoint 6: beta release only after security and license approval.

## Working gates

Every task uses a dedicated branch and conventional commit. Existing tests run before and after. New network, dependency, privilege, container, bundled binary, or license surface requires security and license review. The Orchestrator updates this file and appends to [checkpoints/LOG.md](checkpoints/LOG.md). No phase is complete from documentation alone.
