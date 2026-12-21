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

# Gate-OS — Branch Forensics Review

**Repository:** `c:\Users\PC\Desktop\GateOS\Gate-OS-1`
**Remote:** `https://github.com/Ultra-Cube/Gate-OS.git`
**Default branch:** `main`
**`origin/main` tip at review time:** `18275e102bb113d1c3d705f37bddb412e260ddf9` (`18275e1`) — *feat(iso): I1 live-build tree — Plasma live ISO with gateos-manager*, 2026-11-28
**Total commits on `origin/main`:** 112
**Git version used:** 2.53.0.windows.1
**Mode:** read-only (`fetch`, `log`, `diff`, `merge-base`, `merge-tree`, `branch --contains`, `cherry`, `ls-tree`, `rev-list`). No commit, merge, rebase, checkout, reset, clean or stash was executed. Working tree stayed on `main` and clean.

> **Date anomaly (flagged once):** author and committer dates in this repository are set in the future. `origin/main` carries dates up to **2026-11-28**, and the `gh-pages` deploy is dated **2026-03-06**, while the Dependabot commits carry realistic 2025 dates. All dates below are reported exactly as git stores them; the chronological *order* is internally consistent, only the absolute year is wrong.

---

## 1. Headline result

**Every feature, docs and chore branch on the remote is already fully contained in `origin/main`.** Each of the ten work branches has **0 commits** that `main` does not have, and `git merge-base --is-ancestor origin/<branch> origin/main` returns success (exit 0) for all of them. The only branch that diverges is `gh-pages`, which is an unrelated orphan history (a published MkDocs site), not integration material.

| Metric | Value |
|---|---|
| Remote branches (excl. `HEAD` alias) | 12 |
| Branches fully merged into `main` | 11 (incl. `main` itself) |
| Branches with unique, unmerged commits | 1 (`gh-pages`, orphan) |
| Branches that would conflict on merge | 0 (`gh-pages` cannot merge at all: unrelated histories) |
| Open Dependabot branches | 0 |
| Tags present | `v0.0.3`, `v0.0.4`, `v1.0.0-beta`, `v1.1.0`, `v1.2.0`, `v1.3.0` |

---

## 2. Per-branch table

Counts from `git rev-list --left-right --count origin/main...origin/<branch>`. "Main-only" = commits in `main` not in the branch (branch is behind by this much). "Branch-only" = unique commits the branch still holds.

