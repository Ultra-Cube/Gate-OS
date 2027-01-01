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

# Checkpoint I3: installable ISO (scripted install proof passes), Gate Menu packaged

**Date:** 2026-11-30. **Branch:** `feat/iso-first-boot`. **Status:** pending maintainer approval. This report records evidence. It is not an approval.

Plan of record: [../ROADMAP.md](../ROADMAP.md). Verified state: [../AUDIT.md](../AUDIT.md). Previous checkpoint: [CHECKPOINT-I1](CHECKPOINT-I1.md).

"Installable" here means the scripted installer (`auto-install.sh`) installed the ISO to a blank virtual disk and the installed system booted. It does not mean the Calamares GUI path works. That path has never run.

## What was done

- The scripted install proof passes on BIOS and UEFI in CI, on the first ISO that contains the Gate Menu plasmoid.
- Containers are confined by default: `no-new-privileges`, `--cap-drop ALL`, read-only root with a `noexec` tmpfs on `/tmp`. Manifests can add named capabilities back with `capAdd`, or keep a writable root with `readOnlyRootfs: false`. Code: `gateos_manager/security/isolation.py`. Done with tests.
- Version has one source: `pyproject.toml` (0.0.6). `gateos_manager.__version__` is read from package metadata. A committed `gateos_manager.egg-info` that reported 0.0.0 was removed and is now gitignored.
- The CI coverage gate was raised from 70 to 90 and widened to `gateos_mcp` and `ultra_ai_mcp`. Measured locally: 92% on 624 tests.
- The Gate Menu is packaged into the ISO by `iso/stage-gate-menu.sh` and the hook `iso/config/hooks/0110-gate-menu.chroot`. The plasmoid was converted to Plasma 5.27 and Qt 5.15, the versions noble ships. A one-time autostart seeds it into the panel (`iso/config/includes.chroot/usr/share/gateos/gate-menu-seed.sh`).
- A non-gating probe (`iso/config/includes.chroot/usr/lib/gateos/gate-menu-probe.sh` plus `gateos-gate-menu-relay.service`) reports `GATEOS-MENU:` lines on the serial console. See [../GATE-MENU-EVIDENCE.md](../GATE-MENU-EVIDENCE.md).
- The build hook `iso/config/hooks/0100-gateos-manager.chroot` enables `gateos-auto-install.service`.
- Commit `f033c81` adds a bounded 240 s wait after a passing boot proof so the harness can collect the probe lines (`linger_for_menu` in `scripts/qemu-boot-test.sh`).

## Evidence

Annotations are readable without a token at `https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/<id>/jobs`, then `/check-runs/<job id>/annotations` under the same API root.

### Run 46511309433, commit `9210068`: all proofs passed

[Run jobs](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46511309433/jobs). First ISO that contains the Gate Menu plasmoid.

| Proof | Firmware | Duration | Result |
|---|---|---|---|
| Live boot | BIOS | 83 s | Six markers in order, ending `GATEOS-CI-OK` |
| Live boot | UEFI | 88 s | Six markers in order, ending `GATEOS-CI-OK` |
| Install proof (TCG) | BIOS | 471 s | Passed |
| Install proof (TCG) | UEFI | 503 s | Passed |

Install proof markers, both firmwares:

| Phase | Markers, in order |
|---|---|
| Install | `GATEOS-INSTALL: start`, `partitioned`, `unpacked`, `bootloader`, `post-install`, `done` |
| Boot from the installed disk alone (no ISO, no `-kernel`) | `GATEOS-BOOT: systemd`, `GATEOS-BOOT: gateos-api`, `GATEOS-INSTALLED-OK` |

### Run 46515608649, commit `7daa4d8`: all proofs passed again

[Run jobs](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46515608649/jobs). The Gate Menu probe section of its summary was empty: the harness stopped at `GATEOS-CI-OK` before the probe could report. Commit `f033c81` adds the bounded wait. No run with that commit is recorded here.

### Local

