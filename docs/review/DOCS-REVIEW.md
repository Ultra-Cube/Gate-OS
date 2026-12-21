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

# Gate-OS Consolidated Documentation Audit (DOCS-TRUTH)

**Reviewer role:** DOCS-TRUTH  
**Date of review:** at repository state `18275e1` (`git log -1 --format="%H %ad %s"` → `18275e102bb113d1c3d705f37bddb412e260ddf9 Sat Nov 28 20:56:52 2026 +0300 feat(iso): I1 live-build tree — Plasma live ISO with gateos-manager`)  
**Working tree:** clean (`git status --porcelain` → empty)  
**Commits in history:** 112 (`git rev-list --count HEAD`)  
**Files created by this review:** this file only. No existing file was modified or deleted. No git write operation was performed.

## Scope and method

| Scope item | Count | Command |
|---|---|---|
| Markdown files in repo root | 10 | `Get-ChildItem . -Filter *.md -File` |
| Markdown files under `docs/` | 87 | `Get-ChildItem docs -Filter *.md -Recurse -File` |
| Markdown files under `.github/` | 83 | `Get-ChildItem .github -Filter *.md -Recurse -File` |
| Markdown files under `project-template/` | 10 | `Get-ChildItem project-template -Filter *.md -Recurse -File` |
| Markdown files under `rfcs/` | 2 | `Get-ChildItem rfcs -Filter *.md -Recurse -File` |
| **Total in scope** | **192** | plus `mkdocs.yml` and `pyproject.toml` |

Last-commit dates come from `git ls-files '*.md' | ForEach-Object { git log -1 --date=short --format='%ad|%h' -- $_ }`.

**One environmental limit, stated up front:** no Python interpreter is available on this host (`python --version` → *"Python was not found"*). The live test suite and `make test-cov` could **not** be executed. Every test-count and coverage number below is therefore either (a) a static count of test functions, (b) a number quoted from a document, or (c) a git/file-system fact. Where a claim can only be settled by running pytest, this report says so instead of guessing.

---

## 1. Document inventory

Verdict key: **AUTH** = authoritative, keep as source of truth · **STALE** = factually wrong today · **DUP** = overlaps another doc covering the same ground · **ORPHAN** = not referenced by any Markdown file and not in `mkdocs.yml` nav · **DEL** = delete or archive candidate.

Orphan status was computed by matching each `docs/**.md` short path and basename against the concatenation of all repo Markdown plus `mkdocs.yml`, excluding the file itself.

### 1.1 Repository root (10 files)

| Path | Bytes | Last commit | Purpose (one line) | Verdict |
|---|---|---|---|---|
| `README.md` | 38,929 | 2026-11-27 `633730b` | Public front page: product pitch, install paths, API, env vars, FAQ, roadmap snapshot | AUTH (must be split; see §4) |
| `TODO.md` | 11,653 | 2026-11-01 `1f4105b` | Task board claiming current version 0.0.6 and Phase 0–9 plan | STALE / DEL |
| `CHANGELOG.md` | 9,680 | 2026-11-01 `5db8445` | Keep-a-Changelog history, newest released entry `[0.0.6] — 2026-03-05` | STALE (see §3.2) |
| `Gate-OS-README.md` | 10,053 | 2025-08-23 `34d4e26` | Original 2025 README draft, superseded by `README.md` | DUP / DEL (12 broken links) |
| `CONTRIBUTING.md` | 7,248 | 2026-03-05 `c406e95` | Contributor setup, branch/commit conventions, review rules | AUTH |
| `SECURITY.md` | 1,706 | 2025-08-23 `e862154` | Vulnerability disclosure policy | AUTH |
| `TEMPLATE.md` | 1,635 | 2025-08-23 `89f9f9d` | "Ultra Cube Repository Template" boilerplate, unrelated to Gate-OS content | ORPHAN / DEL |
| `CODE_OF_CONDUCT.md` | 1,310 | 2025-08-23 `e862154` | Contributor Covenant style conduct policy | AUTH |
| `SUPPORT.md` | 858 | 2025-08-24 `90f6925` | Where to ask for help | AUTH |
| `CLAUDE.md` | 353 | 2026-11-27 `497a133` | Cortex auto-memory block; body is `_No session recorded yet._` | ORPHAN / DEL |

### 1.2 `docs/` top level (10 files)

| Path | Bytes | Last commit | Purpose | Verdict |
|---|---|---|---|---|
| `docs/ROADMAP.md` | 4,615 | 2026-11-01 `5db8445` | Steel Gate execution roadmap, Phases 0–6 with evidence gates | AUTH |
| `docs/AUDIT.md` | 6,935 | 2026-11-01 `3334d9a` | Phase 0 claims-vs-reality audit and prioritized backlog | AUTH (numbers now one generation old) |
| `docs/LICENSES-AND-THIRD-PARTY.md` | 3,657 | 2026-11-01 `5db8445` | Third-party license register | AUTH |
| `docs/INSTALL.md` | 1,552 | 2026-11-01 `007a503` | Install verification procedure, explicitly says no artifact is published | AUTH |
| `docs/BUILDING.md` | 2,153 | 2026-11-01 `007a503` | Build guide — documents only `scripts/build-iso.sh`, the repack path ADR-0002 retires | STALE |
| `docs/index.md` | 4,859 | 2026-03-06 `2bedfcd` | MkDocs home page: "v1.0.0-beta", "198 passing", all phases ✅ | STALE |
| `docs/README.md` | 2,040 | 2025-08-23 `7dfd056` | Front-matter says `status: Draft`, `last-updated: 2025-08-23`; second docs index | STALE / DUP (of `docs/index.md`) |
| `docs/contributing.md` | 4,874 | 2026-03-06 `2bedfcd` | Second contributor guide, claims "308 tests" and "Coverage must be >= 95%" | DUP (of `CONTRIBUTING.md`) / STALE |
| `docs/changelog.md` | 4,286 | 2026-03-06 `2bedfcd` | Second changelog with `[1.2.0]`, `[1.1.0]`, `[1.0.0]`, `[0.1.0-beta]` entries | DUP / STALE (contradicts root) |
| `docs/release-checklist.md` | 2,953 | 2026-03-06 `2bedfcd` | Release checklist expecting ">= 95% coverage" | DUP (of `docs/release/release-checklist.md`) |

### 1.3 `docs/` planning, roadmap, checkpoints, decisions

| Path | Bytes | Last commit | Purpose | Verdict |
|---|---|---|---|---|
| `docs/plan/project-plan.md` | 15,944 | 2026-11-01 `1f4105b` | "Single source of truth for scope" with M1–M17 and Phases A/B/C; last updated March 2026 | STALE / DUP |
| `docs/plan/requirements.md` | 6,507 | 2026-03-06 `2bedfcd` | REQ-* requirement register and traceability matrix | STALE (claims 95% CI gate) |
| `docs/roadmap/milestones.md` | 4,473 | 2026-03-05 `a8f2b62` | Phases 0–15, M1–M29, "Current release: v1.1.0" | STALE / DUP |
| `docs/roadmap/0.0.5-plan.md` | 2,007 | 2025-08-24 `bbf10ec` | Draft release plan for 0.0.5, target 2025-09-07 | ORPHAN / DEL |
| `docs/checkpoints/CHECKPOINT-0.md` | 2,133 | 2026-11-01 `3334d9a` | Phase 0 checkpoint report (394 passed, 94% coverage) | ORPHAN (see §4.4) |
| `docs/checkpoints/CHECKPOINT-1.md` | 2,060 | 2026-11-01 `007a503` | Phase 1 checkpoint report (ISO alpha slice) | ORPHAN |
| `docs/checkpoints/CHECKPOINT-2.md` | 1,627 | 2026-11-01 `3588925` | Phase 2 checkpoint report (README rewrite) | ORPHAN |
| `docs/checkpoints/CHECKPOINT-3.md` | 1,340 | 2026-11-01 `225d4b6` | Phase 3 checkpoint report (integration spec) | ORPHAN |
| `docs/checkpoints/CHECKPOINT-4.md` | 1,603 | 2026-11-01 `5ae5e79` | Phase 4 checkpoint report (concept UI) | ORPHAN |
| `docs/checkpoints/CHECKPOINT-5.md` | 1,379 | 2026-11-01 `8e72984` | Phase 5 checkpoint report (offline Ultra AI) | ORPHAN |
| `docs/checkpoints/CHECKPOINT-6.md` | 2,191 | 2026-11-01 `35c72c2` | Phase 6 checkpoint report (security hardening) | ORPHAN |
| `docs/decisions/ADR-0001-ubuntu-wayland-installer.md` | 2,642 | 2026-11-01 `007a503` | ADR: Ubuntu 24.04 LTS, amd64-first, Wayland, installer boundary | AUTH (not in nav) |
| `docs/decisions/ADR-0002-i0-base-stack.md` | 5,064 | 2026-11-27 `41a2a55` | ADR: live-build, KDE Plasma, Calamares; introduces the I0–I9 scheme | AUTH / ORPHAN (not in nav, not linked) |
| `docs/re/decisions/0001-builder-backend.md` | 2,332 | 2026-11-27 `41a2a55` | Second ADR numbering series ("ADR-0001: Craft Anything builder backend") | ORPHAN (ADR-number collision, §2) |

### 1.4 `docs/` architecture, product, business, security, operations

| Path | Bytes | Last commit | Purpose | Verdict |
|---|---|---|---|---|
| `docs/architecture/INTEGRATION.md` | 6,443 | 2026-11-01 `225d4b6` | Layered integration model, manifest v2 contract, timing targets | AUTH |
| `docs/architecture/UPSTREAM.md` | 2,262 | 2026-11-01 `225d4b6` | Seven-environment upstream matrix and license rules | AUTH |
| `docs/architecture/overview.md` | 7,430 | 2026-03-05 `a8f2b62` | Architecture overview; header asserts "v1.1.0 \| 228 tests passing \| 87% coverage" | STALE |
| `docs/architecture/environments.md` | 4,055 | 2026-03-06 `2bedfcd` | Environment and manifest model | AUTH (needs manifest-v2 refresh) |
| `docs/architecture/switch-engine.md` | 4,564 | 2026-03-06 `2bedfcd` | Switch engine internals | AUTH |
| `docs/architecture/supply-chain.md` | 3,360 | 2026-03-06 `2bedfcd` | Supply-chain controls; marks Ed25519 signing "✅ Done" | STALE (contradicts `docs/AUDIT.md`) |
| `docs/product/features.md` | 5,878 | 2026-11-01 `1f4105b` | Feature specification; asserts test coverage "**95%**" | STALE |
| `docs/business/vision-mission.md` | 4,500 | 2026-11-01 `1f4105b` | Vision, mission, KPI table asserting 95% coverage | STALE |
| `docs/business/market-analysis.md` | 6,529 | 2026-03-06 `2bedfcd` | Market positioning; "enterprise-grade provenance that no competing tool offers" | STALE (marketing claims) |
| `docs/security/overview.md` | 3,269 | 2026-03-06 `2bedfcd` | Security model overview | AUTH |
| `docs/security/threat-model.md` | 3,957 | 2026-11-01 `1f4105b` | Threat model | AUTH |
| `docs/security/signing.md` | 3,080 | 2026-03-06 `2bedfcd` | Manifest signing guide | AUTH (must state enforcement gap) |
| `docs/security/apparmor.md` | 3,179 | 2026-03-06 `2bedfcd` | AppArmor profile guide | AUTH (not in nav path used by README) |
| `docs/security/capability-policy.md` | 1,270 | 2025-08-23 `60fff5a` | Draft capability allowlist policy | AUTH (draft) |
| `docs/operations/sbom-vulnerability.md` | 1,058 | 2025-08-24 `7e21460` | SBOM/vuln process | ORPHAN |
| `docs/legal/licensing.md` | 1,052 | 2025-08-23 `7dfd056` | Licensing and trademark guidance | AUTH |
| `docs/contribution/governance.md` | 1,282 | 2025-08-23 `7dfd056` | Governance model | AUTH (not in nav) |
| `docs/stakeholders/team.md` | 1,161 | 2025-08-23 `7dfd056` | Team and stakeholder list | DEL (stub, not in nav) |