| Branch | Tip SHA | Tip subject | Author | Author date | Main-only | Branch-only | Tip in `main`? | Merge-tree result | Recommendation |
|---|---|---|---|---|---|---|---|---|---|
| `chore/ai-workspace` | `cbbda35e3b1474bf4c732454ab6ce185dab252b2` | docs(ai): record Checkpoint A evidence | Fadhel-SH | 2026-11-01T18:59:49+03:00 | 36 | **0** | YES (ancestor) | clean, tree `99d58d7` = `main`'s tree | **CLOSE-AS-SUPERSEDED** |
| `docs/phase2-project-identity` | `358892563ebc619b6596a5734d8cf73577a8abcf` | docs(identity): publish truthful Steel Gate project baseline | Fadhel-SH | 2026-11-01T19:17:59+03:00 | 33 | **0** | YES (ancestor) | clean, tree `99d58d7` | **CLOSE-AS-SUPERSEDED** |
| `docs/phase3-integration-spec` | `225d4b63c0a72b6b7448ee95d7e13eae4f34117a` | docs(architecture): define Steel Gate integration contract | Fadhel-SH | 2026-11-01T19:18:51+03:00 | 32 | **0** | YES (ancestor) | clean, tree `99d58d7` | **CLOSE-AS-SUPERSEDED** |
| `docs/phase4-concept-ui` | `7d06a15ea9c86141fe037e896bf18d63fd019dcc` | docs(ui): add Gate-OS concept shell and design tokens | Fadhel-SH | 2026-11-01T19:19:47+03:00 | 31 | **0** | YES (ancestor) | clean, tree `99d58d7` | **CLOSE-AS-SUPERSEDED** |
| `feat/phase0-audit` | `3334d9a9e47ddfcee23b0a2d440d7e33239a432d` | docs(audit): establish Steel Gate Phase 0 ground truth | Fadhel-SH | 2026-11-01T19:04:58+03:00 | 35 | **0** | YES (ancestor) | clean, tree `99d58d7` | **CLOSE-AS-SUPERSEDED** |
| `feat/phase1-installable-iso` | `007a503b34610f5a769e48e4b47d829581597983` | feat(iso): harden Ubuntu build path and add QEMU smoke tests | Fadhel-SH | 2026-11-01T19:09:09+03:00 | 34 | **0** | YES (ancestor) | clean, tree `99d58d7` | **CLOSE-AS-SUPERSEDED** |
| `feat/phase5-ultra-ai-prototype` | `8e729843ce85d65e72d0df5a55bbfd3beb6e7778` | feat(ai): add offline native UI policy prototype | Fadhel-SH | 2026-11-01T19:21:17+03:00 | 30 | **0** | YES (ancestor) | clean, tree `99d58d7` | **CLOSE-AS-SUPERSEDED** |
| `feat/phase6-security-hardening` | `48563410cc6dcb2e01b118ac11062b2cd504f32b` | ci(iso): run build and QEMU evidence on hardening branch | Fadhel-SH | 2026-11-01T23:55:22+03:00 | 21 | **0** | YES (ancestor) | clean, tree `99d58d7` | **CLOSE-AS-SUPERSEDED** |
| `feature/0.0.5-roadmap` | `7e46ed071cd84f0154d9bb78e1d4a474b961f2e8` | docs(roadmap): add 0.0.5 release plan placeholder | Fadhel-SH | 2025-08-24T14:05:04+03:00 | 60 | **0** | YES (ancestor) | clean, tree `99d58d7` | **CLOSE-AS-SUPERSEDED** |
| `feature/api-shutdown-endpoint` | `2a7cbf5f9ab51beea8287e99404bedda8c213199` | feat(api): add /shutdown endpoint with telemetry flush | Fadhel-SH | 2025-08-24T14:10:15+03:00 | 58 | **0** | YES (ancestor) | clean, tree `99d58d7` | **CLOSE-AS-SUPERSEDED** |
| `gh-pages` | `6eec19dfca1b0a849ba4faef36c488401f6eeec8` | Deployed 6b00470 with MkDocs version: 1.6.1 | Fadhel-SH | 2026-03-06T04:58:57+03:00 | 112 | **1** | **NO** (no merge base) | `fatal: refusing to merge unrelated histories` | **KEEP-OPEN** (deploy artifact, never merge) |
| `main` | `18275e102bb113d1c3d705f37bddb412e260ddf9` | feat(iso): I1 live-build tree — Plasma live ISO with gateos-manager | Ultra-Core Team | 2026-11-28T20:56:52+03:00 | 0 | 0 | — (is `main`) | — | **—** |

### 2.1 Containment evidence

`git merge-base --is-ancestor origin/<branch> origin/main` exit codes:

| Branch | Exit code | Interpretation |
|---|---|---|
| `chore/ai-workspace` | 0 | ancestor of `main` |
| `docs/phase2-project-identity` | 0 | ancestor of `main` |
| `docs/phase3-integration-spec` | 0 | ancestor of `main` |
| `docs/phase4-concept-ui` | 0 | ancestor of `main` |
| `feat/phase0-audit` | 0 | ancestor of `main` |
| `feat/phase1-installable-iso` | 0 | ancestor of `main` |
| `feat/phase5-ultra-ai-prototype` | 0 | ancestor of `main` |
| `feat/phase6-security-hardening` | 0 | ancestor of `main` |
| `feature/0.0.5-roadmap` | 0 | ancestor of `main` |
| `feature/api-shutdown-endpoint` | 0 | ancestor of `main` |
| `gh-pages` | 1 | **not** an ancestor; `git merge-base origin/main origin/gh-pages` exits 1 with no output (no common ancestor) |

`git branch -r --contains origin/<branch>` always lists `origin/main` for the ten work branches; for `gh-pages` it lists only `origin/gh-pages`.

