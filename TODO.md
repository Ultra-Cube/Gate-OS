# Gate-OS task board

The plan of record is [docs/ROADMAP.md](docs/ROADMAP.md). Verified state is in [docs/AUDIT.md](docs/AUDIT.md). This file only lists what to work on next. It carries no version numbers, test counts, or phase tables.

Branch: `feat/iso-first-boot`

## Current sprint (2026-11-30)

- [ ] Get the install proof green. CI job "Install proof" in run 46437480171 reached kernel extraction, then QEMU exited at start (exit 3). Diagnosis in progress. See [docs/INSTALL-TEST.md](docs/INSTALL-TEST.md).
- [ ] Package the Gate Menu plasmoid into the ISO and add a screenshot check ([plan](docs/review/GATE-MENU-PLAN.md), [ADR-0003](docs/decisions/ADR-0003-gate-menu-shell.md)).
- [ ] Isolation defaults: attach `cap-drop ALL` and a read-only root by default.
- [ ] Sign the shipped manifests and pin the example images, then remove `GATEOS_REQUIRE_MANIFEST_SIGNATURES=0` and `GATEOS_REQUIRE_DIGESTS=0` from `gateos-api.service`.
- [ ] Raise the CI coverage gate (70%) to the measured value (92% at 476 tests; re-measure).
- [ ] Unify version strings (`pyproject.toml` 0.0.6, `gateos_manager/__init__.py` `1.0.0-beta`). See "Version discrepancy" in [docs/AUDIT.md](docs/AUDIT.md).

## Needs a human decision

- [ ] Signing key ownership and creation, then the first release.
- [ ] `LICENSE` text ("Gate-OS Core License") versus `GPL-3.0-or-later` in `pyproject.toml`.
- [ ] Native-speaker review of the Arabic Gate Menu strings.
- [ ] Accept or amend ADR-0003 (Proposed).

Details: [docs/checkpoints/CHECKPOINT-I1.md](docs/checkpoints/CHECKPOINT-I1.md).

## Next

- [ ] Run the Calamares GUI install path end to end.
- [ ] Move the WebSocket token out of the query string.
- [ ] Pin the Ubuntu archive snapshot for reproducible builds.
- [ ] ISO SBOM, `SHA256SUMS`, signature.
- [ ] Hardware matrix with at least one real-hardware boot.
- [ ] Secure Boot (needs a signed boot chain; GRUB on the ISO is unsigned).

## Done recently

- [x] ISO builds from `iso/` in CI and boots unattended on BIOS and UEFI (CI runs 46300700094 and 46437480171).
- [x] Wheel packaging fixed; CI job `packaging` installs the wheel and runs the entry point.
- [x] Security controls enforce by default in code (`gateos_manager/security/posture.py`): fail-closed auth, OIDC pinning, authenticated read endpoints, plugin signatures, resource limits.
- [x] Gate Menu schemas, menus, seven environment manifests, QML skeleton and web simulator (not in the ISO).
- [x] Documentation consolidated to one roadmap, one changelog, one task board.

## Priority labels

Use `PRI-0` (blocks the objective), `PRI-1` (needed for the next checkpoint), `PRI-2` (nice to have). They are priorities, not phases.