### 1.5 `docs/` user-facing guides, API, observability, OTA, UI

| Path | Bytes | Last commit | Purpose | Verdict |
|---|---|---|---|---|
| `docs/installation/guide.md` | 5,575 | 2026-03-05 `899f1de` | Full install guide assuming a published ISO and `.deb` | STALE (contradicts `docs/INSTALL.md`) |
| `docs/getting-started/quickstart.md` | 2,663 | 2026-03-06 `2bedfcd` | Quickstart | ORPHAN-adjacent / DUP of README Option C |
| `docs/getting-started/configuration.md` | 3,129 | 2026-03-06 `2bedfcd` | Configuration reference | DUP of README "Key Environment Variables" |
| `docs/api/control-api.md` | 1,934 | 2025-08-24 `f337ed7` | Control API reference | AUTH (thin) |
| `docs/mobile/companion-api.md` | 3,579 | 2026-03-05 `ce85050` | WebSocket companion API; mentions a `mobile/` scaffold | STALE (`mobile/` not in repo) |
| `docs/observability/metrics.md` | 3,533 | 2026-03-06 `2bedfcd` | Prometheus metrics reference | AUTH |
| `docs/observability/otlp.md` | 2,746 | 2026-03-06 `2bedfcd` | OTLP integration | AUTH |
| `docs/ota/how-it-works.md` | 3,664 | 2026-03-06 `2bedfcd` | OTA design | STALE (no verification caveat) |
| `docs/ota/schedule-apply.md` | 3,441 | 2026-03-06 `2bedfcd` | OTA scheduling | STALE |
| `docs/plugins/plugin-guide.md` | 5,134 | 2026-03-06 `2bedfcd` | Plugin guide (in nav) | DUP of `docs/extensions/plugin-development.md` |
| `docs/extensions/plugin-development.md` | 1,660 | 2025-08-24 `7e21460` | Plugin guide (linked from README) | DUP — older of the pair |
| `docs/environments/manifest-authoring.md` | 2,019 | 2025-08-24 `7e21460` | Manifest authoring guide | AUTH (schema v1 era) |
| `docs/environments/security.md` | 895 | 2025-08-23 `60fff5a` | Security environment description | DEL (stub, not in nav) |
| `docs/ui-ux/gate-menu.md` | 5,052 | 2026-11-27 `497a133` | Gate Menu v2.0 spec with its own M1–M14 requirement IDs | AUTH (renumber, §2) |
| `docs/ui-ux/branding.md` | 1,178 | 2025-08-23 `7dfd056` | Branding guidance | AUTH (thin) |
| `docs/ui-ux/desktop-integration.md` | 689 | 2025-08-23 `aa4a62d` | DDE desktop integration draft | DEL (superseded by ADR-0002 Plasma decision) |
| `docs/design/README.md` | 995 | 2026-11-01 `7d06a15` | Design concept index and token source pointer | AUTH |
| `docs/ai-native/SPEC.md` | 2,073 | 2026-11-01 `8e72984` | Gate-OS / Ultra AI contract spec | AUTH |
| `docs/release/v1.0.0-beta.md` | 4,288 | 2026-03-05 `dc6e654` | "Public Beta" release notes, "Supported architectures: x86_64, ARM64" | STALE (contradicts ADR-0001 amd64-first) |
| `docs/release/release-checklist.md` | 1,472 | 2025-08-24 `7e21460` | Pre-tag release checklist | ORPHAN / DUP |
| `docs/diagrams/system-architecture.md` | 3,202 | 2026-11-08 `5faa3c4` | Mermaid system diagram | AUTH |
| `docs/diagrams/env-switch-sequence.md` | 2,621 | 2026-03-05 `a8f2b62` | Mermaid switch sequence | AUTH |
| `docs/diagrams/module-boundaries.md` | 3,863 | 2026-03-05 `a8f2b62` | Module dependency map | AUTH |
| `docs/diagrams/api-flow.md` | 2,759 | 2026-03-05 `a8f2b62` | API flow diagram | AUTH |
| `docs/diagrams/README.md` | 1,139 | 2026-03-05 `a8f2b62` | Diagram index | AUTH (not in nav) |

### 1.6 `docs/ai-workspace/` and `docs/re/` (reverse-engineering bundle)

| Path | Bytes | Last commit | Purpose | Verdict |
|---|---|---|---|---|
| `docs/ai-workspace/README.md` | 1,613 | 2026-11-01 `b28457e` | AI workspace index | AUTH (not in nav) |
| `docs/ai-workspace/PROTOCOL.md` | 1,748 | 2026-11-01 `b28457e` | Agent working protocol | ORPHAN |
| `docs/ai-workspace/mcp.md` | 1,769 | 2026-11-01 `b28457e` | MCP configuration and trust notes | ORPHAN |
| `docs/ai-workspace/RE-BUNDLE.md` | 2,099 | 2026-11-27 `497a133` | Portable RE bundle instructions | ORPHAN |
| `docs/ai-workspace/CHECKPOINT-A.md` | 954 | 2026-11-01 `3334d9a` | Eighth checkpoint report, letter-numbered instead of digit-numbered | ORPHAN / DUP (§4.4) |
| `docs/re/TARGET-REGISTER.md` | 2,624 | 2026-11-27 `41a2a55` | RE target classification register S1–S10 | AUTH |
| `docs/re/TOOLCHAIN.md` | 4,773 | 2026-11-27 `497a133` | RE toolchain record | AUTH |
| `docs/re/tool-inventory.md` | 8,798 | 2026-11-27 `497a133` | RE tool inventory | AUTH |
| `docs/re/tool-verification.md` | 3,526 | 2026-11-27 `497a133` | Known-answer tool verification | AUTH |
| `docs/re/findings/s1-web-os-simulators.md` | 4,249 | 2026-11-27 `497a133` | S1 finding | AUTH |
| `docs/re/findings/s2-closed-web-os-sims.md` | 9,497 | 2026-11-27 `41a2a55` | S2 finding | AUTH / ORPHAN |
| `docs/re/findings/s3-mint-22-cinnamon-iso.md` | 6,410 | 2026-11-27 `41a2a55` | S3 ISO forensics | AUTH |
| `docs/re/findings/s4-calamares-branding.md` | 3,052 | 2026-11-27 `497a133` | S4 installer branding | AUTH |
| `docs/re/findings/s5-kodi-shell.md` | 3,350 | 2026-11-27 `41a2a55` | S5 Kodi shell | AUTH / ORPHAN |
| `docs/re/findings/s6-edex-ui-fork.md` | 3,539 | 2026-11-27 `41a2a55` | S6 eDEX-UI fork | AUTH / ORPHAN |
| `docs/re/findings/s7-waydroid.md` | 3,938 | 2026-11-27 `41a2a55` | S7 Waydroid | AUTH / ORPHAN |
| `docs/re/findings/s8-odoo-business.md` | 3,490 | 2026-11-27 `41a2a55` | S8 Odoo business env | AUTH / ORPHAN |
| `docs/re/findings/s9-gateos-v1-builder.md` | 6,815 | 2026-11-27 `41a2a55` | S9 own-builder audit, gaps G1–G8 | AUTH |
| `docs/re/findings/s10-shell-customization.md` | 3,989 | 2026-11-27 `497a133` | S10 shell surfaces | AUTH |

`docs/re/**` and `docs/ai-workspace/**` are the newest material in the repository (all 2026-11-27) and **none of it appears in `mkdocs.yml`**. The S5–S8 findings carry status "not started" in `docs/re/TARGET-REGISTER.md` while the finding files themselves exist and are written — the register is behind its own evidence.

### 1.7 `rfcs/` and `project-template/`

| Path | Bytes | Last commit | Purpose | Verdict |
|---|---|---|---|---|
| `rfcs/README.md` | 818 | 2025-08-23 `e862154` | RFC process index | AUTH |
| `rfcs/TEMPLATE.md` | 1,256 | 2025-08-23 `e862154` | RFC template | AUTH |
| `project-template/README.md` | 1,382 | 2025-08-23 `89f9f9d` | "Project Structure Guide" | DUP / DEL |
| `project-template/PROJECT_STRUCTURE_GUIDE.md` | 1,626 | 2025-08-23 `89f9f9d` | Same guide in Arabic + English | DUP / DEL |
| `project-template/README_TEMPLATE.md` | 3,896 | 2025-08-23 `89f9f9d` | Generic "Project Name 🚀" README skeleton | DEL |
| `project-template/_INSTRUCTIONS.md` | 977 | 2025-08-23 `89f9f9d` | Template usage instructions | DEL |
| `project-template/backend/README.md` | 365 | 2025-08-23 `89f9f9d` | Folder placeholder | DEL |
| `project-template/frontend/README.md` | 354 | 2025-08-23 `89f9f9d` | Folder placeholder | DEL |
| `project-template/scripts/README.md` | 365 | 2025-08-23 `89f9f9d` | Folder placeholder | DEL |
| `project-template/docs/README.md` | 385 | 2025-08-23 `89f9f9d` | Folder placeholder | DEL |
| `project-template/tests/README.md` | 326 | 2025-08-23 `89f9f9d` | Folder placeholder | DEL |
| `project-template/assets/README.md` | 346 | 2025-08-23 `89f9f9d` | Folder placeholder; the 8 images `Gate-OS-README.md` links to were never added here | DEL |

The whole `project-template/` tree (10 files, all from `89f9f9d`, 2025-08-23) is scaffolding from a generic Ultra Cube repo template. It describes a backend/frontend web project, which Gate-OS is not. It is referenced only by `Gate-OS-README.md`, itself a delete candidate.

### 1.8 `.github/` (83 files, grouped)

These are agent/tooling configuration rather than project documentation, so they are grouped. All are consistent with each other and in active use by the orchestrator.