`git rev-list --count origin/main..origin/<branch>` = **0** for all ten work branches, **1** for `gh-pages`.

### 2.2 Conflict analysis

`git merge-tree --write-tree --name-only origin/main origin/<branch>` returned **exit 0 with a single line of output** for all ten work branches, and that line is `99d58d7eeca33f64b611ec4d86750fb80053aafc`, which is exactly `git rev-parse origin/main^{tree}`. A merge would therefore be a no-op ("already up to date") with **zero conflicting paths**.

For `gh-pages`, `merge-tree` exits 128 with `fatal: refusing to merge unrelated histories`. It is an orphan root commit (no parents, `git log -1 --format=%p origin/gh-pages` is empty), 1 commit total, 94 top-level entries, containing a built MkDocs site (`.nojekyll`, `404.html`, `index.html`, `assets/`, and per-section HTML directories).

---

## 3. Unmerged work: `gh-pages` in detail

| Field | Value |
|---|---|
| Unique commits (`git log --oneline origin/main..origin/gh-pages`) | `6eec19d` — *Deployed 6b00470 with MkDocs version: 1.6.1* (2026-03-06T04:58:57+03:00) |
| Parents | none (orphan root) |
| Total commits on branch | 1 |
| Files | 94 top-level entries, rendered HTML only |
| Source commit it was built from | `6b00470` — *feat(v1.2.0): coverage sprint 87pct to 95pct, 228 to 308 tests, OTel span decorator* (2026-03-06T00:29:33+03:00) |
| Is that source commit in `main`? | Yes, `git merge-base --is-ancestor 6b00470 origin/main` = exit 0 |
| Staleness | `git rev-list --count 6b00470..origin/main` = **42** commits behind current `main` |

**Unique value it still holds:** none as source code. It is the GitHub Pages publication of the docs as of `6b00470`. Its only actionable signal is that **the published site is 42 commits stale** — it predates the whole Phase 0–6 documentation set, the S1–S10 study findings (`41a2a55`) and the I1 live-build tree (`18275e1`).

**Recommendation:** KEEP-OPEN, never merge. Regenerate it by re-running the MkDocs deploy workflow from current `main`.

---

## 4. What each branch contributed (historical windows)

Because no branch holds unique commits, "unique value" can only be reported retrospectively. The ten work branches form a **strictly linear chain** — verified with `git merge-base --is-ancestor` between each consecutive pair (all exit 0). Each branch's own contribution window is therefore `previous-chain-member..branch-tip`.

| Order | Branch | Window | Own commits | Files changed |
|---|---|---|---|---|
| 1 | `feature/0.0.5-roadmap` | `633730b..7e46ed0` | 2 | 1 |
| 2 | `feature/api-shutdown-endpoint` | `7d4f1b5..2a7cbf5` | 2 | 27 |
| 3 | `chore/ai-workspace` | `2a7cbf5..cbbda35` | 26 | 268 |
| 4 | `feat/phase0-audit` | `cbbda35..3334d9a` | 1 | 6 |
| 5 | `feat/phase1-installable-iso` | `3334d9a..007a503` | 1 | 9 |
| 6 | `docs/phase2-project-identity` | `007a503..3588925` | 1 | 5 |
| 7 | `docs/phase3-integration-spec` | `3588925..225d4b6` | 1 | 5 |
| 8 | `docs/phase4-concept-ui` | `225d4b6..7d06a15` | 1 | 8 |
| 9 | `feat/phase5-ultra-ai-prototype` | `7d06a15..8e72984` | 1 | 11 |
| 10 | `feat/phase6-security-hardening` | `8e72984..4856341` | 9 | 28 |
| — | `main` after phase 6 | `4856341..origin/main` | 21 | — |

### 4.1 File lists per window

**`feature/0.0.5-roadmap`** (`7e46ed0`, `bbf10ec`) — `docs/roadmap/0.0.5-plan.md`. Merged into `main` by merge commit `7d4f1b5`.

