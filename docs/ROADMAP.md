# Gate-OS Roadmap (plan of record)

This is the only plan of record. `TODO.md` points here; the older plans (`docs/archive/docs/roadmap/milestones.md`, `docs/archive/docs/plan/project-plan.md`, the former `TODO.md` phase table) are archived and not current.

Rules for this file:

- A box is ticked only when a reproducible artifact, test, or log is linked next to it.
- Targets are not achievements. Anything labeled "target" has no measurement behind it yet.
- Status lives in two places only: this file (what is planned) and [AUDIT.md](AUDIT.md) (what is true).

## Identifier scheme

| Identifier | Meaning | Defined in |
|---|---|---|
| Phase 0-6 | Steel Gate programme phases (this file, section "Programme phases") | this file |
| I0-I9 | ISO build breakdown (this file, section "ISO breakdown") | this file |
| ADR-nnnn | Architecture decisions | [decisions/](decisions/ADR-0001-ubuntu-wayland-installer.md) |
| Checkpoint n | Gate review log | [checkpoints/LOG.md](checkpoints/LOG.md) |

Version numbers come from git tags and `pyproject.toml`, never from documents. The current mismatch is recorded in [AUDIT.md](AUDIT.md#version-discrepancy).

## Evidence summary (2026-11-29)

| Item | Result | Evidence |
|---|---|---|
| Local test suite | 431 passed, 1 skipped | run on 2026-11-29 (`pytest -q`) |
| Coverage | Last measured 92% on `gateos_manager` at 403 tests; not re-measured for 431; CI gate is 70% | [review/CODE-REVIEW.md](review/CODE-REVIEW.md), `.github/workflows/ci.yml` |
| ISO build from `iso/` live-build tree | Passed in about 450 s | [CI run 46300700094](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46300700094), commit `c8a78c9` |
| ISO size | 1,922,040,450 bytes (about 1.79 GiB), inside the 3.0 GiB budget of ADR-0002 | same run |
| BIOS unattended boot proof | Passed in 89 s, six serial markers in order ending in `GATEOS-CI-OK` | same run |
| UEFI unattended boot proof | Passed, same six markers | same run |
| Install to disk (Calamares) | Not verified | none |
| Real hardware | Not verified | none |
| Signed release, ISO SBOM | Not done | none |

## ISO breakdown (I0-I9)

I0, I1, I2, I3, I4, I7, I8 and I9 follow the usage in [ADR-0002](decisions/ADR-0002-i0-base-stack.md) and `docs/re/findings/`. I5 and I6 are not named in those sources; the assignments below are this roadmap's choice and may change by ADR.

| ID | Goal | Exit gate | Status |
|---|---|---|---|
| I0 | Base stack decisions: live-build, KDE Plasma (Wayland default, X11 fallback), Calamares, boot chain, 3.0 GiB size budget | ADR-0002 accepted; S3, S4, S10 findings complete | Findings complete. ADR-0002 still says "Proposed"; acceptance recorded nowhere. |
| I1 | Live ISO builds from `iso/` and boots unattended on BIOS and UEFI | CI build green, size within budget, six serial markers in order | **Done for the CI proof** (run 46300700094). Screenshot needles not yet added. |
| I2 | Installer: Calamares with `gateos-branding`, module sequence from S4, post-install hook, unattended install test | Install to a virtual disk, reboot, session reaches `GATEOS-CI-OK` | Not started in `iso/`. |
| I3 | Shell: Gate Menu and environment sidebar (Plasma look-and-feel and plasmoid), one switch with rollback | Sidebar visible in live session, forced-failure rollback demonstrated | Plan only: [review/GATE-MENU-PLAN.md](review/GATE-MENU-PLAN.md). Not in ISO. |
| I4 | Android layer (Waydroid) for Everyday | Launcher test in QEMU or on hardware | Study only: `docs/re/findings/s7-waydroid.md`. |
| I5 | Gaming environment (Proton, GPU profile) | Environment starts and stops under the switch pipeline on the ISO | Manifest exists (`examples/environments/gaming.yaml`); GPU mode is a stub. |
| I6 | Development and Design environments | Same gate as I5 | Manifests exist for both; images are mutable tags. |
| I7 | Media (Kodi) and Business (Odoo) environments | Same gate as I5, plus Odoo health check | Studies only. No Media manifest, no Business manifest. |
| I8 | Optional AI-native layer (Ultra AI contract) | Offline mock contract end to end | Offline mock and schemas exist; nothing on the ISO. |
| I9 | Release: signed ISO, `SHA256SUMS`, ISO SBOM, release notes, hardware matrix | Signature verifies from a published key; SBOM attached; at least one real-hardware boot logged | Not started. Key creation is a human step. |

## Programme phases

### Phase 0 - Audit and ground truth

- [x] Build shared AI workspace and protocol.
- [x] Measure baseline (394 tests at the time; 431 passed, 1 skipped on 2026-11-29).
- [x] Produce claims-vs-reality audit ([AUDIT.md](AUDIT.md)).
- [x] Start third-party license register ([LICENSES-AND-THIRD-PARTY.md](LICENSES-AND-THIRD-PARTY.md)).
- [x] Prioritize security, release, ISO, docs, and UI backlog.
- [x] Checkpoint 0 backlog sign-off (see [checkpoints/LOG.md](checkpoints/LOG.md); the report itself says approval was pending).

### Phase 1 - Installable Gate-OS alpha (I0-I2, I9 parts)

Owner: distro-release-engineer. Reviewers: linux-systems-engineer, QA, security, license.

- [x] ADR: Ubuntu LTS, kernel flavor, Wayland session, desktop shell, installer ([ADR-0001](decisions/ADR-0001-ubuntu-wayland-installer.md), [ADR-0002](decisions/ADR-0002-i0-base-stack.md)).
- [x] ISO builds from the `iso/` live-build tree in CI (I1). Evidence: [run 46300700094](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46300700094).
- [x] ISO size measured and within the 3.0 GiB budget: 1.79 GiB. Same run.
- [x] BIOS unattended boot proof green, six markers ending in `GATEOS-CI-OK`. Same run.
- [x] UEFI unattended boot proof green. Same run.
- [x] `docs/INSTALL.md` and `docs/BUILDING.md`.
- [ ] Reproducible base image with pinned package inputs. Package manifest is recorded per build; archive snapshot pinning is not done.
- [ ] Gate-OS service, environment registry seed, and Everyday environment on the image.
- [ ] Environment sidebar and minimal switch flow with rollback on the image (I3).
- [ ] Calamares installer with safe post-install hooks (I2).
- [ ] QEMU install-and-reboot test (live boot is proven; install is not).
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
- [ ] Gate Menu minimum subset packaged into the ISO (I3).
- [x] CI workflow for Playwright-rendered gallery added; rendered evidence not yet retained.
- [ ] Checkpoint 4.

### Phase 5 - Optional AI-native layer (I8)

- [x] UI-spec and connector schemas.
- [x] Native pre-approved renderer and preview, accept and revert flow.
- [x] Local policy gate and audit log. Generated web-app sandbox remains future work.
- [x] Offline mock contract and end-to-end demo.
- [ ] Test coverage for `gateos_mcp` and `ultra_ai_mcp` (0% measured, [review/CODE-REVIEW.md](review/CODE-REVIEW.md)).
- [ ] Checkpoint 5.

### Phase 6 - Hardening and release (I9)

Ticks below follow the verdicts in [review/CODE-REVIEW.md](review/CODE-REVIEW.md) section 3. Code that exists but is off by default, or bypassed by `perform_switch()`, is not ticked.

- [ ] JWT/OIDC validation: code exists; accept path untested, algorithm taken from token header, audience may be empty.
- [ ] Digest pinning enforced by default: opt-in only, and all 8 shipped example images use mutable tags.
- [ ] Manifest signature enforcement on every activation path: opt-in only, `perform_switch()` bypasses it.
- [ ] Container isolation flags on by default: off unless `GATEOS_SECURITY_ENFORCE=1`; no cgroup limits; host profile loading not wired.
- [ ] OTA verification: SHA-256 and Ed25519 checks run only in secure mode; Ed25519 path untested; no rollback.
- [ ] Plugin verification: not cryptographic by default; verifying key comes from the plugin itself; hooks run in-process.
- [ ] Coverage target at least 90%, measured and published as a CI artifact (last measured 92% at 403 tests; CI gate 70%).
- [x] CI dependency audit, SBOM and vulnerability evidence artifacts for the Python code, gated PyPI test/audit workflow.
- [x] Operational `make docs`, `make iso`, `make qemu-boot` targets. Check `make iso` against `docs/BUILDING.md` before relying on it.
- [ ] Signed ISO, ISO SBOM, release notes, upgrade notes (I9).
- [ ] Hardware compatibility matrix with at least one real-hardware boot.
- [ ] Secure Boot support (requires a signed boot chain; the GRUB binary on the ISO is unsigned).
- [ ] Checkpoint 6: beta release only after security and license approval.

## Working gates

Every task uses a dedicated branch and conventional commit. Existing tests run before and after. New network, dependency, privilege, container, bundled binary, or license surface requires security and license review. The Orchestrator updates this file and appends to [checkpoints/LOG.md](checkpoints/LOG.md). No phase is complete from documentation alone.
