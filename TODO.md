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

# Gate-OS task board

- [x] v2.0.0-alpha.1 published as a pre-release, with the ISO, SHA256SUMS and SBOM ([release](https://github.com/Ultra-Cube/Gate-OS/releases/tag/v2.0.0-alpha.1)).

The plan of record is [docs/ROADMAP.md](docs/ROADMAP.md). Verified state is in [docs/AUDIT.md](docs/AUDIT.md). This file only lists what to work on next. It carries no version numbers, test counts, or phase tables.

Branch: `feat/iso-first-boot`

## Current sprint (2026-11-30)

- [x] Gate Menu probe lines collected: in panel, 7 menus, qml-errors 0 (run 46698422950).
- [ ] Verify the Gate Menu visually: a screendump with the menu open ([evidence](docs/GATE-MENU-EVIDENCE.md), [plan](docs/review/GATE-MENU-PLAN.md), [ADR-0003](docs/decisions/ADR-0003-gate-menu-shell.md)).
- [ ] Sign the shipped manifests and pin the example images, then remove `GATEOS_REQUIRE_MANIFEST_SIGNATURES=0` and `GATEOS_REQUIRE_DIGESTS=0` from `gateos-api.service`.
- [ ] Run the Calamares GUI path once in a VM, by hand or with an automated QMP screenshot.
- [x] Image SBOM produced from `*.iso.packages` (SPDX 2.3, 1,174 packages; licences NOASSERTION).
- [ ] Signing key and `v2.0.0-alpha.1` pre-release (human decision).
- [ ] Hardware matrix.
- [ ] Secure Boot (shim plus a signed GRUB).

## Needs a human decision

- [ ] Signing key ownership and creation, then the first release.
- [ ] `LICENSE` text ("Gate-OS Core License") versus `GPL-3.0-or-later` in `pyproject.toml`.
- [ ] Native-speaker review of the Arabic Gate Menu strings.
- [ ] Accept or amend ADR-0003 (Proposed).

Also open: Arabic strings reviewed by a native speaker; whether `ci.yml` should run on this branch (the 90% coverage gate has not run in CI). Details: [docs/checkpoints/CHECKPOINT-I3.md](docs/checkpoints/CHECKPOINT-I3.md) and [docs/checkpoints/CHECKPOINT-I1.md](docs/checkpoints/CHECKPOINT-I1.md).

## Next

- [ ] Move the WebSocket token out of the query string.
- [ ] Pin the Ubuntu archive snapshot for reproducible builds.
- [ ] `SHA256SUMS` and signature for the ISO.

## Done recently

- [x] ISO builds from `iso/` in CI and boots unattended on BIOS and UEFI (CI runs 46300700094, 46437480171 and [46511309433](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46511309433/jobs)).
- [x] Scripted install proof passes on BIOS and UEFI: install, then boot from the disk alone ([run 46511309433](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46511309433/jobs); [docs/INSTALL-TEST.md](docs/INSTALL-TEST.md)). Calamares GUI not covered.
- [x] Gate Menu plasmoid packaged into the ISO (rendering unverified).
- [x] Container isolation defaults (`cap-drop ALL`, read-only root, no-new-privileges).
- [x] Version single source (`pyproject.toml`); CI coverage gate raised to 90 and widened (not yet run in CI).
- [x] Wheel packaging fixed; CI job `packaging` installs the wheel and runs the entry point.
- [x] Security controls enforce by default in code (`gateos_manager/security/posture.py`): fail-closed auth, OIDC pinning, authenticated read endpoints, plugin signatures, resource limits.
- [x] Gate Menu schemas, menus, seven environment manifests, QML skeleton and web simulator (not in the ISO).
- [x] Documentation consolidated to one roadmap, one changelog, one task board.

## Priority labels

Use `PRI-0` (blocks the objective), `PRI-1` (needed for the next checkpoint), `PRI-2` (nice to have). They are priorities, not phases.