**`feature/api-shutdown-endpoint`** (`2a7cbf5`, `365e379`) — merged by `497a133`. 27 files:
`examples/plugins/packaged_example/src/gateos_plugin_example/hooks.py`, `examples/plugins/sample_plugin.py`, `gateos_manager/api/__init__.py`, `gateos_manager/api/auth.py`, `gateos_manager/api/rate_limit.py`, `gateos_manager/api/server.py`, `gateos_manager/cli.py`, `gateos_manager/containers/manager.py`, `gateos_manager/manifest/loader.py`, `gateos_manager/plugins/registry.py`, `gateos_manager/security/__init__.py`, `gateos_manager/security/policy.py`, `gateos_manager/watch/reloader.py`, plus 14 files under `tests/`.

**`chore/ai-workspace`** (26 commits, 268 files) — the bulk of the product history: switch orchestrator, GTK4 shell, the original Ubuntu 24.04 ISO builder (`899f1de`), AppArmor/seccomp, observability, mobile WebSocket, OTA stub, v1.1.0–v1.3.0 coverage work, the logo set, MkDocs docs, and finally the agent workspace (`b28457e`) and Checkpoint A evidence (`cbbda35`).

**`feat/phase0-audit`** — `docs/AUDIT.md`, `docs/LICENSES-AND-THIRD-PARTY.md`, `docs/ROADMAP.md`, `docs/ai-workspace/CHECKPOINT-A.md`, `docs/checkpoints/CHECKPOINT-0.md`, `tests/test_telemetry_batch.py`.

**`feat/phase1-installable-iso`** — `.github/skills/linux-iso-build/SKILL.md`, `.github/workflows/build-iso.yml`, `docs/BUILDING.md`, `docs/INSTALL.md`, `docs/ROADMAP.md`, `docs/checkpoints/CHECKPOINT-1.md`, `docs/decisions/ADR-0001-ubuntu-wayland-installer.md`, `scripts/build-iso.sh`, `scripts/qemu-boot-test.sh`.

**`docs/phase2-project-identity`** — `CHANGELOG.md`, `README.md`, `docs/ROADMAP.md`, `docs/checkpoints/CHECKPOINT-2.md`, `mkdocs.yml`.

**`docs/phase3-integration-spec`** — `docs/ROADMAP.md`, `docs/architecture/INTEGRATION.md`, `docs/architecture/UPSTREAM.md`, `docs/checkpoints/CHECKPOINT-3.md`, `mkdocs.yml`.

**`docs/phase4-concept-ui`** — `docs/ROADMAP.md`, `docs/checkpoints/CHECKPOINT-4.md`, `docs/design/README.md`, `docs/design/index.html`, `docs/design/mockup.css`, `docs/design/tokens.css`, `docs/design/tokens.json`, `mkdocs.yml`.

**`feat/phase5-ultra-ai-prototype`** — `README.md`, `docs/ROADMAP.md`, `docs/ai-native/SPEC.md`, `docs/checkpoints/CHECKPOINT-5.md`, `gateos_manager/ai_native/__init__.py`, `gateos_manager/ai_native/policy.py`, `mkdocs.yml`, `schemas/connector-manifest.schema.json`, `schemas/ui-spec.schema.json`, `scripts/demo-ai-native.py`, `tests/test_ai_native_policy.py`.

**`feat/phase6-security-hardening`** (9 commits `ad60d4d`…`4856341`, merged by `633730b`) — `.github/workflows/build-iso.yml`, `.github/workflows/ci.yml`, `.github/workflows/docs-and-design.yml`, `.github/workflows/publish.yml`, `CHANGELOG.md`, `Makefile`, `README.md`, `docs/LICENSES-AND-THIRD-PARTY.md`, `docs/ROADMAP.md`, `docs/checkpoints/CHECKPOINT-4.md`, `docs/checkpoints/CHECKPOINT-6.md`, `gateos_manager/api/auth.py`, `gateos_manager/api/server.py`, `gateos_manager/containers/manager.py`, `gateos_manager/manifest/loader.py`, `gateos_manager/plugins/registry.py`, `gateos_manager/security/isolation.py`, `gateos_manager/switch/orchestrator.py`, `gateos_manager/updater.py`, `pyproject.toml`, and 8 test files.

