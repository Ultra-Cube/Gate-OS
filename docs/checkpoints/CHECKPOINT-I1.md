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

# Checkpoint I1: live ISO boots, security defaults enforce, install proof pending

**Date:** 2026-11-30. **Branch:** `feat/iso-first-boot`. **Status:** pending maintainer approval. This report records evidence. It is not an approval.

Plan of record: [../ROADMAP.md](../ROADMAP.md). Verified state: [../AUDIT.md](../AUDIT.md).

## What was done

- ISO built from the `iso/` live-build tree in CI and booted unattended on BIOS and UEFI.
- `iso/mkiso-hybrid.sh` re-masters the binary tree with a standalone GRUB to add UEFI. Secure Boot is not supported.
- Calamares configuration, branding and `gateos-post-install` written under `iso/`. Never run end to end.
- Scripted install proof written (`scripts/qemu-install-test.sh`, `scripts/ci/run-install-test.sh`, `iso/config/includes.chroot/usr/lib/gateos/auto-install.sh`, CI job "Install proof"). In progress, not yet passing.
- Security controls made enforcing by default through `gateos_manager/security/posture.py` (see the Security section of [../AUDIT.md](../AUDIT.md)).
- Packaging bug fixed: the wheel contained no Python code. CI job `packaging` now installs the wheel and runs the entry point.
- Gate Menu groundwork: schemas, seven `menus/<env>/menu.json`, seven environment manifests, ADR-0003 (Proposed), QML skeleton, web simulator, 17 icons. Not in the ISO.

## Evidence

| Claim | Evidence |
|---|---|
| ISO builds from `iso/`; artifact `gate-os-0.0.6+ci.19-amd64.iso`, about 1.8 GiB, budget 3.0 GiB | [CI run 46437480171](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46437480171/jobs), commit `23943d7` |
| BIOS and UEFI unattended boot, six serial markers ending `GATEOS-CI-OK` | same run; annotations are readable without a token at `/check-runs/<job id>/annotations` under the same API root |
| First BIOS and UEFI proof | [CI run 46300700094](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46300700094), commit `c8a78c9` |
| Install proof not passing | Same run 46437480171, job "Install proof": kernel extraction reached, QEMU exited at start (exit 3). Diagnosis in progress. |
| Tests | 592 passed, 1 skipped, local, Python 3.14, 2026-11-30 |
| Coverage | 92% on `gateos_manager` + `gateos_mcp` + `ultra_ai_mcp` at 476 tests; CI gate still 70% |
| Gate Menu tests | 91 schema tests and 11 simulator tests (`tests/test_menu_schema.py`, `tests/test_web_simulator.py`) |

## What changed in the plan

- I1 is done for the CI proof, with screenshot needles still to add.
- I2 moved from "not started" to "config written, scripted proof failing". The GUI path still has no test.
- The security items that were "off by default" are now enforcing in code. Two are relaxed on the image (`GATEOS_REQUIRE_MANIFEST_SIGNATURES=0`, `GATEOS_REQUIRE_DIGESTS=0` in `iso/config/includes.chroot/usr/lib/systemd/system/gateos-api.service`). Removing them depends on signed manifests and pinned images.
- Container isolation defaults moved up the list: `cap-drop ALL` and a read-only root are not attached by default.
- The next order of work is in the "Next (2026-11-30)" list of [../ROADMAP.md](../ROADMAP.md).

## Not verified

Installation to disk (scripted or Calamares GUI), real hardware, Secure Boot, a signed release, an ISO SBOM, the Gate Menu QML in Plasma, the web simulator in a browser. No claim above covers these.

## Decisions needed from the maintainer

1. **Signing key ownership.** Who creates and holds the release signing key and the manifest signing key, and where it is stored. Key creation is a human step; no job exists.
2. **License text.** `LICENSE` begins "Gate-OS Core License" and `pyproject.toml` declares `GPL-3.0-or-later`. These disagree. Decide which governs and make both match before any distribution.
3. **Arabic strings.** The Arabic Gate Menu strings (``menus/*/menu.json``, ``shell/gate-menu/plasmoid/io.gateos.menu/contents/ui/gatemenu/L10n.js``, ``web/gate-menu/app.js``) need review by a native speaker before they ship. Calamares strings were not checked for Arabic.
4. **Version.** Choose one version and one source of truth (`pyproject.toml` says 0.0.6, `gateos_manager/__init__.py` says `1.0.0-beta`, tags reach `v1.3.0`).
5. **ADR-0003.** Accept or amend the Gate Menu shell decision (currently Proposed).
