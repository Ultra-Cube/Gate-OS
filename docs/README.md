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

# Gate-OS documentation index

This folder holds the documentation for Gate-OS, an Ubuntu-based Linux environment manager that switches one workstation between development, gaming, design, media and security profiles. The documents cover installing and building the ISO, the plan of record and verified status, architecture and design, decisions, security, APIs, the research programme and the project's business and governance material.

Start with [INSTALL.md](INSTALL.md) to try the ISO, [BUILDING.md](BUILDING.md) to build it, [ROADMAP.md](ROADMAP.md) for the plan of record and [AUDIT.md](AUDIT.md) for the verified state. The published release is [v2.0.0-alpha.1](https://github.com/Ultra-Cube/Gate-OS/releases/tag/v2.0.0-alpha.1).

Status values: **Current** (maintained and matches the repository), **Reference** (stable background or specification), **Planned** (proposal or draft not yet delivered), **Historical** (a dated record kept as evidence), **Superseded** (replaced, kept for history).

This index lists every file under `docs/` except this one. The published site uses [index.md](index.md) as its home page.

## Start here

| Document | What it covers | Status |
| --- | --- | --- |
| [INSTALL.md](INSTALL.md) | Downloading, verifying, booting and installing the v2.0.0-alpha.1 ISO. | Current |
| [BUILDING.md](BUILDING.md) | Building the ISO with live-build from the `iso/` tree. | Current |
| [ROADMAP.md](ROADMAP.md) | The plan of record for the programme. | Current |
| [AUDIT.md](AUDIT.md) | The verified state of the repository, with security work and CI evidence. | Current |
| [AUDIT-ATTRIBUTION.md](AUDIT-ATTRIBUTION.md) | Attribution footer, commit-hook, identity, and licensing audit with remaining gates. | Current |
| [architecture/overview.md](architecture/overview.md) | How the manager, switch engine and ISO fit together. | Reference |
| [contributing.md](contributing.md) | How to set up, test and submit changes. | Current |

## Getting started and install

| Document | What it covers | Status |
| --- | --- | --- |
| [index.md](index.md) | Home page of the published site, with the project pitch and links into the docs. | Current |
| [INSTALL.md](INSTALL.md) | Downloading, verifying, booting and installing the v2.0.0-alpha.1 ISO. | Current |
| [installation/guide.md](installation/guide.md) | Short pointer that replaces an older guide and sends readers to INSTALL.md. | Current |
| [getting-started/quickstart.md](getting-started/quickstart.md) | Running the manager from a source checkout with the CLI. | Reference |
| [getting-started/configuration.md](getting-started/configuration.md) | The environment variables that control runtime behaviour, checked against the source. | Reference |

## Building and testing

| Document | What it covers | Status |
| --- | --- | --- |
| [BUILDING.md](BUILDING.md) | Building the ISO with live-build from the `iso/` tree. | Current |
| [INSTALL-TEST.md](INSTALL-TEST.md) | The QEMU script that installs the ISO to a blank disk and boots that disk alone. | Current |
| [GATE-MENU-EVIDENCE.md](GATE-MENU-EVIDENCE.md) | The serial diagnostic that shows whether the Gate Menu plasmoid is installed and loaded. | Current |
| [AUDIT-MENUS.md](AUDIT-MENUS.md) | Current menu implementation, ISO evidence, and remaining verification gaps. | Current |
| [release-checklist.md](release-checklist.md) | The checklist to complete for every release, including signing, SBOM and installation checks. | Current |
| [release/release-checklist.md](release/release-checklist.md) | The older pre-tag checklist to run before `scripts/release.sh`. | Historical |
| [release/v1.0.0-beta.md](release/v1.0.0-beta.md) | Release notes for v1.0.0-beta dated 2026-03-05. | Historical |
| [operations/sbom-vulnerability.md](operations/sbom-vulnerability.md) | How CI generates an SBOM with Syft and scans it with Grype. | Reference |

## Plan and status

| Document | What it covers | Status |
| --- | --- | --- |
| [ROADMAP.md](ROADMAP.md) | The plan of record for the programme. | Current |
| [AUDIT.md](AUDIT.md) | The verified state of the repository, with security work and CI evidence. | Current |
| [plan/requirements.md](plan/requirements.md) | Requirements with IDs and Must, Should, Could, Won't-now priorities. | Reference |
| [roadmap/0.0.5-plan.md](roadmap/0.0.5-plan.md) | Draft plan for the 0.0.5 release with a tentative date of 2025-09-07. | Superseded |
| [checkpoints/LOG.md](checkpoints/LOG.md) | Append-only index of gate reviews, linking each checkpoint report. | Current |
| [checkpoints/CHECKPOINT-0.md](checkpoints/CHECKPOINT-0.md) | Phase 0 report: audit and ground truth. | Historical |
| [checkpoints/CHECKPOINT-1.md](checkpoints/CHECKPOINT-1.md) | Phase 1 report: installable Gate-OS alpha. | Historical |
| [checkpoints/CHECKPOINT-2.md](checkpoints/CHECKPOINT-2.md) | Phase 2 report: project identity and documentation. | Historical |
| [checkpoints/CHECKPOINT-3.md](checkpoints/CHECKPOINT-3.md) | Phase 3 report: the integration specification. | Historical |
| [checkpoints/CHECKPOINT-4.md](checkpoints/CHECKPOINT-4.md) | Phase 4 report: concept UI design. | Historical |
| [checkpoints/CHECKPOINT-5.md](checkpoints/CHECKPOINT-5.md) | Phase 5 report: offline Ultra AI prototype. | Historical |
| [checkpoints/CHECKPOINT-6.md](checkpoints/CHECKPOINT-6.md) | Phase 6 report: security hardening baseline. | Historical |
| [checkpoints/CHECKPOINT-I1.md](checkpoints/CHECKPOINT-I1.md) | I1 report: live ISO boots and security defaults enforce, install proof pending. | Historical |
| [checkpoints/CHECKPOINT-I3.md](checkpoints/CHECKPOINT-I3.md) | I3 report: scripted install proof passes and the Gate Menu is packaged. | Historical |
| [checkpoints/CHECKPOINT-PR19-CONTINUATION.md](checkpoints/CHECKPOINT-PR19-CONTINUATION.md) | PR #19 continuation: attribution, QML fix, DDE gate, footers, and remaining evidence. | Historical |
| [review/EXECUTION-PLAN.md](review/EXECUTION-PLAN.md) | Multi-agent work division for an ISO that boots unattended in CI and installs with Calamares. | Reference |
| [review/ISO-READINESS.md](review/ISO-READINESS.md) | Static review of ISO pipeline readiness at the I1 commit. | Historical |
| [review/CODE-REVIEW.md](review/CODE-REVIEW.md) | Code and security review of the repository. | Historical |
| [review/DOCS-REVIEW.md](review/DOCS-REVIEW.md) | Consolidated audit of documentation accuracy against the repository. | Historical |
| [review/BRANCH-REVIEW.md](review/BRANCH-REVIEW.md) | Forensic review of the repository's branches. | Historical |
| [review/BRANCH-CLEANUP.md](review/BRANCH-CLEANUP.md) | Record of the 2026-11-30 remote branch cleanup, with SHAs for restoring branches. | Historical |
| [review/GATE-MENU-PLAN.md](review/GATE-MENU-PLAN.md) | Implementation plan for the Gate Menu and shell UI. | Planned |

## Architecture and design

| Document | What it covers | Status |
| --- | --- | --- |
| [architecture/overview.md](architecture/overview.md) | How the manager, switch engine and ISO fit together. | Reference |
| [architecture/environments.md](architecture/environments.md) | Environments defined as YAML manifests for services, containers, hardware and security policy. | Reference |
| [architecture/switch-engine.md](architecture/switch-engine.md) | The transactional switch pipeline with automatic rollback. | Reference |
| [architecture/INTEGRATION.md](architecture/INTEGRATION.md) | Integration specification for the manager prototype and the target installable system. | Reference |
| [architecture/UPSTREAM.md](architecture/UPSTREAM.md) | Matrix of intended upstream components, not a promise that each is bundled. | Planned |
| [architecture/supply-chain.md](architecture/supply-chain.md) | Supply chain and integrity controls, with milestone labels that are plans. | Planned |
| [architecture/schemas/environment-manifest.schema.yaml](architecture/schemas/environment-manifest.schema.yaml) | Draft schema (0.1.0) for environment manifests. | Planned |
| [diagrams/README.md](diagrams/README.md) | Index of the Mermaid architecture diagrams. | Reference |
| [diagrams/system-architecture.md](diagrams/system-architecture.md) | Layered component overview at the C4 container level. | Reference |
| [diagrams/env-switch-sequence.md](diagrams/env-switch-sequence.md) | Sequence from the user's action to a live environment. | Reference |
| [diagrams/module-boundaries.md](diagrams/module-boundaries.md) | Dependencies between the internal `gateos_manager` modules. | Reference |
| [diagrams/api-flow.md](diagrams/api-flow.md) | REST and WebSocket request and response flows of the Control API. | Reference |
| [design/README.md](design/README.md) | Explains the concept design files for the Steel Gate shell, which are not product screenshots. | Reference |
| [design/index.html](design/index.html) | HTML gallery of the concept designs. | Reference |
| [design/mockup.css](design/mockup.css) | Stylesheet for the concept mockups. | Reference |
| [design/tokens.css](design/tokens.css) | Design tokens as CSS custom properties. | Reference |
| [design/tokens.json](design/tokens.json) | Source design tokens: colours, fonts and spacing. | Reference |
| [ui-ux/branding.md](ui-ux/branding.md) | UI, UX and branding guidelines. | Reference |
| [ui-ux/gate-menu.md](ui-ux/gate-menu.md) | Proposed Gate Menu component phases that the v2.0 plan lacked. | Planned |
| [ui-ux/desktop-integration.md](ui-ux/desktop-integration.md) | DDE upstream, package-source, licensing, and disposable-session proof-of-concept gates; not an installation guide. | Blocked pending verified package source |

## Decisions

| Document | What it covers | Status |
| --- | --- | --- |
| [decisions/ADR-0001-ubuntu-wayland-installer.md](decisions/ADR-0001-ubuntu-wayland-installer.md) | Chooses Ubuntu LTS, a Wayland session and the installer boundary for the Phase 1 alpha. | Reference |
| [decisions/ADR-0002-i0-base-stack.md](decisions/ADR-0002-i0-base-stack.md) | Chooses live-build, the KDE Plasma shell and Calamares as the base stack. | Reference |
| [decisions/ADR-0003-gate-menu-shell.md](decisions/ADR-0003-gate-menu-shell.md) | Records the deployed Plasma/QML host, inert menu data, and browse-versus-switch contract. | Reference |
| [re/decisions/0001-builder-backend.md](re/decisions/0001-builder-backend.md) | Provisional decision on the Craft Anything builder backend for the research programme. | Reference |

## Environments

| Document | What it covers | Status |
| --- | --- | --- |
| [environments/manifest-authoring.md](environments/manifest-authoring.md) | Writing declarative YAML or JSON manifests for environment roles. | Reference |
| [environments/security.md](environments/security.md) | The security environment: a curated Kali-style toolset in isolated containers. | Planned |

## Security

| Document | What it covers | Status |
| --- | --- | --- |
| [security/overview.md](security/overview.md) | The layered security model across manifests, API, containers, plugins and hardware profiles. | Reference |
| [security/threat-model.md](security/threat-model.md) | Threats and controls, marking which controls exist as code and tests. | Reference |
| [security/apparmor.md](security/apparmor.md) | Per-environment security policy through a capability allowlist and AppArmor stubs. | Reference |
| [security/capability-policy.md](security/capability-policy.md) | Draft allowlist validation for environments in the security category. | Planned |
| [security/signing.md](security/signing.md) | Ed25519 signing and verification of environment manifests. | Reference |
| [LICENSES-AND-THIRD-PARTY.md](LICENSES-AND-THIRD-PARTY.md) | Register of third-party components, which is a release gate for licences. | Current |

## API, plugins, observability, OTA and mobile

| Document | What it covers | Status |
| --- | --- | --- |
| [api/control-api.md](api/control-api.md) | The local Control API for listing environments and triggering switches. | Reference |
| [mobile/companion-api.md](mobile/companion-api.md) | The Android companion app that monitors and controls Gate-OS over the local network. | Planned |
| [plugins/plugin-guide.md](plugins/plugin-guide.md) | Writing plugins that register entry points under `gateos.plugins` to hook environment switches. | Reference |
| [extensions/plugin-development.md](extensions/plugin-development.md) | Earlier short guide to the `pre_switch`, `post_switch` and `shutdown` hooks. | Superseded |
| [observability/metrics.md](observability/metrics.md) | The Prometheus metrics for switches, API requests and system state. | Reference |
| [observability/otlp.md](observability/otlp.md) | The built-in OTLP/HTTP JSON exporter for traces and logs. | Reference |
| [ota/how-it-works.md](ota/how-it-works.md) | Checking GitHub Releases for a newer version and staging the package. | Reference |
| [ota/schedule-apply.md](ota/schedule-apply.md) | Scheduling a staged update to install at the next API service start. | Reference |

## AI-native and AI workspace

| Document | What it covers | Status |
| --- | --- | --- |
| [ai-native/SPEC.md](ai-native/SPEC.md) | Contract between Gate-OS and Ultra AI: proposals are untrusted data routed through local policy. | Reference |
| [ai-workspace/README.md](ai-workspace/README.md) | Overview of the repository-shared Copilot workspace created for the Steel Gate overhaul. | Reference |
| [ai-workspace/PROTOCOL.md](ai-workspace/PROTOCOL.md) | The protocol for agent work: one outcome, one accountable owner. | Reference |
| [ai-workspace/mcp.md](ai-workspace/mcp.md) | MCP server configuration and trust rules. | Reference |
| [ai-workspace/RE-BUNDLE.md](ai-workspace/RE-BUNDLE.md) | The reusable reverse-engineering bundle to copy into other Ultra Zone repositories. | Reference |
| [ai-workspace/CHECKPOINT-A.md](ai-workspace/CHECKPOINT-A.md) | Checkpoint A report that authorized Phase 0 of the AI workspace. | Historical |

## Research (reverse engineering)

| Document | What it covers | Status |
| --- | --- | --- |
| [re/TARGET-REGISTER.md](re/TARGET-REGISTER.md) | Register that classifies every study target before any tool touches it. | Reference |
| [re/TOOLCHAIN.md](re/TOOLCHAIN.md) | The pinned Craft Anything toolchain record. | Reference |
| [re/tool-inventory.md](re/tool-inventory.md) | The Craft Anything command inventory at v0.6.1. | Reference |
| [re/tool-verification.md](re/tool-verification.md) | Known-answer tests of each tool, run on 2026-11-26 and 2026-11-27. | Historical |
| [re/evidence/capabilities.json](re/evidence/capabilities.json) | Capture of the analysis engines available in the clean-room setup. | Historical |
| [re/evidence/tool-inventory.json](re/evidence/tool-inventory.json) | Full JSON capture of the Craft Anything commands. | Historical |
| [re/evidence/captures/meqly-tokens.json](re/evidence/captures/meqly-tokens.json) | Design-token capture from the Meqly web OS study. | Historical |
| [re/evidence/captures/w93-tokens.json](re/evidence/captures/w93-tokens.json) | Design-token capture from the Windows93 study. | Historical |
| [re/findings/s1-web-os-simulators.md](re/findings/s1-web-os-simulators.md) | S1: open-source web OS simulators. | Historical |
| [re/findings/s2-closed-web-os-sims.md](re/findings/s2-closed-web-os-sims.md) | S2: clean-room UX study of closed web OS simulators. | Historical |
| [re/findings/s3-mint-22-cinnamon-iso.md](re/findings/s3-mint-22-cinnamon-iso.md) | S3: the Linux Mint 22 Cinnamon ISO as a reference. | Historical |
| [re/findings/s4-calamares-branding.md](re/findings/s4-calamares-branding.md) | S4: Calamares branding and configuration examples. | Historical |
| [re/findings/s5-kodi-shell.md](re/findings/s5-kodi-shell.md) | S5: Kodi as a media shell and external app launcher. | Historical |
| [re/findings/s6-edex-ui-fork.md](re/findings/s6-edex-ui-fork.md) | S6: xDEX-UI, the maintained eDEX-UI fork. | Historical |
| [re/findings/s7-waydroid.md](re/findings/s7-waydroid.md) | S7: Waydroid integration. | Historical |
| [re/findings/s8-odoo-business.md](re/findings/s8-odoo-business.md) | S8: Odoo Community deployment for the Business environment. | Historical |
| [re/findings/s9-gateos-v1-builder.md](re/findings/s9-gateos-v1-builder.md) | S9: deep inspection of the Gate-OS v1 builder output. | Historical |
| [re/findings/s10-shell-customization.md](re/findings/s10-shell-customization.md) | S10: shell customization surfaces in Plasma, GNOME and COSMIC. | Historical |

## Internationalization

| Document | What it covers | Status |
| --- | --- | --- |
| [i18n/ARABIC-GLOSSARY.md](i18n/ARABIC-GLOSSARY.md) | English to Arabic glossary for the menus, Gate Menu plasmoid and web simulator. | Reference |

## Product, business, legal, stakeholders and contribution

| Document | What it covers | Status |
| --- | --- | --- |
| [product/features.md](product/features.md) | Product and feature specifications. | Reference |
| [business/vision-mission.md](business/vision-mission.md) | The vision and mission of Gate-OS. | Reference |
| [business/market-analysis.md](business/market-analysis.md) | Assessment of the multi-environment Linux market. | Reference |
| [legal/licensing.md](legal/licensing.md) | Legal, licensing and compliance notes. | Reference |
| [stakeholders/team.md](stakeholders/team.md) | Stakeholders and team. | Reference |
| [contribution/governance.md](contribution/governance.md) | Contribution rules and project governance. | Reference |
| [contributing.md](contributing.md) | How to set up, test and submit changes. | Current |
| [attribution/README.md](attribution/README.md) | How maintainer commit attribution hooks and CI work. | Current |
| [attribution/IDENTITIES.md](attribution/IDENTITIES.md) | Verified GitHub identity and credit records. | Current |

## Archive

Everything here is superseded. These files are kept for history and are not part of the published site. Use [ROADMAP.md](ROADMAP.md) as the plan of record.

| Document | What it covers | Status |
| --- | --- | --- |
| [archive/Gate-OS-README.md](archive/Gate-OS-README.md) | The old top-level project README. | Superseded |
| [archive/docs/changelog.md](archive/docs/changelog.md) | The old changelog in Keep a Changelog format. | Superseded |
| [archive/docs/plan/project-plan.md](archive/docs/plan/project-plan.md) | The old project plan and tracker. | Superseded |
| [archive/docs/roadmap/milestones.md](archive/docs/roadmap/milestones.md) | The old roadmap and milestones, last updated 2026-03-05. | Superseded |