---

## 5. Dependabot

**No open Dependabot branches exist on the remote.** `git branch -r --list '*dependabot*'` returns nothing after `git fetch --all --prune`. All five bumps were merged into `main` on 2026-11-27 and the branches deleted upstream.

| Bump commit | Date | Dependency | Merge commit on `main` | Files touched |
|---|---|---|---|---|
| `fdac0b2` | 2025-12-22T14:23:45Z | `actions/cache` 4 → 5 | `a83d649` | `.github/workflows/ci.yml` |
| `942490b` | 2025-12-15T14:26:10Z | `actions/upload-artifact` 4 → 6 | `8b8662a` | `.github/workflows/ci.yml` |
| `9ea0be6` | 2025-11-24T15:20:42Z | `actions/checkout` 4 → 6 | `a0ece00` | `ci.yml`, `dev-check.yml`, `publish.yml`, `release-preflight.yml` |
| `1854108` | 2025-10-20T14:54:01Z | `actions/setup-node` 4 → 6 | `3a99a00` | `.github/workflows/ci.yml` |
| `e79f199` | 2025-09-15T15:52:13Z | `actions/setup-python` 5 → 6 | `951965d` | `ci.yml`, `dev-check.yml`, `publish.yml`, `release-preflight.yml` |

Dependabot configuration lives in `.github/dependabot.yml`, added by `90f6925` (2025-08-24).

---

## 6. Chronology: 25 most recent commits on `origin/main`

Dates as stored in git (see the future-date anomaly flagged at the top).

| # | SHA | Author date | Author | Subject |
|---|---|---|---|---|
| 1 | `18275e1` | 2026-11-28T20:56:52+03:00 | Ultra-Core Team | feat(iso): I1 live-build tree — Plasma live ISO with gateos-manager |
| 2 | `41a2a55` | 2026-11-27T09:53:41+03:00 | Ultra-Core Team | docs(re): complete S1-S10 study findings, I0 base-stack ADR, clean-room evidence |
| 3 | `8b8662a` | 2026-11-27T03:24:20+03:00 | Fadhel-SH | Merge remote-tracking branch 'origin/dependabot/github_actions/actions/upload-artifact-6' |
| 4 | `951965d` | 2026-11-27T03:23:59+03:00 | Fadhel-SH | Merge remote-tracking branch 'origin/dependabot/github_actions/actions/setup-python-6' |
| 5 | `3a99a00` | 2026-11-27T03:23:46+03:00 | Fadhel-SH | Merge remote-tracking branch 'origin/dependabot/github_actions/actions/setup-node-6' |
| 6 | `a0ece00` | 2026-11-27T03:23:46+03:00 | Fadhel-SH | Merge remote-tracking branch 'origin/dependabot/github_actions/actions/checkout-6' |
| 7 | `a83d649` | 2026-11-27T03:23:45+03:00 | Fadhel-SH | Merge remote-tracking branch 'origin/dependabot/github_actions/actions/cache-5' |
| 8 | `497a133` | 2026-11-27T03:22:44+03:00 | Fadhel-SH | Merge remote-tracking branch 'origin/feature/api-shutdown-endpoint' |
| 9 | `7d4f1b5` | 2026-11-27T03:13:47+03:00 | Fadhel-SH | Merge remote-tracking branch 'origin/feature/0.0.5-roadmap' |
| 10 | `633730b` | 2026-11-27T03:13:39+03:00 | Fadhel-SH | Merge remote-tracking branch 'origin/feat/phase6-security-hardening' |
| 11 | `5faa3c4` | 2026-11-08T00:40:20+03:00 | Fadhel-SH | docs: fix invalid mermaid diagram syntax |
| 12 | `01249b8` | 2026-11-03T07:58:53+03:00 | Fadhel-SH | add About README.md |
| 13 | `4856341` | 2026-11-01T23:55:22+03:00 | Fadhel-SH | ci(iso): run build and QEMU evidence on hardening branch |
| 14 | `5db8445` | 2026-11-01T23:53:32+03:00 | Fadhel-SH | chore(dev): add docs ISO and QEMU make targets |
| 15 | `5ae5e79` | 2026-11-01T23:48:00+03:00 | Fadhel-SH | ci(docs): add MkDocs and Playwright evidence workflows |
| 16 | `35c72c2` | 2026-11-01T23:47:15+03:00 | Fadhel-SH | ci(security): close plugin isolation and release gates |
| 17 | `1539cb0` | 2026-11-01T19:36:34+03:00 | Fadhel-SH | feat(security): enforce manifest, OTA, and plugin signatures |
| 18 | `1e356c7` | 2026-11-01T19:32:40+03:00 | Fadhel-SH | docs(readme): preserve original content and add verified status |
| 19 | `c2c9e90` | 2026-11-01T19:28:33+03:00 | Fadhel-SH | style(tests): normalize AI policy test formatting |
| 20 | `0149400` | 2026-11-01T19:28:16+03:00 | Fadhel-SH | feat(security): attach isolation flags and verify OTA checksums |
| 21 | `ad60d4d` | 2026-11-01T19:25:08+03:00 | Fadhel-SH | feat(security): fail closed for OIDC and secure manifest digests |
| 22 | `8e72984` | 2026-11-01T19:21:17+03:00 | Fadhel-SH | feat(ai): add offline native UI policy prototype |
| 23 | `7d06a15` | 2026-11-01T19:19:47+03:00 | Fadhel-SH | docs(ui): add Gate-OS concept shell and design tokens |
| 24 | `225d4b6` | 2026-11-01T19:18:51+03:00 | Fadhel-SH | docs(architecture): define Steel Gate integration contract |
| 25 | `3588925` | 2026-11-01T19:17:59+03:00 | Fadhel-SH | docs(identity): publish truthful Steel Gate project baseline |