| Group | Files | Last commits | Purpose | Verdict |
|---|---|---|---|---|
| `.github/skills/*/SKILL.md` | 32 | 2026-11-01 `b28457e` (20), 2026-11-27 `497a133` (11), `007a503` (1) | Reusable agent skills | AUTH |
| `.github/agents/*.agent.md` | 20 | 2026-11-01 `b28457e` (14), 2026-11-27 `497a133` (6) | Specialist agent definitions | AUTH |
| `.github/prompts/*.prompt.md` | 20 | 2026-11-01 `b28457e` (11), 2026-11-27 `497a133` (9) | Reusable task prompts | AUTH |
| `.github/instructions/*.instructions.md` | 7 | 2026-11-01 `b28457e` | Path-scoped coding instructions | AUTH |
| `.github/ISSUE_TEMPLATE/*.md` | 2 | 2025-08-23 `89f9f9d` | Bug/feature templates | AUTH (ROADMAP Phase 2 lists refreshing these as open) |
| `.github/copilot-instructions.md` | 1 | 2026-11-01 `b28457e` | Repository-wide agent instructions | AUTH |
| `.github/PULL_REQUEST_TEMPLATE.md` | 1 | 2025-08-23 `89f9f9d` | PR template | AUTH |

---

## 2. Phase-numbering conflict map

Six independent numbering schemes are live in the repository at the same time. Four of them use the same prefixes for different things.

### 2.1 The schemes

| # | Scheme | Range | Defined in | Also referenced in | Meaning of the number |
|---|---|---|---|---|---|
| S-A | `Phase 0`–`Phase 9` + `v0.0.x`–`v1.0.0` | 10 phases | `TODO.md` (headings at lines 20, 46, 66, 115, 136, 157, 175, 186, 197, 212) | `CHANGELOG.md` | Delivery phase of the Python manager |
| S-B | `Phase 0`–`Phase 15` + `v0.0.4`–`v1.4.0` | 16 phases | `docs/roadmap/milestones.md:21-39` | `docs/changelog.md` | Different delivery phases, different versions |
| S-C | `Phase 0`–`Phase 6` (Steel Gate) | 7 phases | `docs/ROADMAP.md` (`## Phase 0` … `## Phase 6`) | `docs/checkpoints/CHECKPOINT-0..6.md`, `mkdocs.yml:"Steel Gate Roadmap"` | Steel Gate v2.0 overhaul phases with evidence gates |
| S-D | `I0`–`I9` (ISO phases) | 10 phases | **nowhere** | `docs/decisions/ADR-0002-i0-base-stack.md` (10 mentions), `docs/re/findings/s1,s3,s4,s5,s7,s8,s9,s10`, `.github/skills/iso-build-test-fix-loop/SKILL.md:8`, `.github/prompts/study-reference-iso.prompt.md:10`, `docs/ai-workspace/RE-BUNDLE.md:20` | ISO build phases (I0 base stack, I1 live ISO, I2 installer, I3 UI, I4/I5 Android, I7 media/business, I8 AI, I9 release) |
| S-E | `P0`–`P7` and `P16`–`P25` | 8 + 10 | `README.md:327-334` (`P0`–`P7`) | `README.md:157` ("roadmap P16 to P25") | Past phases of the manager; P8–P15 and P16–P25 are **never defined anywhere** |
| S-F | `P0`/`P1`/`P2` as task priorities | 3 | `TODO.md:229-237` | — | Priority labels, not phases — collides visually with S-E |

`.cortex/decisions.md` (2026-11-27) is empty (`_No decisions recorded yet._`), so no scheme is recorded there either.

### 2.2 Direct collisions

| Collision | Occurrence A | Occurrence B | Occurrence C |
|---|---|---|---|
| "Phase 2" | `TODO.md:66` = Real Switch Engine, v0.1.0 | `docs/roadmap/milestones.md:23` = Real Switch Engine, v0.0.6 | `docs/ROADMAP.md` Phase 2 = Identity and documentation |
| "Phase 4" | `TODO.md:136` = Ubuntu ISO Builder, v0.3.0 | `docs/roadmap/milestones.md:25` = Ubuntu ISO Builder, v0.2.0 | `docs/ROADMAP.md` Phase 4 = Concept UI |
| "Phase 6" | `TODO.md:175` = Performance & Observability, v0.5.0 | `docs/roadmap/milestones.md:27` = Performance & Observability, v0.4.0 | `docs/ROADMAP.md` Phase 6 = Hardening and release |
| `M11` | `docs/roadmap/milestones.md:53` = Ubuntu ISO builder script | `docs/plan/project-plan.md:122` = Security Policy v1 | `docs/ui-ux/gate-menu.md:31` = menu open-time performance |
| `M13` | `docs/roadmap/milestones.md:55` = Manifest signing CLI (Ed25519) | `docs/plan/project-plan.md:130` = Perf Test Harness | `docs/ui-ux/gate-menu.md:33` = Menu settings app |
| `M14` | `docs/roadmap/milestones.md:56` = Prometheus `/metrics` | `docs/plan/project-plan.md:131` = Dev Environment Setup | `docs/ui-ux/gate-menu.md:34` = Visual-regression tests |
| `ADR-0001` | `docs/decisions/ADR-0001-ubuntu-wayland-installer.md` = Ubuntu/Wayland/installer | `docs/re/decisions/0001-builder-backend.md` = "ADR-0001: Craft Anything builder backend" | — |

The `M13`/`M14` collision is already causing real mis-citation, not just confusion:

| Citing file:line | Text | Intended target | Actual meaning of that ID |
|---|---|---|---|
| `docs/decisions/ADR-0002-i0-base-stack.md:42` | "`menu.json` remains the single source of truth … (M13 requirement)" | the web Live simulator | `gate-menu.md:33` M13 = "Menu settings app"; `milestones.md:55` M13 = Ed25519 signing CLI |
| `docs/re/findings/s1-web-os-simulators.md:47` | "supports M13 compatibility goal" | shared `menu.json` | same mismatch |
| `docs/re/findings/s2-closed-web-os-sims.md:42` | "Confirms M13 direction" | embedded live demo | same mismatch |
| `docs/re/findings/s1-web-os-simulators.md:55` | "Gate-OS RTL requirement (M11)" | RTL support | `gate-menu.md:32` puts RTL under **M12**, not M11 |

### 2.3 Recommended unified scheme

Adopt **one** two-axis identifier and retire everything else.

| Axis | Format | Owner document | Rule |
|---|---|---|---|
| Delivery phase | `I0` … `I9` | `docs/ROADMAP.md` (rewritten) | Keep the ISO phase letters already used by ADR-0002 and all 10 RE findings — it is the only scheme the newest work actually uses, and it does not collide with `P`/`Phase`/`M`. Map the Steel Gate Phases 0–6 onto `I0`–`I2` plus cross-cutting tracks. |
| Release version | SemVer from `pyproject.toml` only | `pyproject.toml` + `CHANGELOG.md` | A version exists when a tag exists. No document states a version number; documents link to the changelog. |
| Requirement / milestone ID | `GM-nn` (Gate Menu), `REQ-<area>-nnn` (requirements) | `docs/ui-ux/gate-menu.md`, `docs/plan/requirements.md` | Renumber `gate-menu.md` M1–M14 to `GM-01`–`GM-14`; delete the `M1`–`M29` milestone series entirely. |
| ADR number | `ADR-nnnn`, one global sequence | `docs/decisions/` | Renumber `docs/re/decisions/0001-builder-backend.md` to the next free ADR number and move it into `docs/decisions/`. |

Actions required by this decision: define `I0`–`I9` explicitly in `docs/ROADMAP.md` (currently defined nowhere), delete the `P0`–`P7` table in `README.md:327-334`, delete the "roadmap P16 to P25" sentence at `README.md:157`, keep `P0/P1/P2` only as priority labels and rename them to `PRI-0/1/2`.

---

## 3. Claims-versus-reality delta

### 3.1 Version number

Commands:

```powershell
Select-String -Path pyproject.toml -Pattern '^version'
Select-String -Path gateos_manager\__init__.py -Pattern '__version__'
Select-String -Path gateos_manager.egg-info\PKG-INFO -Pattern '^Version'
git tag --list
```

| Source | Value | Note |
|---|---|---|
| `pyproject.toml` line 6 | `version = "0.0.6"` | packaging truth for `pip install` |
| `gateos_manager/__init__.py:3` | `__version__ = "1.0.0-beta"` | what `gateos --version` prints |
| `gateos_manager/api/server.py:44` | `version="0.0.3"` | FastAPI OpenAPI version |
| `gateos_manager.egg-info/PKG-INFO:3` | `Version: 0.0.0` | stale build metadata |
| `git tag --list` | `v0.0.3`, `v0.0.4`, `v1.0.0-beta`, `v1.1.0`, `v1.2.0`, `v1.3.0` | no `v0.0.5` or `v0.0.6` tag exists |

**Four different version numbers live in the code itself.** Against that, the documents say:

| Document | Claim | Verdict |
|---|---|---|
| `TODO.md:4` | "Current version: **0.0.6** → Next target: **0.1.0** (GTK4 UI Shell)" | Wrong twice: tags reach `v1.3.0`, and GTK4 UI is reported shipped by `README.md:330` and `milestones.md:24` |
| `docs/index.md:4` | badge `version-1.0.0--beta` | Behind `v1.3.0` |
| `docs/roadmap/milestones.md:5` | "Current release: **v1.1.0** \| Next: **v1.2.0**" | Behind `v1.3.0` |
| `docs/architecture/overview.md:12` | "Current version: **v1.1.0**" | Behind `v1.3.0` |
| `README.md:157` | "v2.0.0 'Steel Gate' is the planned release" | Consistent with `docs/ROADMAP.md`; inconsistent with everything in the table above |
| `docs/roadmap/milestones.md:38` | "Phase 15 \| v1.0.0 Stable Launch \| 📋 Q4 2026" | Internally impossible: v1.0.0 is scheduled *after* v1.1.0–v1.4.0 in the same table, and `v1.0.0-beta` was already tagged 2026-03-05 |

### 3.2 Changelog coverage

Commands: `Select-String -Path CHANGELOG.md -Pattern '^## '` and the same for `docs/changelog.md`.

| Changelog | Entries | Newest released entry |
|---|---|---|
| `CHANGELOG.md` | `[Unreleased]`, `0.0.6`, `0.0.5`, `0.0.4`, `0.0.3`, `0.0.2`, `0.0.1` | `[0.0.6] — 2026-03-05` |
| `docs/changelog.md` | `[Unreleased]`, `1.2.0`, `1.1.0`, `1.0.0`, `0.1.0-beta` | `[1.2.0] — 2026-03-06` |

The two changelogs share **zero** version entries and give irreconcilable dates: `docs/changelog.md:67` dates `[1.0.0]` to 2025-09-01 and `:87` dates `[0.1.0-beta]` to 2025-07-01, while `CHANGELOG.md:150` dates `0.0.1` to 2025-08-24. Neither file documents the `v1.3.0` tag, which exists (`git log -1 --format='%ad %s' v1.3.0` → `2026-03-07 … feat(v1.3.0): Phase 12 complete — real hw profiles, schema v0.2.0, DDE integration`).

