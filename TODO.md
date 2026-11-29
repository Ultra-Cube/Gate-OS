# Gate-OS task board

The plan of record is [docs/ROADMAP.md](docs/ROADMAP.md). Verified state is in [docs/AUDIT.md](docs/AUDIT.md). This file only lists what to work on next. It carries no version numbers, test counts, or phase tables.

Branch: `feat/iso-first-boot`

## Now

- [ ] I2: Calamares tree in `iso/` and an unattended install-and-reboot test in CI.
- [ ] I3: Gate Menu minimum subset and environment sidebar inside the live session ([plan](docs/review/GATE-MENU-PLAN.md)).
- [ ] Fix the open security gaps listed in [docs/AUDIT.md](docs/AUDIT.md) (OIDC algorithm policy, `perform_switch()` bypass, default-off controls).
- [ ] Apply the version edits listed under "Version discrepancy" in [docs/AUDIT.md](docs/AUDIT.md).

## Next

- [ ] Pin the Ubuntu archive snapshot for reproducible builds.
- [ ] ISO SBOM, `SHA256SUMS`, signature (key creation is a human step).
- [ ] Hardware matrix with at least one real-hardware boot.
- [ ] Media and Business environment manifests; replace mutable image tags with digests.

## Done recently

- [x] ISO builds from `iso/` in CI and boots unattended on BIOS and UEFI (CI run 46300700094).
- [x] Documentation consolidated to one roadmap, one changelog, one task board.

## Priority labels

Use `PRI-0` (blocks the objective), `PRI-1` (needed for the next checkpoint), `PRI-2` (nice to have). They are priorities, not phases.