Note the ordering quirk: commits 22–25 are the tips of the phase 5/4/3/2 branches, so the branch tips sit *inside* `main`'s linear history rather than on side lines. Only the three feature/dependabot-era merges (`633730b`, `7d4f1b5`, `497a133`) plus the five dependabot merges created merge commits; `git log --merges origin/main` returns exactly 8 merges.

---

## 7. ISO-relevant commits (ISO / live-build / QEMU / Calamares / Plasma / menu.json)

Searched with `git log --all --regexp-ignore-case --grep=...`. All hits below are reachable from `origin/main`; none is exclusive to a side branch.

| SHA | Date | Subject | Keywords | Reachable from |
|---|---|---|---|---|
| `18275e1` | 2026-11-28T20:56:52+03:00 | feat(iso): I1 live-build tree — Plasma live ISO with gateos-manager | ISO, live-build, Plasma | `main` only (tip) |
| `41a2a55` | 2026-11-27T09:53:41+03:00 | docs(re): complete S1-S10 study findings, I0 base-stack ADR, clean-room evidence | ISO, live-build, Calamares, Plasma | `main` only |
| `4856341` | 2026-11-01T23:55:22+03:00 | ci(iso): run build and QEMU evidence on hardening branch | ISO, QEMU | `main`, `feat/phase6-security-hardening` (tip) |
| `5db8445` | 2026-11-01T23:53:32+03:00 | chore(dev): add docs ISO and QEMU make targets | ISO, QEMU | `main`, `feat/phase6-security-hardening` |
| `1e356c7` | 2026-11-01T19:32:40+03:00 | docs(readme): preserve original content and add verified status | ISO | `main`, `feat/phase6-security-hardening` |
| `007a503` | 2026-11-01T19:09:09+03:00 | feat(iso): harden Ubuntu build path and add QEMU smoke tests | ISO, QEMU | `main`, `feat/phase1-installable-iso` (tip) and all later phase branches |
| `6730c6e` | 2026-03-05T22:32:21+03:00 | docs(readme): add full OS installation section (ISO/deb/overlay/dev) | ISO | `main`, `chore/ai-workspace` and later |
| `a5b495f` | 2026-03-05T22:32:21+03:00 | docs(readme): full update for v1.0.0-beta — all 8 phases reflected | ISO | `main`, `chore/ai-workspace` and later |
| `899f1de` | 2026-03-05T22:32:21+03:00 | feat(iso): Ubuntu 24.04 LTS ISO builder, systemd service, packaging utils; 114 tests | ISO | `main`, `chore/ai-workspace` and later |
| `c406e95` | 2026-03-05T22:32:21+03:00 | docs(plan): add Ubuntu 24.04 LTS ISO roadmap, installable OS phases, team adoption plan | ISO, live-build | `main`, `chore/ai-workspace` and later |