### 3.3 Test count

Commands:

```powershell
(Get-ChildItem tests -Filter *.py -Recurse).Count                                      # 38
(Select-String -Path $testFiles -Pattern '^\s*(async\s+)?def test_').Count              # 386
(Select-String -Path $testFiles -Pattern 'parametrize').Count                           # 6
python --version                                                                        # not available
```

Static ground truth: **38 test modules, 386 `def test_` functions, 6 `parametrize` decorators** (so the runtime collected count is ≥ 386 and plausibly in the low 400s).

| Claimed count | File:line | Status against 386 static functions |
|---|---|---|
| 403 | `README.md:17` (badge), `:27`, `:322`, `:395`; `CHANGELOG.md:20`; `docs/ROADMAP.md:69` | Plausible at runtime; **unverifiable here** (no Python) and backed by no committed artifact |
| 394 | `docs/ROADMAP.md:8`; `docs/AUDIT.md:14`, `:59`; `docs/checkpoints/CHECKPOINT-0.md:10`, `CHECKPOINT-3.md:16`, `CHECKPOINT-4.md:19`; `docs/ai-workspace/CHECKPOINT-A.md` | Superseded by the 403 claim in the same roadmap file |
| 308 | `docs/changelog.md:26`; `docs/contributing.md:14`, `:46`; `docs/architecture/supply-chain.md:66`; `docs/plan/requirements.md:69` | Stale |
| 228 | `docs/changelog.md:26`; `docs/architecture/overview.md:12` | Stale |
| 198 | `docs/index.md:6` (badge), `:65` | Stale — already flagged as stale by `docs/AUDIT.md:59` on 2026-11-01 and still unfixed |
| 178 / 166 / 147 / 114 / 100 | `README.md:328-334` phase table | Historical per-phase counts, presented without dates |
| 68 / 64 / 43 | `TODO.md:40`, `:60`, `:108`, `:249-251` | Stale by two orders of release |

Six live test-count claims, no committed evidence file for any of them.

### 3.4 Coverage percentage

Commands: `Select-String -Path .github\workflows\*.yml -Pattern 'fail-under'` and `Test-Path coverage.svg, coverage.xml`.

| Source | Value |
|---|---|
| Enforced CI gate, `.github/workflows/ci.yml:47` and `:110` | `--cov-fail-under=70` |
| Enforced publish gate, `.github/workflows/publish.yml:26` | `--cov-fail-under=70` |
| `coverage.xml` on disk | **absent** (`Test-Path coverage.xml` → `False`) |
| `coverage.svg` on disk | **absent** (`Test-Path coverage.svg` → `False`) |

| Claimed coverage | File:line | Status |
|---|---|---|
| 94% | `README.md:27`; `docs/AUDIT.md:16`, `:60`; `docs/ROADMAP.md:8`, `:69`; `CHECKPOINT-0.md:10` | Local one-off measurement, no artifact retained |
| 95% | `docs/changelog.md:26`; `docs/contributing.md:98`; `docs/business/vision-mission.md:36`, `:83`; `docs/product/features.md:122`; `docs/architecture/supply-chain.md:66`; `docs/release-checklist.md:10`; `docs/plan/requirements.md:69` | Stale, and asserted as a hard gate that CI does not enforce |
| 87% | `docs/architecture/overview.md:12`; `docs/roadmap/milestones.md:61`, `:81` | Stale |
| ≥ 90% target | `docs/ROADMAP.md:69`; `docs/business/vision-mission.md:83`; `docs/product/features.md:122`; `docs/roadmap/milestones.md:62` | Target, correctly labelled only in `ROADMAP.md` |
| ≥ 80% | `docs/plan/project-plan.md:87`; `docs/plan/requirements.md:23` | Contradicts the 95% figure in the same file at `:69` |

`docs/release-checklist.md:10` and `docs/contributing.md:98` state coverage "must be >= 95%" as a release gate. The actual gate is 70%. `docs/AUDIT.md:18` already recorded this gap on 2026-11-01; nothing downstream was updated.

### 3.5 Environments with manifests

Command: `Get-ChildItem examples -Recurse -File`

| Fact | Value |
|---|---|
| Manifests in `examples/environments/` | **4**: `design.yaml`, `dev.yaml`, `gaming.yaml`, `security.yaml` |
| `examples/environments/media.yaml` | **absent** (`Test-Path` → `False`) |
| AppArmor profiles in `profiles/apparmor/` | 5: `gateos-env-{design,dev,gaming,media,security}` |
| Seccomp profiles in `profiles/seccomp/` | 2: `gateos-default.json`, `gateos-security.json` |

| Claim | File:line | Reality |
|---|---|---|
| "examples (dev, gaming, design, media, security)" | `TODO.md:23` | 4 of 5 exist; `media.yaml` was never added |
| Environments table lists Gaming, Dev, Design, Media, Security | `README.md:366-372` | Media has an AppArmor profile but no manifest |
| "Each environment … Everyday User, Gaming, Development, Design, Media, Security and Business" (7) | `README.md:139-141` | 4 manifests exist; Everyday and Business have neither manifest nor profile |
| "All 4 core environments working: gaming, dev, design, media" | `TODO.md:201` | Media manifest missing, so this phase-8 exit criterion cannot be met as written |
| "AppArmor profiles ✅ 5 environments" | `README.md:200` | 5 files exist; `docs/AUDIT.md:31` records that `apply_isolation()` never attaches them |

### 3.6 Link and anchor integrity