| Claim | Evidence |
|---|---|
| 624 passed, 1 skipped | local `pytest`, reported 2026-11-30 |
| 92% coverage on `gateos_manager` + `gateos_mcp` + `ultra_ai_mcp` at 624 tests | local measurement, reported 2026-11-30 |

The CI coverage gate (90) has not run in CI. `.github/workflows/ci.yml` triggers only on `main` and on pull requests.

## What changed in the plan

- I2: the scripted install proof is done (passing in run 46511309433). The Calamares GUI path is still open.
- I3: the plasmoid is in the ISO. Rendering in plasmashell is unverified.
- Container isolation defaults, version single source and the coverage gate left the "Next" list.
- New order of work is in the "Next" list of [../ROADMAP.md](../ROADMAP.md).

## Not verified

- **Calamares GUI install.** The proof uses the scripted installer `auto-install.sh`, gated by `gateos.autoinstall=1`. It does not load Calamares, its modules, its branding or its partitioning.
- **Gate Menu rendering.** Whether the plasmoid renders or loads in plasmashell is unverified. No `GATEOS-MENU:` line has been collected from a run, and no screenshot exists.
- The 90% coverage gate in CI.
- Real hardware, Secure Boot, a signed release, an image SBOM.

## Still open

Manifests unsigned and images not digest-pinned (the two relaxations remain in `iso/config/includes.chroot/usr/lib/systemd/system/gateos-api.service`); no signing key or release; no SBOM of the image; no hardware matrix; no Secure Boot; Arabic strings not reviewed by a native speaker; `LICENSE` text versus `GPL-3.0-or-later`.

## Decisions needed from the maintainer

1. **Signing key ownership.** Who creates and holds the release key and the manifest signing key, and where. Needed for the `v2.0.0-alpha.1` pre-release.
2. **Pre-release.** Whether to cut `v2.0.0-alpha.1` given that the Calamares GUI path and Gate Menu rendering are unverified.
3. **License text.** `LICENSE` begins "Gate-OS Core License" while `pyproject.toml` declares `GPL-3.0-or-later`. Decide which governs.
4. **Arabic strings.** Native-speaker review before the Gate Menu ships.
5. **ADR-0003.** Accept or amend the Gate Menu shell decision (Proposed).
6. **CI trigger.** Whether `ci.yml` should also run on `feat/**` branches so the coverage gate runs before merge to `main`.

## Addendum — run 46591948194 (commit f033c81)

All six jobs passed: preflight, build, live boot BIOS and UEFI, install proof
BIOS and UEFI. The Gate Menu probe reported `installed yes`, `plasmashell
running`, `in-panel yes` and `menus 7` on both firmwares. See
[GATE-MENU-EVIDENCE.md](../GATE-MENU-EVIDENCE.md)
for what this does and does not prove. In short, it shows the widget is in the
panel. It does not show that the QML renders without errors.

## Addendum — runs 46691730716 and 46698422950

- A new QML error check found a real load failure, `MenuTile.qml: Cannot
  override FINAL property`. It was fixed in commit de7dcc9, and run
  46698422950 reports `qml-errors 0` on BIOS and UEFI.
- The image SBOM is now produced: 1,174 packages in SPDX 2.3, uploaded with
  the ISO as `*.iso.spdx.json`. Licences are recorded as NOASSERTION, because
  the package manifest does not carry them.
- Details: [GATE-MENU-EVIDENCE.md](../GATE-MENU-EVIDENCE.md).

## Release — v2.0.0-alpha.1

- PR #14 merged into `main` (`89e9df3`) with all 22 checks green.
- Tag `v2.0.0-alpha.1` built, proven again (boot and install, BIOS and UEFI), and published as a [pre-release](https://github.com/Ultra-Cube/Gate-OS/releases/tag/v2.0.0-alpha.1) by run 46928837135.
- Assets: the ISO (1,955,266,560 bytes), `SHA256SUMS`, `.sha256`, the SPDX SBOM and the package list. Not GPG-signed.
- Branch cleanup: 17 remote branches deleted; only `main` and `gh-pages` remain. Superseded Dependabot PRs #9 to #13 were closed. See [BRANCH-CLEANUP.md](../review/BRANCH-CLEANUP.md).