**Keyword notes:**

- **Calamares** appears in exactly one commit message: `41a2a55`.
- **Plasma** appears in two: `18275e1` and `41a2a55`.
- **menu.json**: zero commit-message matches and zero file matches. `git log --all -- '*menu.json'` returns nothing, and `git ls-tree -r origin/main` contains no `menu.json`. The closest existing artefacts are `docs/ui-ux/gate-menu.md` and the isolinux files `iso/config/bootloaders/isolinux/menu.cfg` / `stdmenu.cfg` / `vesamenu.c32`. If the ISO goal depends on a `menu.json`, **it does not exist anywhere in this repository yet** — on any branch.
- A loose `ISO` substring search also matched `35c72c2`, `0149400`, `70e42ff`, `0b06539`; those are false positives on the word *isolation*, excluded above.

**ISO assets currently present on `origin/main`** (`git ls-tree -r origin/main`):
`.github/workflows/build-iso.yml`, `iso/.gitattributes`, `iso/auto/config`, `iso/build.sh`, `iso/config/bootloaders/isolinux/{isolinux.bin,isolinux.cfg,menu.cfg,splash.svg.in,stdmenu.cfg,vesamenu.c32}`, `iso/config/hooks/{0100-gateos-manager.chroot,0100-isolinux-finalize.binary,0101-syslinux-compat.chroot}`, `iso/config/includes.chroot/usr/share/gateos-units/{gate-os-manager.desktop,gateos-api.service}`, `iso/config/package-lists/{desktop.list.chroot,gateos.list.chroot}`, `scripts/build-iso.sh`, `scripts/qemu-boot-test.sh`.
The newest ISO commit `18275e1` touched 17 files; the study/ADR commit `41a2a55` touched 31.

---

## 8. Divergence risk

**Current integration risk is zero.** Divergence risk is defined as the same file being edited on two or more *unmerged* branches. There is exactly one unmerged branch (`gh-pages`), and it shares no path with `main`'s tree because it contains only rendered HTML in an unrelated history. Therefore **no file is contested between unmerged branches**, and no merge can conflict.

For completeness, the table below is **retrospective**: it shows which files were touched by the most branch contribution windows (section 4). These are the historical hot-spots and the files most likely to collide if any of these branches is ever reopened and re-worked. Ties ordered alphabetically.

| # | File | Windows | Branches |
|---|---|---|---|
| 1 | `docs/ROADMAP.md` | 7 | phase0-audit, phase1-installable-iso, phase2-project-identity, phase3-integration-spec, phase4-concept-ui, phase5-ultra-ai-prototype, phase6-security-hardening |
| 2 | `mkdocs.yml` | 5 | ai-workspace, phase2-project-identity, phase3-integration-spec, phase4-concept-ui, phase5-ultra-ai-prototype |
| 3 | `README.md` | 4 | ai-workspace, phase2-project-identity, phase5-ultra-ai-prototype, phase6-security-hardening |
| 4 | `.github/workflows/build-iso.yml` | 3 | ai-workspace, phase1-installable-iso, phase6-security-hardening |
| 5 | `CHANGELOG.md` | 3 | ai-workspace, phase2-project-identity, phase6-security-hardening |
| 6 | `gateos_manager/api/auth.py` | 3 | api-shutdown-endpoint, ai-workspace, phase6-security-hardening |
| 7 | `gateos_manager/api/server.py` | 3 | api-shutdown-endpoint, ai-workspace, phase6-security-hardening |
| 8 | `gateos_manager/containers/manager.py` | 3 | api-shutdown-endpoint, ai-workspace, phase6-security-hardening |
| 9 | `gateos_manager/manifest/loader.py` | 3 | api-shutdown-endpoint, ai-workspace, phase6-security-hardening |
| 10 | `gateos_manager/plugins/registry.py` | 3 | api-shutdown-endpoint, ai-workspace, phase6-security-hardening |
| 11 | `.github/skills/linux-iso-build/SKILL.md` | 2 | ai-workspace, phase1-installable-iso |
| 12 | `docs/ai-workspace/CHECKPOINT-A.md` | 2 | ai-workspace, phase0-audit |
| 13 | `docs/checkpoints/CHECKPOINT-4.md` | 2 | phase4-concept-ui, phase6-security-hardening |
| 14 | `docs/LICENSES-AND-THIRD-PARTY.md` | 2 | phase0-audit, phase6-security-hardening |
| 15 | `gateos_manager/cli.py` | 2 | api-shutdown-endpoint, ai-workspace |