Command (per file, resolving each relative target against the file's own directory):

```powershell
foreach ($m in [regex]::Matches($raw,'\]\(([^)\s]+)')) { if (-not (Test-Path (Join-Path $dir $p))) { … } }
```

Result over the 10 root and 87 `docs/` Markdown files: **14 broken relative links, in 2 files.**

| File | Broken target | Note |
|---|---|---|
| `README.md` | `./coverage.svg` | Coverage badge image; file does not exist, so the badge is permanently broken |
| `README.md` | `coverage.xml` | Badge link target; file does not exist |
| `Gate-OS-README.md` | `project-template/assets/feature-diagram.png` | |
| `Gate-OS-README.md` | `project-template/assets/system-architecture.png` | |
| `Gate-OS-README.md` | `project-template/assets/environment-switching-flow.png` | |
| `Gate-OS-README.md` | `project-template/assets/roadmap-gantt.png` | |
| `Gate-OS-README.md` | `project-template/assets/tech-stack.png` | |
| `Gate-OS-README.md` | `project-template/assets/feature-comparison.png` | |
| `Gate-OS-README.md` | `project-template/assets/setup-flowchart.png` | |
| `Gate-OS-README.md` | `project-template/assets/contribution-workflow.png` | |
| `Gate-OS-README.md` | `docs/architecture.md` | Path never existed |
| `Gate-OS-README.md` | `docs/development.md` | Path never existed |
| `Gate-OS-README.md` | `docs/environments.md` | Path never existed |
| `Gate-OS-README.md` | `docs/ui-ux.md` | Path never existed |

Additionally `Gate-OS-README.md:5` embeds `https://via.placeholder.com/200x200.png?text=Gate-OS` with the comment `<!-- Replace with actual logo -->`, while `assets/logo.svg` exists and is used correctly by `README.md:7`.

**Anchors.** All 31 distinct in-page anchors in `README.md` resolve against its 101 headings under GitHub slug rules (emoji dropped, spaces → hyphens, punctuation stripped). **No dead anchors.** Verified with a slug function applied to every `^#{1,6}` heading and compared against every `](#…)` target.

**MkDocs nav.** Every `*.md` target in `mkdocs.yml`'s `nav:` exists on disk; no missing nav file. **`docs/index.md` contains no relative links at all** — all its links are absolute GitHub URLs, which is why its stale badges never trip a link checker.

**Other paths README depends on, all verified present:** `LICENSE`, `Makefile`, `scripts/build-iso.sh`, `assets/logo.svg`, `docs/architecture/schemas/`, `docs/design/tokens.json`, `iso/`.

### 3.7 Build path: documentation versus the tree that exists

Command: `Get-ChildItem iso -Recurse -File`

`iso/` exists and holds a live-build tree (16 files: `iso/build.sh`, `iso/auto/config`, `iso/config/package-lists/{desktop,gateos}.list.chroot`, `iso/config/hooks/0100-gateos-manager.chroot`, isolinux bootloader files, `iso/config/includes.chroot/usr/share/gateos-units/{gateos-api.service,gate-os-manager.desktop}`). HEAD is the commit that added it.

| Document | What it describes | Conflict |
|---|---|---|
| `docs/decisions/ADR-0002-i0-base-stack.md:67-73` | "New `iso/` build config tree required … replaces `scripts/build-iso.sh` for v2" | Decision of record |
| `docs/BUILDING.md` (whole file) | Only `scripts/build-iso.sh`; `sudo -E bash scripts/build-iso.sh --output dist/iso` | Documents the retired path; never mentions `iso/` or `live-build` |
| `README.md:538` | `sudo bash scripts/build-iso.sh --version 1.0.0-beta --output ~/gateos.iso` | Same retired path, plus a version that is not `pyproject.toml`'s |
| `docs/index.md:34` | `sudo ./scripts/build-iso.sh` then `dd if=dist/gate-os-*.iso` | Same retired path |
| `docs/installation/guide.md` | Assumes a released ISO and `.deb` are downloadable | `docs/INSTALL.md` states "An installable release artifact is not yet published from this branch" |
| `Makefile` target `iso` | present (`make iso`) | Not documented in `docs/BUILDING.md` |

---

## 4. Duplicate and contradictory content

### 4.1 Three front pages

| Document | Bytes | Last commit | Position |
|---|---|---|---|
| `README.md` | 38,929 | 2026-11-27 | Evidence-qualified, Steel Gate framing, 403 tests, v2.0.0 planned |
| `docs/index.md` | 4,859 | 2026-03-06 | Celebratory, v1.0.0-beta shipped, 198 tests, every phase ✅ |
| `Gate-OS-README.md` | 10,053 | 2025-08-23 | 2025 draft, placeholder logo, 12 broken links, "build-passing" badge with empty href |

**Survivor: `README.md`**, but it must shrink. At 38,929 bytes it carries a 25-row table of contents, three installation option sets, a full environment-variable reference (five tables), a glossary, an FAQ, two separate roadmap tables, a KPI table and a feature matrix. The environment-variable reference duplicates `docs/getting-started/configuration.md`; the install options duplicate `docs/installation/guide.md`; the roadmap tables duplicate `docs/ROADMAP.md` and `docs/roadmap/milestones.md`. `README.md` also contradicts itself: `:327-334` presents `P0`–`P7` as all complete with version numbers `v0.1.0`–`v0.5.0`, while `:157` says v2.0.0 is the planned release and `:1012` FAQ says "Not yet – currently the manager + scaffolding".

**Delete `Gate-OS-README.md`** (archive the Windows-10-style Start Menu paragraph at `:28` if that UX intent is still wanted — it is the only idea not carried over to `README.md`). **Rewrite `docs/index.md`** as a short MkDocs landing page with no counts and no badges.

### 4.2 Three plans

| Document | Bytes | Last commit | Scheme | Self-description |
|---|---|---|---|---|
| `docs/plan/project-plan.md` | 15,944 | 2026-11-01 | M1–M17 + Phase A/B/C | "Single source of truth for scope, prioritized requirements, milestones, and progress tracking" (`:4-6`) |
| `docs/ROADMAP.md` | 4,615 | 2026-11-01 | Phase 0–6 Steel Gate | "the execution roadmap for the approved Steel Gate overhaul" |
| `TODO.md` | 11,653 | 2026-11-01 | Phase 0–9 + v0.0.x | "Living document — updated after every completed phase" (`:2`) |
| `docs/roadmap/milestones.md` | 4,473 | 2026-03-05 | Phase 0–15 + M1–M29 | "kept canonical" per `README.md:966` |

All four claim primacy. `README.md:966` says `docs/roadmap/milestones.md` is "kept canonical"; `mkdocs.yml` puts `ROADMAP.md` in the nav and `milestones.md` nowhere; `docs/plan/project-plan.md:4` claims the single-source-of-truth title; `TODO.md` is the one the orchestrator reads first because it is in the root.

Flat contradictions between them:

| Topic | `TODO.md` | `docs/plan/project-plan.md` | `docs/roadmap/milestones.md` | `docs/ROADMAP.md` |
|---|---|---|---|---|
| GTK4 UI shell | `:115` ⏳ PLANNED, v0.2.0 | `:120` M3 ❌ Not Started | `:24` ✅ Complete, v0.1.0 | not tracked; Phase 4 is concept mockups only |
| Real container orchestration | `:94-104` ✅ done | `:62` "HIGH" gap, "dry-run mode; no real orchestration" | `:51` M8 ✅ Done | Phase 6 partially done |
| ISO builder | `:136` ⏳ PLANNED | `:70` ❌ Not Started | `:54` M11 ✅ Done | Phase 1 — 3 of 9 items checked |
| Manifest signing | `:165` 📋 PLANNED | `:134` M15 ❌ Not Started | `:55` M13 ✅ Done | `:70` "manifest signature enforcement remains" |
| Current version | 0.0.6 | not stated | v1.1.0 | v2.0.0-alpha.1 candidate pending |

**Survivor: `docs/ROADMAP.md`.** It is the only plan that distinguishes a target from an achievement ("Targets are not achievements until reproducible evidence is linked") and the only one whose checkboxes match `docs/AUDIT.md`. `TODO.md`, `docs/plan/project-plan.md` and `docs/roadmap/milestones.md` should be archived; the still-useful parts of `project-plan.md` (the Ubuntu base-OS rationale table at `:10-22` and the risk register at `:226-238`) belong in `docs/decisions/ADR-0001` and a new `docs/RISKS.md` respectively.

### 4.3 Two changelogs, two contributing guides, two release checklists, two plugin guides, two docs indexes

| Pair | Survivor | Reason |
|---|---|---|
| `CHANGELOG.md` vs `docs/changelog.md` | `CHANGELOG.md` | Root file is the one `README.md`, `TODO.md:255` and `mkdocs.yml` can both point at; `docs/changelog.md` invents a 1.x history that contradicts the root file (§3.2). Replace `docs/changelog.md` with a MkDocs snippet include of the root file. |
| `CONTRIBUTING.md` vs `docs/contributing.md` | `CONTRIBUTING.md` | GitHub surfaces the root file in the PR flow; `docs/contributing.md:14,46,98` carries the stale 308-test and 95%-coverage numbers. |
| `docs/release-checklist.md` vs `docs/release/release-checklist.md` | `docs/release/release-checklist.md` | Correct folder, but merge the OTA and coverage items from the top-level copy; then the top-level copy goes. Both are currently absent from any doc link — the `docs/release/` one is a full orphan. |
| `docs/plugins/plugin-guide.md` (5,134 B) vs `docs/extensions/plugin-development.md` (1,660 B) | `docs/plugins/plugin-guide.md` | It is the larger and the one in `mkdocs.yml` nav; the `extensions/` copy is the one `README.md:294` links to, so the README link must be repointed. |
| `docs/index.md` vs `docs/README.md` | `docs/index.md` | MkDocs needs `index.md`. `docs/README.md` is `status: Draft`, `last-updated: 2025-08-23`, signed "Date: July 2025", and is still linked from `README.md:60` and the docs badge at `README.md:15`. |
| `README.md` env-var tables vs `docs/getting-started/configuration.md` | `docs/getting-started/configuration.md` | Move the five env-var tables out of the README and link instead. |

### 4.4 Eight checkpoint reports in two folders with two numbering styles

| File | Bytes | Phase | Status line |
|---|---|---|---|
| `docs/ai-workspace/CHECKPOINT-A.md` | 954 | Part A (pre-Phase 0) | "approved by maintainer; Phase 0 authorized" |
| `docs/checkpoints/CHECKPOINT-0.md` | 2,133 | 0 | "Pending maintainer approval" |
| `docs/checkpoints/CHECKPOINT-1.md` | 2,060 | 1 | "Pending evidence and maintainer approval" |
| `docs/checkpoints/CHECKPOINT-2.md` | 1,627 | 2 | "Pending docs-build evidence and maintainer approval" |
| `docs/checkpoints/CHECKPOINT-3.md` | 1,340 | 3 | "Pending maintainer approval" |
| `docs/checkpoints/CHECKPOINT-4.md` | 1,603 | 4 | "Pending rendered screenshot evidence and maintainer approval" |
| `docs/checkpoints/CHECKPOINT-5.md` | 1,379 | 5 | "Pending maintainer approval" |
| `docs/checkpoints/CHECKPOINT-6.md` | 2,191 | 6 | "Pending maintainer approval; release gates remain open" |

Total 13,287 bytes across 8 files, **all orphaned** — no Markdown file and no `mkdocs.yml` entry references any of them, verified by basename and path search across all 192 Markdown files plus `mkdocs.yml`. Two problems: the letter-numbered `CHECKPOINT-A.md` sits in a different folder from the digit-numbered ones and is the only one marked approved, and `docs/ROADMAP.md` tracks checkpoint completion with `[ ]`/`[x]` boxes that duplicate these files' status lines without linking to them.

**Survivor: one `docs/checkpoints/LOG.md`** — an append-only table (phase, date, branch, commit, status, evidence link) linked from `docs/ROADMAP.md` and listed in `mkdocs.yml`. Move `CHECKPOINT-A.md` into it as row "Part A". Archive the eight individual files under `docs/archive/checkpoints/`.

---

## 5. Code comment debt

Command:

```powershell
$pat = 'TODO|FIXME|HACK|XXX|\bstub\b|stubbed|not implemented|NotImplemented|placeholder'
foreach ($d in @('gateos_manager','gateos_mcp','ultra_ai_mcp','scripts','iso','tests')) {
  $files = Get-ChildItem $d -Recurse -File | Where-Object { $_.Extension -in '.py','.sh','.md','.json','.yaml','.yml','.cfg','.txt','.chroot','.hook','' }
  Select-String -Path $files.FullName -Pattern $pat
}
```

### 5.1 Count per module

| Module | Files scanned | Marker hits | Blocks a bootable ISO? | Blocks a security claim? |
|---|---|---|---|---|
| `gateos_manager/` | 38 | **20** | Yes (2) | Yes (6) |
| `tests/` | 38 | 9 | No | Indirectly (3 tests assert stub behaviour as correct) |
| `scripts/` | 10 | 2 | No | No |
| `ultra_ai_mcp/` | 2 | 2 | No | No |
| `gateos_mcp/` | 2 | 1 | No | No |
| `iso/` | 9 | **0** | — | — |
| **Total** | 99 | **34** | | |

No `TODO`, `FIXME`, `HACK` or `XXX` marker exists anywhere in these trees. Every one of the 34 hits is the word `stub`, `stubbed`, `NotImplemented` or `placeholder`. That is itself a finding: the debt is not tracked as TODOs, it is written into docstrings, so it is invisible to any TODO-scanning tooling and to anyone reading only the docs.

### 5.2 `gateos_manager/` — 20 hits

| File:line | Text | Flag |
|---|---|---|
| `gateos_manager/security/isolation.py:7` | `- GATEOS_SECURITY_ENFORCE=1 -> enable isolation action (still stub)` | 🔴 **SECURITY** — contradicts `README.md:176` "enforced-mode isolation flags" and `README.md:200` "AppArmor profiles ✅" |
| `gateos_manager/security/isolation.py:55` | `def _apply_readonly_overlay(...)  # pragma: no cover - stub` | 🔴 **SECURITY** — read-only root is claimed in `README.md:415` for the security profile |
| `gateos_manager/security/isolation.py:56` | `"""Stub: flag container for read-only root + ephemeral tmpfs overlay.` | 🔴 **SECURITY** |
| `gateos_manager/api/auth.py:9` | `OIDC integration stub:` | 🔴 **SECURITY** — `docs/ROADMAP.md:66` marks "Real JWT/OIDC validation" `[x]` complete |
| `gateos_manager/api/auth.py:13` | `issuer's well-known JWKS endpoint (stub: validates presence only; full …` | 🔴 **SECURITY** — "validates presence only" is exactly the weakness `docs/AUDIT.md:29` reported; the docstring was not updated when the code was hardened, or the hardening is incomplete. Resolve before any auth claim. |
| `gateos_manager/updater.py:4` | `OTA (Over-The-Air) update mechanism stub.` | 🔴 **SECURITY** — `README.md:208` marks OTA ✅; `docs/AUDIT.md:32` says no SHA-256/Ed25519 verification |
| `gateos_manager/updater.py:15` | `- Update check stub (returns NotImplemented in production)` | 🔴 **SECURITY** + user-facing: `README.md:500` documents `gateos check-update` as a working command |
| `gateos_manager/packaging/__init__.py:146` | `"""Write an Ubuntu auto-install preseed/cloud-init config stub."""` | 🟠 **ISO BLOCKER** — unattended install is a Phase 1 exit item (`docs/ROADMAP.md`, Calamares installer line) |
| `gateos_manager/profile/__init__.py:129` | `"""Apply GPU power mode. Currently a stub — real impl via nvidia-smi / sysfs."""` | 🟠 ISO-adjacent — gaming environment KPI depends on it |
| `gateos_manager/profile/__init__.py:137` | `"profile.gpu_mode.stub",` | 🟠 |
| `gateos_manager/profile/__init__.py:144` | `return True  # optimistic stub` | 🔴 Returns success for an operation that did nothing — any "profile applied" telemetry is false |
| `gateos_manager/profile/__init__.py:147` | `"""Apply NIC traffic priority. Currently a stub — real impl via tc/qdisc."""` | 🟠 |
| `gateos_manager/profile/__init__.py:155` | `"profile.nic_priority.stub",` | 🟠 |
| `gateos_manager/profile/__init__.py:161` | `return True  # optimistic stub` | 🔴 Same false-success problem |
| `gateos_manager/security/policy.py:14` | `"lowlevel",  # placeholder future label` | ⚪ Capability label reserved but unimplemented |
| `gateos_manager/ui/dde_panel.py:1` | `"""DDE (Deepin Desktop Environment) panel plugin stub for Gate-OS.` | ⚪ Superseded: ADR-0002 chose KDE Plasma; this whole module is now dead weight |
| `gateos_manager/ui/dde_panel.py:35` | `plugin manager. When they are absent it operates as a headless stub` | ⚪ |
| `gateos_manager/ui/dde_panel.py:95` | `# No-op in stub; DDE-connected subclass would call panel.update()` | ⚪ |
| `gateos_manager/ui/env_list.py:132` | `self._add_placeholder_row()` | ⚪ Legitimate empty-state UI |
| `gateos_manager/ui/env_list.py:156` | `def _add_placeholder_row(self) -> None:` | ⚪ Legitimate empty-state UI |

### 5.3 `tests/` — 9 hits

| File:line | Text | Flag |
|---|---|---|
| `tests/test_profile_applicator.py:44` | `assert result["gpuMode"]["ok"] is True  # stub always returns True` | 🔴 The test asserts the stub's false-success as the contract. A real GPU implementation will fail this test. |
| `tests/test_profile_applicator.py:51` | `assert result["nicPriority"]["ok"] is True  # stub always returns True` | 🔴 Same |
| `tests/test_containers_and_watch.py:34` | `# isolation stub does not change state; just ensure running` | 🔴 Locks in non-enforcing isolation as expected behaviour |
| `tests/test_phase13_api_security.py:5` | `- OIDC stub (verify_oidc_token)` | 🔴 A test module named for security tests, documenting the subject as a stub |
| `tests/test_phase13_api_security.py:104` | `# OIDC stub` | 🔴 |
| `tests/test_beta_release.py:206` | `# schedule_apply stub test` | 🟠 OTA scheduling |
| `tests/test_ui_components.py:367` | `def test_refresh_empty_shows_placeholder(self):` | ⚪ Legitimate |
| `tests/test_ui_components.py:371` | `assert len(panel._rows) == 1  # placeholder row` | ⚪ Legitimate |
| `tests/test_security_hardening.py:263` | `manifest.write_text("name: hacked\ncategory: gaming\n")` | ⚪ Fixture string, matched on "hack"; not debt |

The three 🔴 test lines matter more than the source stubs: they convert "not implemented" into "passing test", which is how a 95%-coverage claim and a "production-grade security" claim can coexist with a non-enforcing isolation layer.

### 5.4 `scripts/`, `gateos_mcp/`, `ultra_ai_mcp/`, `iso/`

| File:line | Text | Flag |
|---|---|---|
| `scripts/_write_docs.py:1` | `"""Temporary script to write stub doc content."""` | 🟠 A committed "temporary" script that generates documentation — delete candidate; it may be the origin of several stub docs |
| `scripts/install-dde.sh:56` | `dde_plugin_manager not found; Gate-OS DDE panel will run in stub mode.` | ⚪ Superseded by ADR-0002 (Plasma) |
| `gateos_mcp/server.py:1` | `"""Minimal dependency-free MCP stdio stub …"""` | ⚪ Intentional, documented as read-mostly in `docs/ai-workspace/mcp.md` |
| `ultra_ai_mcp/__init__.py:1` | `"""Offline Ultra AI contract MCP stub."""` | ⚪ Intentional and correctly labelled in `docs/ai-native/SPEC.md` |
| `ultra_ai_mcp/server.py:1` | `"""Dependency-free offline MCP stub …"""` | ⚪ Intentional |
| `iso/**` | — | 0 hits across 9 files. The newest subsystem carries no stub markers, but also no hooks for Calamares, which ADR-0002 §3 requires — absence of a marker here is not absence of work. |

---

## 6. Unverified-claim register

Command:

```powershell
$pat = 'production[- ]ready|enterprise[- ]grade|production-grade|\d+% coverage|coverage.{0,12}\d\d%|' +
       '\d+ (passing|tests)|tests-\d+|< ?\d+ ?s\b|99(\.\d+)?%|\d+x faster|best[- ]in[- ]class'
Select-String -Path (root *.md + docs/**/*.md) -Pattern $pat
```

"Evidence in repo" = a committed file, workflow, or test that substantiates the number as stated.

### 6.1 Performance and reliability numbers

| File:line | Claim | Evidence in repo? |
|---|---|---|
| `docs/business/vision-mission.md:82` | "Environment Switch Latency (P95) \| < 3 s \| **~10 ms (dry-run)**" | Partial. `tests/test_perf_switch_latency.py` has 4 benchmark tests, all dry-run. A dry-run number is not a P95 latency; publishing it in the "current" column is a false equivalence. |
| `docs/product/features.md:121` | "Switch p95 latency \| < 3 s \| ~10 ms (dry-run)" | Same, same objection. |
| `docs/roadmap/milestones.md:79` | "Switch latency \| < 3s median \| **✅ < 50ms dry-run** (real HW TBD)" | The ✅ is unearned: a dry-run measurement cannot tick a median-latency KPI. |
| `README.md:394` | "Switch Latency \| < 3s \| 🧪 Measured in dry-run" | **Correctly qualified.** This is the wording the other three should copy. |
| `README.md:397` | "Cold Boot to Ready \| < 35s \| ⏳ Pending real hardware" | Correctly qualified as pending. |
| `README.md:396` | "Memory Overhead \| < 8% over base \| ⏳ Pending profiling" | Correctly qualified. No profiling artifact exists. |
| `docs/architecture/INTEGRATION.md:78` | "Stop conflicting resources \| <2 s \| runtime test" | No runtime test exists for this; the cited evidence type is aspirational. |
| `docs/ui-ux/gate-menu.md:31` | "menu open target <100 ms (target — must be measured, not assumed)" | **Correctly qualified.** Best-practice example in the repo. |
| `docs/roadmap/milestones.md:80` | "activation reliability \| > 99% \| ⏳ Not measured in production" | Correctly qualified. |
| `docs/plan/requirements.md:37` | "REQ-NFR-REL-001 \| 99% successful switches \| <1% failures /500 runs" | No 500-run harness exists. |
| `docs/release/v1.0.0-beta.md:14` | "Switch latency target: < 3 seconds" + "Supported architectures: **x86_64, ARM64**" | ARM64 has no evidence and contradicts `ADR-0001` (amd64-first) and `iso/` (amd64 isolinux/syslinux only). |
| `docs/roadmap/milestones.md:82` | "Critical vulnerabilities \| 0 High/Critical \| **✅ pip-audit clean**" | No `pip-audit` step exists in any workflow. `docs/AUDIT.md:70` states `dev-check.sh` "does not run `pip-audit` despite documentation references". The ✅ is unsupported. |

### 6.2 Test-count and coverage assertions in public docs

Full list in §3.3 and §3.4. Summary of what is still live in public-facing docs:

| File:line | Claim | Evidence in repo? |
|---|---|---|
| `README.md:17` | badge `tests-403 passing` | No. Badge is a hard-coded shields.io string, not a CI-generated artifact. |
| `README.md:13` | badge `[![Coverage](./coverage.svg)](coverage.xml)` | No — both files absent (§3.6). The badge renders broken on GitHub. |
| `docs/index.md:6` | badge `tests-198 passing` | No. Flagged stale by `docs/AUDIT.md:59` eight months of commits ago. |
| `docs/index.md:65` | "`make test` # runs 198 tests" | No. |
| `docs/contributing.md:14,46` | "308 tests" | No. |
| `docs/contributing.md:98` | "Coverage must be >= 95%." | Contradicted by `ci.yml:47` (`--cov-fail-under=70`). |
| `docs/release-checklist.md:10` | "expect 0 failures, >= 95% coverage" | Contradicted by the same CI gate. |
| `docs/business/vision-mission.md:83` | "Test Coverage \| ≥ 90% \| **95%**" | No artifact. |
| `docs/product/features.md:122` | "Test coverage \| ≥ 90% \| **95%**" | No artifact. |
| `docs/architecture/supply-chain.md:66` | "pytest (308 tests, 95% coverage)" | No artifact. |
| `docs/architecture/overview.md:12` | "v1.1.0 \| 228 tests passing \| 87% coverage" | No artifact. |
| `docs/plan/requirements.md:69` | "REQ-CI-002 \| `.github/workflows/ci.yml` (**95% gate**) \| `pytest --cov` (308 tests) \| Done" | Factually wrong about the file it cites: the gate is 70%. |

### 6.3 "Production-ready" / "enterprise-grade" style assertions

| File:line | Text | Evidence in repo? |
|---|---|---|
| `docs/changelog.md:58` | "FastAPI server promoted from prototype to **production-ready** with bearer token auth" | No. Bearer-token auth alone does not make a server production-ready; `docs/AUDIT.md:29` lists the open auth gaps. |
| `docs/business/market-analysis.md:58` | "Signed manifests — **enterprise-grade provenance that no competing tool offers at this level**" | No, twice over: signatures are not enforced on the switch path (`docs/AUDIT.md:31`, `docs/ROADMAP.md:67`), and the competitive claim has no cited comparison. |
| `CHANGELOG.md:35` | "`containers/manager.py` — **production-grade** improvements" | Overstated for timeout/label/volume handling. |
| `TODO.md:159` | "Goal: **Production-grade** security for environment isolation" | Stated as a goal — acceptable framing, but the phase is marked 📋 PLANNED while `README.md:200-202` marks the same items ✅. |
| `docs/plan/project-plan.md:220` | "Goal: Stable, versioned, **production-ready** release on Ubuntu 24.04 LTS" | Goal framing — acceptable. |
| `README.md:403` | "security hardening is under active verification; **it is not currently claimed as production-ready**" | **Correct disclaimer.** Keep this sentence and propagate it. |
| `docs/mobile/companion-api.md:103` | "Flutter Android app skeleton is available in `mobile/` (scaffold only — **not production ready**)" | Honest about readiness but wrong about existence: there is no `mobile/` directory in the repository. `docs/AUDIT.md:36` records "Flutter client is absent". |
| `README.md:214` | "Signed environment bundles \| 🧪 \| Ed25519 signing CLI exists; activation enforcement remains" | **Correct.** Model wording. |
| `docs/architecture/supply-chain.md:19` | "Ed25519 Manifest Signing \| ✅ Done" | Contradicts the README line above and `docs/AUDIT.md`. |

No star counts, no download counts, no "Nx faster" claims, and no fabricated adoption numbers were found. The unverified-claim problem here is entirely about test counts, coverage, latency, and readiness language.

---

## 7. Naming consistency

### 7.1 `Gata-OS` — zero occurrences

```powershell
(Select-String -Path <all .md/.yml/.yaml/.toml/.json> -Pattern 'Gata').Count   # 0
```

No misspelling of the product name exists in the repository.

### 7.2 `GateOS` without the hyphen — 6 occurrences, 5 legitimate

Case-sensitive search (`Select-String -Pattern 'GateOS' -CaseSensitive`):

| File:line | Text | Assessment |
|---|---|---|
| `README.md:381` | "Blender container writes renders to `~/GateOS/work/design/renders`" | **Inconsistent and unverified.** No code or manifest creates this path — a search for `GateOS/work`, `gate-os/work` and `~/gateos` across all `.md/.py/.sh/.yml/.yaml/.json/.toml` returns only this line. Either implement it as `~/.local/share/gate-os/` or delete the paragraph. |
| `docs/architecture/overview.md:58` | `APP[GateOSApp — Adw.Application]` | Legitimate — Python class name |
| `docs/diagrams/system-architecture.md:12` | `APP["GateOSApp<br/>Adw.Application"]` | Legitimate — class name |
| `docs/diagrams/module-boundaries.md:119` | `api_client.py (GateOSAPI, stdlib HTTP)` | Legitimate — class name |
| `docs/diagrams/module-boundaries.md:120` | `app.py (GateOSApp, GateOSWindow)` | Legitimate — class names |
| `docs/architecture/schemas/environment-manifest.schema.yaml:7` | `title: GateOSEnvironmentManifest` | Legitimate — schema identifier |

"Gate OS" with a space: 0 occurrences. The prose name is used consistently as `Gate-OS`.

### 7.3 Service-unit name mismatch — the real naming defect

Unit files that exist on disk:

```powershell
Get-ChildItem . -Recurse -Include *.service
# ./data/systemd/gateos-api.service
# ./iso/config/includes.chroot/usr/share/gateos-units/gateos-api.service
```

Only **`gateos-api.service`** exists. Two other names are referenced as if they did:

| Referenced name | File:line | Problem |
|---|---|---|
| `gateos-manager.service` | `README.md:210` — "systemd service unit \| ✅ \| `gateos-manager.service`" | 🔴 Unit does not exist. The same README tells users to run `systemctl status gateos-api.service` at `:562`, `:619` and `sudo systemctl enable --now gateos-api.service` at `:613`. The feature matrix and the instructions name different units. |
| `gateos-manager.service` | `gateos_manager/updater.py:232`, `:258` — drop-in dir `/etc/systemd/system/gateos-manager.service.d` | 🔴 **Functional bug, not just a doc bug.** The OTA apply-on-boot drop-in is written for a unit that is never installed; `gateos_manager/packaging/__init__.py:90,101,125,210` installs and enables `gateos-api.service`. `tests/test_updater_extended.py:195,230` assert the wrong path, so the test suite locks the defect in. |
| `gateos-api` (short form) | `docs/index.md:46` — `sudo systemctl enable --now gateos-api` | Works by systemd's implicit `.service` suffix, but inconsistent with every other instruction. |
| `gate-os-manager` | `gateos_manager/packaging/__init__.py:129,130,135,202`; `scripts/build-iso.sh:6,159`; `iso/build.sh:42`; `gateos_manager/ui/tray.py:71`; `iso/config/includes.chroot/.../gate-os-manager.desktop` | Desktop-entry and source-tree identifier. Hyphenated differently from the Python distribution name `gateos-manager` in `pyproject.toml:5`. |
| `gate-os-manager` | `docs/observability/otlp.md:12`; `gateos_manager/telemetry/otlp.py:54,166,212` | OTLP `service.name` default. Doc and code agree — the only consistent use of this spelling. |

Three spellings of one product component are in simultaneous use: `gateos-manager` (PyPI distribution), `gateos-api` (systemd unit), `gate-os-manager` (desktop entry and OTLP service name).

**Recommendation:** pick `gateos-manager` as the single component name, rename the unit to `gateos-manager.service` with a `gateos-api.service` alias for existing installs, fix `updater.py` and its two tests, and fix `README.md:210`. Document the chosen name once in `docs/architecture/overview.md` and reference it from everywhere else.

### 7.4 Domain inconsistency

| File:line | Domain | Note |
|---|---|---|
| `mkdocs.yml:4` | `https://gate-os.ucubetech.com/` | Canonical site URL |
| `schemas/connector-manifest.schema.json:3`, `schemas/ui-spec.schema.json:3` | `https://gate-os.ucubetech.com/schemas/…` | Consistent |
| `docs/plan/project-plan.md:201` | `curl -fsSL https://install.gateos.io/setup.sh \| bash  # (future)` | 🔴 Different domain, and a `curl \| bash` installer for a domain the project does not demonstrably control. Remove this line. |

---

## 8. Docs to rewrite (ordered)

Ordered by damage done per hour of work to fix.

| # | Document | Why it is first | Concrete change |
|---|---|---|---|
| 1 | `TODO.md` | Root-level, read first by humans and agents, and wrong on the project's single most basic fact: it says current version 0.0.6 / next 0.1.0 while `v1.3.0` is tagged and `README.md` plans v2.0.0. It also declares GTK4 UI and the ISO builder as unstarted while two other docs declare them complete. | Reduce to a thin pointer: current phase (from `docs/ROADMAP.md`), current version (from `pyproject.toml`), and the top five open items. No phase table, no version history table, no test counts. |
| 2 | `docs/index.md` | The public MkDocs home page states v1.0.0-beta, 198 tests, and every phase ✅. `docs/AUDIT.md:59` flagged the 198 figure as stale on 2026-11-01 and it is still there. Because the file has no relative links, no link checker will ever catch it. | Delete both badges and the "Project Status" table. Replace with the honest-status paragraph from `README.md:27` and links to `ROADMAP.md`, `AUDIT.md`, `BUILDING.md`, `INSTALL.md`. |
| 3 | `README.md` | Authoritative and mostly honest in prose, but 38,929 bytes with two contradictory roadmap tables, a `P0`–`P7` scheme defined nowhere else, a reference to undefined `P16`–`P25`, a broken coverage badge, a hard-coded test badge, and a `gateos-manager.service` unit that does not exist. | Cut to ~12 KB: keep pitch, honest-status paragraph, three install paths as links, quick start, contributing, license. Move env-var tables to `docs/getting-started/configuration.md`, delete the `P0`–`P7` and inline-roadmap tables, remove the coverage badge until `coverage.svg` is a real CI artifact, replace the test badge with a link to the CI run, fix `:210` to `gateos-api.service`, delete or implement `~/GateOS/work/…` at `:381`. |
| 4 | `docs/ROADMAP.md` | It is the best plan in the repo and should become the only one, but it does not define the `I0`–`I9` phases that ADR-0002 and all ten RE findings already depend on, and its Phase 0/2 boxes still cite 394 vs 403 tests in the same file. | Add an explicit `I0`–`I9` definition table; map Steel Gate Phases 0–6 onto it; remove every absolute test/coverage number and link to a CI artifact instead; link each phase to `docs/checkpoints/LOG.md`. |
| 5 | `docs/BUILDING.md` | Documents only `scripts/build-iso.sh`, the repack path ADR-0002 §1 explicitly retires, while `iso/` (the live-build tree added at HEAD) is undocumented. Anyone following this file builds the wrong thing. | Rewrite around `iso/` + `make iso`; keep `scripts/build-iso.sh` in a clearly labelled "v1 fallback reference" section as ADR-0002 §Consequences requires. |
| 6 | `docs/roadmap/milestones.md` | Claims "kept canonical" status via `README.md:966`, is absent from the MkDocs nav, marks ISO builder / GTK4 / manifest signing ✅ Done against `docs/AUDIT.md`, schedules v1.0.0 after v1.4.0, and ticks "pip-audit clean" for a step that does not exist in CI. | Do not rewrite — archive (see §9). If any part survives, fold the M20–M29 forward-looking rows into `docs/ROADMAP.md` as `I`-phase items and drop the M numbering. |
| 7 | `docs/plan/project-plan.md` | 15,944 bytes claiming to be the "single source of truth for scope", last updated March 2026, describing the container manager as dry-run-only and GTK4 as not started. Its M1–M17 series collides with two other M series. | Extract three things, then archive the rest: the Ubuntu base-OS rationale table (→ `ADR-0001`), the risk register (→ new `docs/RISKS.md`), the success-criteria KPI table (→ `docs/ROADMAP.md`). |
| 8 | `docs/installation/guide.md` | Tells users to download a released ISO and `.deb` that do not exist, directly contradicting `docs/INSTALL.md` in the same docs tree. A user following it will fail and file an issue. | Merge into `docs/INSTALL.md`, keeping the troubleshooting table. Until an artifact ships, the guide must open with the "no published artifact" statement. |
| 9 | `docs/contributing.md` | Duplicate of `CONTRIBUTING.md` carrying the 308-test and "coverage must be >= 95%" numbers, the latter contradicting the real 70% gate. | Replace the body with a MkDocs snippet include of root `CONTRIBUTING.md`. |
| 10 | `docs/architecture/overview.md` | Header line asserts "v1.1.0 \| 228 tests passing \| 87% coverage" on the document developers read first for design. | Delete the status line entirely. Architecture docs should carry no release metrics. |
| 11 | `docs/business/vision-mission.md`, `docs/product/features.md` | Both publish "Test Coverage ≥ 90% / **95%**" and a dry-run latency as a P95 result. | Replace the "current" column with "not independently measured" or the dry-run label used at `README.md:394`. |
| 12 | `docs/architecture/supply-chain.md` | Marks Ed25519 signing and digest pinning "✅ Done" while `README.md:214` and `docs/ROADMAP.md:67` both say enforcement remains. Security readers trust this file. | Adopt the three-state legend from `README.md` (✅ shipped / 🧪 experimental / ⏳ planned) and move signing to 🧪. |
| 13 | `docs/mobile/companion-api.md` | References a `mobile/` directory that does not exist. | Delete the Flutter scaffold paragraph; keep the WebSocket protocol reference, which is accurate. |
| 14 | `docs/re/TARGET-REGISTER.md` | Lists S5–S8 as "not started" while the four finding documents exist and are complete. The register is behind its own evidence. | Update the four status cells and link each to its finding file. |
| 15 | `docs/ui-ux/gate-menu.md` | Good document, but its `M1`–`M14` IDs collide with two other M series and are already mis-cited by ADR-0002 and two RE findings. | Renumber to `GM-01`–`GM-14` and fix the four citing lines listed in §2.2. |

---

## 9. Docs to delete or archive (ordered)

Nothing in this list was touched by this review. "Archive" means move under `docs/archive/` with a header stating the date it stopped being current.

| # | Document | Bytes | Action | Reason |
|---|---|---|---|---|
| 1 | `Gate-OS-README.md` | 10,053 | **Delete** | Superseded by `README.md` 15 months ago. 12 broken links, a `via.placeholder.com` logo with a "replace with actual logo" comment, and a `build-passing` badge with an empty href. Nothing here is not better said in `README.md`. |
| 2 | `docs/changelog.md` | 4,286 | **Delete**, replace with an include of `CHANGELOG.md` | Invents a 1.x release history (`[1.0.0] — 2025-09-01`) that contradicts the root changelog's `0.0.1 — 2025-08-24`. Two changelogs with zero overlapping entries is worse than one incomplete changelog. |
| 3 | `docs/roadmap/milestones.md` | 4,473 | **Archive** | Fourth competing plan; `README.md:966` wrongly calls it canonical. See §8 row 6. |
| 4 | `docs/plan/project-plan.md` | 15,944 | **Archive** after extracting 3 sections | Largest stale document in the repo; claims a title that `docs/ROADMAP.md` now holds. |
| 5 | `project-template/` (10 files, 9,683 B) | 9,683 | **Delete** the tree | Generic backend/frontend web-project scaffolding from `89f9f9d` (2025-08-23). Gate-OS is not that shape. Referenced only by `Gate-OS-README.md`, itself row 1. The 8 images it is supposed to host were never added. |
| 6 | `docs/checkpoints/CHECKPOINT-0..6.md` + `docs/ai-workspace/CHECKPOINT-A.md` | 13,287 | **Archive**, consolidate into `docs/checkpoints/LOG.md` | Eight orphaned reports in two folders with two numbering styles; status duplicated by `docs/ROADMAP.md` checkboxes that do not link to them. |
| 7 | `docs/README.md` | 2,040 | **Delete** | `status: Draft`, `last-updated: 2025-08-23`, signed "Date: July 2025", lists "Planned Additions" (`/rfcs/` folder, environment manifest schema) that shipped long ago. Still linked from `README.md:60` and the docs badge at `README.md:15`; repoint both at `docs/index.md`. |
| 8 | `docs/release-checklist.md` | 2,953 | **Delete** after merging into `docs/release/release-checklist.md` | Two release checklists; this one asserts a 95% coverage gate that CI does not enforce. |
| 9 | `docs/extensions/plugin-development.md` | 1,660 | **Delete** after repointing `README.md:294` | Thinner duplicate of `docs/plugins/plugin-guide.md`, which is the one in the nav. |
| 10 | `TEMPLATE.md` | 1,635 | **Delete** | "Ultra Cube Repository Template" boilerplate. Orphan: no Markdown file references it. |
| 11 | `CLAUDE.md` | 353 | **Delete** or gitignore | Cortex auto-memory artifact whose entire content is `_No session recorded yet._` / `_No decisions recorded yet._`. Same for `.cortex/working.md` and `.cortex/decisions.md`, both also empty. Generated session state does not belong in version control. |
| 12 | `docs/roadmap/0.0.5-plan.md` | 2,007 | **Archive** | Draft plan for a release tagged 15 months ago (target date 2025-09-07, status "Draft"). Orphan. |
| 13 | `docs/release/v1.0.0-beta.md` | 4,288 | **Archive** | Release notes for a tag that exists but describes a "complete, integrated platform" and ARM64 support that `docs/AUDIT.md` and ADR-0001 both contradict. Keep for history, remove from the nav's "Release Notes" section until it is corrected. |
| 14 | `docs/ui-ux/desktop-integration.md` | 689 | **Archive** | DDE integration draft; ADR-0002 §2 chose KDE Plasma. Same applies to `gateos_manager/ui/dde_panel.py` and `scripts/install-dde.sh` (code, out of scope for this review, but flagged). |
| 15 | `docs/environments/security.md` | 895 | **Archive** | 895-byte stub, not in nav, superseded by `docs/architecture/UPSTREAM.md`. |
| 16 | `docs/stakeholders/team.md` | 1,161 | **Archive** | Stub, not in nav, not maintained since 2025-08-23. |
| 17 | `scripts/_write_docs.py` | — | **Delete** (code, flagged for completeness) | `"""Temporary script to write stub doc content."""` — a committed doc generator is a likely origin of several stub documents above. |

Total removable or archivable documentation: **~69 KB across 39 files** (including the 10-file `project-template/` tree and the 8 checkpoint reports), with zero loss of unique information.

---

## 10. Proposed single-source-of-truth document set (8 documents)

Every other document must either be reference material owned by one of these eight, or be deleted.

| # | Document | Owns | Must never contain | Replaces |
|---|---|---|---|---|
| 1 | `README.md` (cut to ~12 KB) | Product pitch, honest status paragraph, three install entry points as links, quick start, license, attribution | Phase tables, roadmap tables, test counts, coverage numbers, env-var reference, glossary | `Gate-OS-README.md`, `docs/index.md` status table, README's own two roadmap tables |
| 2 | `docs/ROADMAP.md` | The only phase plan. Defines `I0`–`I9`, one checkbox per gate, evidence link per checkbox | Any absolute test or coverage number | `TODO.md`, `docs/plan/project-plan.md`, `docs/roadmap/milestones.md`, `docs/roadmap/0.0.5-plan.md` |
| 3 | `docs/AUDIT.md` | The claims-vs-reality table. Every public claim either appears here with evidence or is removed from the docs | Forward-looking plans | This review's §3 and §6 fold into it |
| 4 | `CHANGELOG.md` | The only version history. A version exists when a tag exists | Duplicated phase narratives | `docs/changelog.md`, `docs/release/v1.0.0-beta.md` |
| 5 | `docs/architecture/INTEGRATION.md` | The layered model, interfaces, manifest v2 contract, failure modes, timing **targets** | Status claims about what is shipped | `docs/architecture/overview.md` status header, `docs/architecture/supply-chain.md` status column |
| 6 | `docs/BUILDING.md` (rewritten around `iso/`) + `docs/INSTALL.md` | Build and install procedure and its prerequisites, including the "no published artifact" statement | Marketing language, assumed releases | `docs/installation/guide.md`, `docs/index.md` quick-start tabs |
| 7 | `docs/decisions/` (ADR series, one global number sequence) | Every irreversible technical decision: base OS, build system, shell, installer, service naming | Progress tracking | `docs/re/decisions/0001-builder-backend.md` (renumbered into the series), scattered decisions in `project-plan.md` |
| 8 | `docs/checkpoints/LOG.md` (new, append-only) | One row per gate: phase, date, branch, commit, status, evidence link | Prose restating the roadmap | the 8 `CHECKPOINT-*.md` files |

Supporting material that stays but is explicitly **owned** by one of the eight: `docs/re/**` (owned by #2, must be added to the MkDocs nav), `docs/security/**` (owned by #3 for status, #5 for design), `docs/diagrams/**` (owned by #5), `docs/ui-ux/gate-menu.md` (owned by #5, IDs renumbered to `GM-nn`), `CONTRIBUTING.md` / `SECURITY.md` / `CODE_OF_CONDUCT.md` / `SUPPORT.md` (GitHub community health files, owned by nobody, kept at root), `.github/**` (agent tooling, already internally consistent).

### Three rules to keep the set from re-fragmenting

1. **No document states a number it did not compute.** Test counts and coverage come from a CI artifact or they are not published. The `coverage.svg` badge in `README.md:13` is broken today precisely because the number was asserted before the artifact existed.
2. **One ID namespace per concept.** `I0`–`I9` for phases, `ADR-nnnn` for decisions, `GM-nn` for Gate Menu requirements, `REQ-<area>-nnn` for requirements. The current `M13`-means-three-things situation has already produced four mis-citations (§2.2).
3. **Status lives in exactly two files.** `docs/ROADMAP.md` for what is planned, `docs/AUDIT.md` for what is true. Architecture, security, product and business documents describe design and intent and carry no ✅ columns.

---

## Appendix — commands used in this review

```powershell
# Repository state
git log -1 --format="%H %ad %s"; git status --porcelain; git rev-list --count HEAD; git tag --list
foreach ($t in (git tag --list)) { git log -1 --date=short --format='%ad %h %s' $t }

# Inventory and dates
Get-ChildItem . -Filter *.md -File
foreach ($d in @('docs','rfcs','.github','project-template')) { Get-ChildItem $d -Filter *.md -File -Recurse }
git ls-files '*.md' | ForEach-Object { git log -1 --date=short --format='%ad|%h' -- $_ }

# Versions
Get-Content pyproject.toml; Select-String -Path gateos_manager\__init__.py -Pattern '__version__'
Select-String -Path gateos_manager.egg-info\PKG-INFO -Pattern '^Version'

# Tests and coverage
python --version                      # unavailable on this host
(Get-ChildItem tests -Filter *.py -Recurse).Count
Select-String -Path $testFiles -Pattern '^\s*(async\s+)?def test_'
Select-String -Path .github\workflows\*.yml -Pattern 'cov|fail-under'
Test-Path coverage.svg, coverage.xml

# Manifests, profiles, ISO tree, units
Get-ChildItem examples -Recurse -File; Get-ChildItem profiles -Recurse -File
Get-ChildItem iso -Recurse -File; Get-ChildItem . -Recurse -Include *.service
Select-String -Path Makefile -Pattern '^[a-zA-Z_-]+:'

# Links and anchors
# relative links resolved per-file against the file's own directory
foreach ($m in [regex]::Matches($raw,'\]\(([^)\s]+)')) { Test-Path (Join-Path $dir $p) }
# anchors: GitHub slug rules applied to every ^#{1,6} heading, compared to every ](#...) target
# mkdocs nav: every ': <path>.md' value checked with Test-Path

# Orphan detection
# per docs/**.md: short path and basename matched against all 192 .md files + mkdocs.yml, excluding self

# Code debt
Select-String -Pattern 'TODO|FIXME|HACK|XXX|\bstub\b|stubbed|not implemented|NotImplemented|placeholder'

# Claims and naming
Select-String -Pattern 'production[- ]ready|enterprise[- ]grade|\d+% coverage|\d+ (passing|tests)|99(\.\d+)?%'
Select-String -Pattern 'Gata'; Select-String -Pattern 'GateOS' -CaseSensitive
Select-String -Pattern 'gateos-api\.service|gateos-manager\.service|gate-os-manager'
Select-String -Pattern '\bI(1[0-9]|[0-9])\b' -CaseSensitive; Select-String -Pattern '\bP(2[0-5]|1[0-9]|[0-9])\b' -CaseSensitive
Select-String -Pattern '\bM1[0-9]\b|\bM2[0-9]\b' -CaseSensitive
```

### Known limits of this review

| Limit | Effect |
|---|---|
| No Python interpreter on this host | The 403-test and 94%-coverage claims could not be confirmed or refuted by running the suite. Static counting gives 386 `def test_` functions plus 6 `parametrize` decorators. The finding stands regardless: six different test counts are published and none is backed by a committed artifact. |
| MkDocs not installed | `mkdocs build --strict` was not run, so MkDocs-internal link and anchor resolution is unverified beyond nav-target existence. `docs/ROADMAP.md` Phase 2 already lists this as an open checkpoint item. |
| `.github/` treated as groups | The 83 agent/prompt/skill files were inventoried by group, not line-audited. They are internally consistent and recently committed; a line audit is low value today. |
| Content quality not assessed | This review judges currency, consistency and verifiability. It does not judge whether an accurate document is well written. |