Also at 2 windows each (just outside the top 15): `gateos_manager/security/isolation.py`, `gateos_manager/switch/orchestrator.py`, `gateos_manager/updater.py` (all ai-workspace + phase6-security-hardening).

**Interpretation for the orchestrator:** `docs/ROADMAP.md`, `mkdocs.yml`, `README.md` and `CHANGELOG.md` are the shared coordination documents — any future parallel branch work will serialize on them. On the code side, the `gateos_manager/api/*` + `manifest/loader.py` + `plugins/registry.py` cluster is the recurring surface; `.github/workflows/build-iso.yml` is the recurring ISO-pipeline surface.

---

## 9. Integration order (prioritized)

Nothing needs to be merged. The actions below are ranked by what actually unblocks the ISO goal.

1. **Nothing to merge — confirm and stop looking for lost work.** All ten work branches are ancestors of `origin/main` with 0 unique commits; `merge-tree` reproduces `main`'s own tree (`99d58d7`) for each. No cherry-pick is needed anywhere.
2. **Delete the ten merged branches upstream** (`chore/ai-workspace`, `docs/phase2-project-identity`, `docs/phase3-integration-spec`, `docs/phase4-concept-ui`, `feat/phase0-audit`, `feat/phase1-installable-iso`, `feat/phase5-ultra-ai-prototype`, `feat/phase6-security-hardening`, `feature/0.0.5-roadmap`, `feature/api-shutdown-endpoint`). They are pure noise; every tip is reachable from `main`. Requires a write action, out of scope for this review.
3. **Keep `gh-pages` as-is and republish it.** It is an orphan deploy branch built from `6b00470`, now 42 commits stale. Re-run the MkDocs deploy from current `main` instead of merging anything into it.
4. **Continue ISO work directly on `main` from `18275e1`.** `main` already carries the full `iso/` live-build tree, `scripts/build-iso.sh`, `scripts/qemu-boot-test.sh`, `.github/workflows/build-iso.yml`, and the I0 base-stack ADR from `41a2a55`. There is no side branch holding newer or alternative ISO material.
5. **Close the two real ISO gaps found by this review:** no `menu.json` exists anywhere in the repository (only `docs/ui-ux/gate-menu.md` and isolinux `*.cfg`), and Calamares is mentioned in exactly one commit message (`41a2a55`) with no installer configuration tree in `iso/`. If the ISO must be installable, both are new work on `main`, not integration work.
6. **Watch the hot-spot files when parallelizing next.** Branch any follow-up work so that `docs/ROADMAP.md`, `mkdocs.yml`, `README.md`, `CHANGELOG.md` and `.github/workflows/build-iso.yml` are edited by one branch at a time.
7. **Decide what to do about the future-dated commits.** `main`'s dates run to 2026-11-28 while Dependabot's are 2025. Rewriting them would require history rewriting; the pragmatic option is to document the anomaly and set correct dates from now on.

---

*Generated read-only. Every SHA, count and file list in this document comes from a git command executed against this clone after `git fetch --all --prune --tags`. No repository file other than this report was created or modified.*
