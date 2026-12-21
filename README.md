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

# Gate-OS

<div align="center">

![Gate-OS logo](assets/logo.svg)

**One open-source Linux workstation that changes shape: gaming, development, design, media, security and business environments on a single Ubuntu 24.04 base.**

[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](LICENSE)
[![CI](https://github.com/Ultra-Cube/Gate-OS/actions/workflows/ci.yml/badge.svg)](https://github.com/Ultra-Cube/Gate-OS/actions/workflows/ci.yml)
[![Release](https://img.shields.io/badge/pre--release-v2.0.0--alpha.2-orange.svg)](https://github.com/Ultra-Cube/Gate-OS/releases)
[![Docs](https://img.shields.io/badge/docs-index-brightgreen.svg)](docs/README.md)

</div>

---

## Download

**[Gate-OS v2.0.0-alpha.2](https://github.com/Ultra-Cube/Gate-OS/releases/tag/v2.0.0-alpha.2)** is the current **developer pre-release**: all releases are on the [Releases page](https://github.com/Ultra-Cube/Gate-OS/releases). It is for people who want to try Gate-OS and work on it, not for daily use.

> **Use alpha.2, not alpha.1.** On a virtual machine without a GPU (QEMU std VGA, VirtualBox without 3D), alpha.1 shows a black screen after boot. alpha.2 fixes this, and CI now fails any image whose desktop is not drawn. Details in the [CHANGELOG](CHANGELOG.md).

Release assets:

- `gate-os-<version>-amd64.iso` (about 1.8 GiB)
- `SHA256SUMS`, and `<iso>.sha256`
- the SPDX SBOM (`*.spdx.json`)
- the package list (`*.packages`)

The SHA-256 of each ISO is in its `SHA256SUMS` and in the release notes.

Verify the download before you boot it.

Linux or macOS, with the ISO and `SHA256SUMS` in the same folder:

```bash
sha256sum -c SHA256SUMS --ignore-missing
```

Windows PowerShell:

```powershell
Get-FileHash .\gate-os-2.0.0-alpha.2-amd64.iso -Algorithm SHA256
# Compare the Hash value with the line in SHA256SUMS
```

Then follow [docs/INSTALL.md](docs/INSTALL.md) to boot it in QEMU or VirtualBox, write it to a USB stick, and install it.

**Read the limits first:**

- **Not GPG-signed.** No release key exists yet. `SHA256SUMS` detects a damaged download. It does not prove who built the image.
- **No Secure Boot.** The GRUB binary is unsigned. Turn Secure Boot off in the firmware settings.
- **The Calamares GUI installer is untested.** It has never run end to end. Use a VM or a disk you can wipe.
- **Real hardware is untested.** Only QEMU with BIOS and OVMF (UEFI) has been tried. The proprietary NVIDIA driver is not included.
- **The environment container images are placeholders.** Switching an environment applies its profile and services, but there is no real workload yet.

## Screenshots

These are real screenshots, taken by the CI boot proof inside QEMU (no GPU, software rendering) and kept in `docs/images/`. They are not mockups.

| The live desktop (Plasma, Wayland) | The Gate Menu, opened with Meta+Alt+G |
|---|---|
| ![Gate-OS live desktop](docs/images/live-desktop.png) | ![Gate Menu open on the Everyday environment](docs/images/gate-menu-open.png) |

The boot proof now fails if the desktop is not drawn. Before that check existed, v2.0.0-alpha.1 passed every boot marker while showing [a black screen](docs/images/black-screen-before-fix.png) on machines without a GPU; see the CHANGELOG entry for 2.0.0-alpha.2.

## Documentation

The documentation index is [docs/README.md](docs/README.md). Main documents:

| Topic | Link |
|---|---|
| Documentation index | [docs/README.md](docs/README.md) |
| Install, verify and boot the ISO | [docs/INSTALL.md](docs/INSTALL.md) |
| Build the ISO | [docs/BUILDING.md](docs/BUILDING.md) |
| Scripted install test | [docs/INSTALL-TEST.md](docs/INSTALL-TEST.md) |
| Plan versus reality, every phase with status | [plane-stauts.md](plane-stauts.md) |
| Roadmap (plan of record) | [docs/ROADMAP.md](docs/ROADMAP.md) |
| Audit (what is verified) | [docs/AUDIT.md](docs/AUDIT.md) |
| Updates, drivers, add-on packages | [docs/updates.md](docs/updates.md), [docs/drivers.md](docs/drivers.md), [docs/packages.md](docs/packages.md) |
| Environment brand names | [docs/environments-brand-names.md](docs/environments-brand-names.md) |
| Deepin (dde-launcher) interface plan | [docs/design/deepin-interface.md](docs/design/deepin-interface.md) |
| Copyright banner tool | [docs/headers.md](docs/headers.md) |
| Changelog | [CHANGELOG.md](CHANGELOG.md) |
| Architecture | [docs/architecture/overview.md](docs/architecture/overview.md), [docs/architecture/INTEGRATION.md](docs/architecture/INTEGRATION.md) |
| Decisions (ADRs) | [ADR-0001](docs/decisions/ADR-0001-ubuntu-wayland-installer.md), [ADR-0002](docs/decisions/ADR-0002-i0-base-stack.md), [ADR-0003](docs/decisions/ADR-0003-gate-menu-shell.md) |
| Gate Menu evidence | [docs/GATE-MENU-EVIDENCE.md](docs/GATE-MENU-EVIDENCE.md) |
| Ultra AI contract | [docs/ai-native/SPEC.md](docs/ai-native/SPEC.md) |
| Third-party licenses | [docs/LICENSES-AND-THIRD-PARTY.md](docs/LICENSES-AND-THIRD-PARTY.md) |
| Security policy | [SECURITY.md](SECURITY.md) |

More entries are in [the full list](#documentation-map).

## Table of contents

- [Screenshots](#screenshots)
- [Status and evidence](#status-and-evidence)
- [What Gate-OS is](#what-gate-os-is)
- [Architecture](#architecture)
- [Environments](#environments)
- [Switching and cross-environment workflow](#switching-and-cross-environment-workflow)
- [Features](#features)
- [Stack](#stack)
- [Security](#security)
- [Ultra AI](#ultra-ai)
- [Control API](#control-api)
- [CLI reference](#cli-reference)
- [Observability](#observability)
- [OTA updates](#ota-updates)
- [Install options](#install-options)
- [Developer quick start](#developer-quick-start)
- [Configuration](#configuration)
- [Extensibility](#extensibility)
- [Project structure](#project-structure)
- [Development workflow](#development-workflow)
- [Roadmap](#roadmap)
- [Documentation map](#documentation-map)
- [Contributing](#contributing)
- [FAQ](#faq)
- [Glossary](#glossary)
- [License and trademarks](#license-and-trademarks)
- [Contact](#contact)

## Status and evidence

Gate-OS is an early open-source distribution project. Version `2.0.0a1` is a developer pre-release. Each row names its evidence.

| Question | Answer | Evidence |
|---|---|---|
| Is there a release? | Yes, developer pre-releases; the current one is v2.0.0-alpha.2. | [Releases page](https://github.com/Ultra-Cube/Gate-OS/releases) |
| Does it boot? | CI proves a live boot on BIOS and UEFI under QEMU. | [docs/AUDIT.md](docs/AUDIT.md) |
| Can it be installed to disk? | CI proves a scripted install to a virtual disk on BIOS and UEFI, then boots the installed disk on its own. The Calamares GUI has not been run. | [docs/INSTALL-TEST.md](docs/INSTALL-TEST.md) |
| Is the Gate Menu in the image? | Yes. In CI it opens with Meta+Alt+G and shows the seven environment icons, the tile groups and the bottom row, with no QML errors (screenshots below). The Calamares-installed system and RTL have not been checked visually. | [GATE-MENU-EVIDENCE.md](docs/GATE-MENU-EVIDENCE.md) |
| Are manifests signed? | Yes. The seven environment manifests are signed with the project key and the image enforces signatures. | [CHANGELOG.md](CHANGELOG.md) |
| Are images digest-pinned? | No. Digest pinning is still relaxed in the image because the example container images are placeholders. | [docs/AUDIT.md](docs/AUDIT.md) |
| Tests | 673 passed, 1 skipped. Coverage 93% (CI gate: 90%). | `make test-cov`, [tests/](tests/) |
| Is the release GPG-signed? | No. | [docs/INSTALL.md](docs/INSTALL.md) |
| Secure Boot? | Not supported. | [docs/INSTALL.md](docs/INSTALL.md) |
| Real hardware? | Not verified. | none |
| Container images | Placeholders. | [examples/environments/](examples/environments/) |

The Python manager also works on its own for development, without the ISO. See [Developer quick start](#developer-quick-start). Gate-OS is not claimed to be production-ready.

## What Gate-OS is

Most Linux distributions ship one edition per purpose and make you reboot or multi-boot to change roles. Gate-OS aims to ship **one adaptable edition** that changes shape at runtime through switchable **work environments**. A work environment is defined as code: a manifest, a container bundle and a resource profile. Switching is an API or CLI call that runs a pipeline with rollback, not a reinstall.

In one line: one OS install that becomes any workstation you need, predictably and safely.

### Four pillars

1. **Open source and free.** Every part is open and freely usable, modifiable and shareable (GPL-3.0-or-later, see [LICENSE](LICENSE)).
2. **Extensible.** Built to be adapted for many uses.
3. **One edition.** A single adaptable system, not a family of editions.
4. **Adaptive at runtime.** Switch environments without rebooting. This is the design goal; the switch pipeline is verified in dry-run and with mocked runtimes, not yet against real workloads.

### Work environments

Each environment is meant to be a complete sub-system with its own interface, tools, app menu, settings and resource profile: Everyday, Gaming, Development, Design, Media, Security and Business. Environments are assembled from existing open-source projects. Gate-OS connects them to the system, adds a unified interface and supporting software, and runs each one isolated from the others. See [Environments](#environments) for what exists today.

### Why it matters

| Problem today | Gate-OS approach |
|---|---|
| Multiple OS installs for gaming, development, design | Environment switching on one base install |
| Manual toolchain isolation | Declarative manifests and container encapsulation |
| Context-switching overhead | One command or API call to change roles |
| Configuration drift | Versioned, auditable, signed environment definitions |
| Security friction | Capability allowlists, policy gates and container confinement flags |

### Key differentiators

- Environment-as-Code schema, so switching is reproducible.
- Plugin hooks before and after a switch and at shutdown.
- Container runtime abstraction: podman, docker or dry-run.
- Structured telemetry with OTLP export.
- Ed25519-signed manifests, enforced by the image.
- A small core. Heavy environments are meant to arrive as opt-in, signed, digest-pinned packs instead of being baked into the base image (**Planned**).
- An optional local AI layer (Ultra AI) that proposes interface changes the user previews and can revert (**Planned**, offline mock contract only).

### Back to simple operating systems

Early operating systems were simple, before the flood of applications that overwhelm users or turn out to be malicious. Gate-OS aims to return to that simplicity: a small, extensible core where development focuses on libraries, tools and APIs, and the system adapts to the sources that feed the user's needs. Developers who want custom builds or their own variants get an open base to build them on.

## Architecture

```mermaid
flowchart TB
    subgraph Image["Live ISO (live-build, Ubuntu 24.04 noble, amd64)"]
        Boot["isolinux and GRUB boot chain"] --> Casper["casper live filesystem"]
        Casper --> Plasma["KDE Plasma session"]
        Plasma --> Menu["Gate Menu plasmoid in the panel"]
    end
    subgraph Manager["gateos-manager (Python)"]
        API["Control API (FastAPI)"] --> Switch["Switch orchestrator"]
        CLI["gateos CLI"] --> Switch
        Switch --> Manifest["Manifest loader and validator"]
        Switch --> Svc["Service manager (systemd)"]
        Switch --> Prof["Profile applicator"]
        Switch --> Ctr["Container manager (podman or docker)"]
        Switch --> Tel["Telemetry (logs, Prometheus, OTLP)"]
    end
    Menu -->|"HTTP and WebSocket"| API
    Ctr --> Envs["Environments: Everyday, Gaming, Development, Design, Media, Security, Business"]
    Manifest --> Sign["Ed25519 signature check and digest pins"]
```

### Layers

| Layer | Responsibility | Extensibility |
|---|---|---|
| Manifest schema | Defines environment intent | Versioned spec and validation |
| Switch orchestrator | Coordinates validation, services, containers and hooks, with best-effort rollback | Plugin lifecycle hooks |
| Container manager | Abstracts runtime differences and applies isolation flags | Additional runtimes (future) |
| Telemetry emitter | Logs, file sink and OTLP export | Export adapters |
| Security module | Capability allowlist, enforcement posture, signing, isolation flags | AppArmor and seccomp profiles |
| API server | Programmatic control and automation | OIDC and static token auth |
| Shell | Gate Menu plasmoid (KDE Plasma) in the image; GTK4 shell in the source tree | Per-environment `menu.json` |

Design detail: [docs/architecture/overview.md](docs/architecture/overview.md), [docs/architecture/INTEGRATION.md](docs/architecture/INTEGRATION.md), [docs/architecture/switch-engine.md](docs/architecture/switch-engine.md) and [docs/diagrams/system-architecture.md](docs/diagrams/system-architecture.md). The base-image decisions (live-build, KDE Plasma on Wayland with an X11 fallback, Calamares as installer) are in [ADR-0001](docs/decisions/ADR-0001-ubuntu-wayland-installer.md) and [ADR-0002](docs/decisions/ADR-0002-i0-base-stack.md).

## Environments

All seven manifests exist in `examples/environments/` and are signed (`*.yaml.sig`). Each has a Gate Menu definition under `menus/<env>/menu.json`. Container images are placeholders or mutable tags, and no environment workload is packaged into the ISO.

| Environment | Focus | Example tools named in the study | AppArmor profile | State |
|---|---|---|---|---|
| Everyday | Daily use | Android layer (Waydroid) | none | Manifest only. Waydroid is a study only. |
| Gaming | Performance | Steam, Lutris, Proton | `gateos-env-gaming` | Manifest only. GPU mode is a stub. |
| Development | Toolchains | VS Code, Docker, Kubernetes | `gateos-env-dev` | Manifest only. |
| Design | Creative work | GIMP, Blender, Krita | `gateos-env-design` | Manifest only. |
| Media | Production | Kodi, OBS | `gateos-env-media` | Manifest only. Kodi shell is a study only. |
| Security | Diagnostics and pentest | Kali toolset, Burp, nmap | `gateos-env-security` plus seccomp | Manifest only. One image path is a placeholder. |
| Business | Office and ERP | Odoo | none | Manifest only. Odoo is a study only. |

The tools column describes the intended environment content from the research findings in [docs/re/findings/](docs/re/TARGET-REGISTER.md), not shipped software. Authoring guide: [docs/environments/manifest-authoring.md](docs/environments/manifest-authoring.md). Overview: [docs/architecture/environments.md](docs/architecture/environments.md). Examples: [examples/README.md](examples/README.md).

## Switching and cross-environment workflow

A switch runs these steps:

1. Validate the target environment manifest, including its signature when the posture requires it.
2. Quiesce conflicting services.
3. Activate the container bundle and apply the profile.
4. Refresh the shell context.
5. Emit a telemetry event and a WebSocket broadcast.

If a step fails, the orchestrator rolls back on a best-effort basis. This is proven in dry-run and with mocked runtimes, not with real containers.

### Design to Media (Planned)

The design environment manifest sketches a hand-off: Blender writes renders to `~/GateOS/work/design/renders`, an `asset-export` helper in `examples/environments/design.yaml` detects new files, and a planned plugin (`publish_to_kodi`) refreshes the Kodi library so the Media environment shows the latest assets. Only the manifest side exists. The Kodi plugin is not written.

## Features

Legend: **Works** is implemented with tests. **Partial** works with limits. **Planned** has no implementation.

| Capability | State | Notes |
|---|---|---|
| Manifest loading and JSON-Schema validation | Works | `gateos validate` |
| Switch pipeline with best-effort rollback | Works in dry-run and with mocked runtimes | Not proven against real containers |
| Container runtime detection | Works | podman, then docker, then dry-run |
| Plugin hooks (`pre_switch`, `post_switch`, `shutdown`) | Works | Signatures verified against the host key directory. Hooks run in-process. |
| Telemetry (stdout, file, OTLP single and batch) | Works | |
| Control API with token or OIDC auth and rate limiting | Works | Fails closed when no credential is configured |
| Capability allowlist | Works | Applied to manifests in the `security` category |
| AppArmor profiles | Exist for five environments | dev, gaming, security, design, media. Not verified on a running system. |
| Seccomp profiles | Exist | `gateos-default.json` and `gateos-security.json` |
| Ed25519 manifest signing | Works | `gateos sign`, `verify`, `gen-keypair`. Enforced by the image. |
| Container isolation flags | Works in code | no-new-privileges, `cap-drop ALL`, read-only root with a noexec `/tmp`. Not verified on a running system. |
| Prometheus metrics | Works | `/metrics` on the Control API |
| WebSocket status stream | Works | `/ws/status`, authenticated |
| Mobile companion API | Partial | WebSocket API exists. No mobile client exists. See [docs/mobile/companion-api.md](docs/mobile/companion-api.md). |
| OTA update check and staged download | Partial | `gateos check-update` and `apply-update`. No rollback. |
| Live ISO (live-build) | Works in CI | `iso/`, BIOS and UEFI |
| Scripted install to a virtual disk | Works in CI | BIOS and UEFI |
| Gate Menu plasmoid in the panel | Works, seen in CI screenshots | Opens with Meta+Alt+G; seven menus; no QML errors. Tile actions and RTL not yet checked visually. |
| Calamares GUI installer | Untested | Config, branding and post-install hook exist in `iso/` |
| GTK4 and Libadwaita shell | Source only | `gateos_manager/ui`, extra `ui`. Headless mode: `GATEOS_UI_NO_DISPLAY=1`. Not the shell shipped in the ISO. |
| `.deb` package builder | Source only | `gateos_manager/packaging` has no production caller and no `.deb` is published |
| Image SBOM | Works | SPDX asset on the release page |
| GPG-signed release | Planned | No key exists |
| Secure Boot | Planned | Needs shim and a signed GRUB |
| Real-hardware matrix | Planned | |

## Stack

| Layer | Technology |
|---|---|
| Base | Ubuntu 24.04 LTS (noble), amd64 |
| Image build | live-build, Calamares installer (config only), casper |
| Desktop | KDE Plasma, Wayland session with X11 fallback |
| Shell | Gate Menu plasmoid (Plasma 5.27, Qt 5.15) |
| Manager | Python 3.10 or newer, FastAPI |
| Containers | podman or docker |
| Security | AppArmor, seccomp, Ed25519 signing |
| Metrics | Prometheus text format, no external dependency |
| Updates | GitHub Releases API |

## Security

Gate-OS is **not** claimed to be production-ready. Full detail: [docs/AUDIT.md](docs/AUDIT.md), [docs/security/overview.md](docs/security/overview.md), [docs/security/threat-model.md](docs/security/threat-model.md), [SECURITY.md](SECURITY.md). Report vulnerabilities through the process in `SECURITY.md`.

### Enforcement posture

`gateos_manager/security/posture.py` decides whether controls enforce. They enforce by default. `GATEOS_SECURITY_ENFORCE=0` relaxes them for local development, and every relaxation is logged once. In the enforcing posture:

- API authentication fails closed when no credential is configured, and read endpoints require authentication.
- OIDC bearer tokens use a pinned algorithm allowlist (default RS256), a required audience and a required issuer.
- Plugin signatures are verified.
- OTA updates are verified (SHA-256 and Ed25519).
- Containers get isolation flags and manifest resource limits.
- `switch_environment` requires manifest signatures and image digests.

The live image enforces manifest signatures. It still sets `GATEOS_REQUIRE_DIGESTS=0`, because the example images are placeholders and not digest-pinned.

### Capability allowlist

Manifests in the `security` category are checked against an allowlist. See [docs/security/capability-policy.md](docs/security/capability-policy.md).

### Container confinement

On by default in code: no-new-privileges, `--cap-drop ALL`, a read-only root filesystem with a `noexec` tmpfs `/tmp`, and `--memory`, `--cpus` and `--pids-limit` taken from the manifest. A manifest can opt out with `capAdd` or `readOnlyRootfs: false`. Source: `gateos_manager/security/isolation.py`. Not verified on a running system.

### AppArmor profiles

Located in `profiles/apparmor/`, one per environment:

| Profile | Environment |
|---|---|
| `gateos-env-dev` | Development |
| `gateos-env-gaming` | Gaming |
| `gateos-env-security` | Security |
| `gateos-env-design` | Design |
| `gateos-env-media` | Media |

Everyday and Business have no profile. Rules and loading: [docs/security/apparmor.md](docs/security/apparmor.md).

### Seccomp profiles

Located in `profiles/seccomp/`:

- `gateos-default.json`: baseline allowlist.
- `gateos-security.json`: extended set for the security environment.

### Manifest signing (Ed25519)

Keys live in `$GATEOS_KEY_DIR` (default `/etc/gateos/keys/`) as `signing.key` and `signing.pub`. The project public key is `keys/signing.pub`, and the image carries it at `/etc/gateos/keys/`. A test (`tests/test_signed_manifests.py`) fails when a manifest is edited without being re-signed.

```bash
# Generate a key pair (development and key rotation)
gateos gen-keypair --key-dir ./mykeys

# Sign a manifest; writes <manifest>.sig
gateos sign examples/environments/gaming.yaml --key-dir ./mykeys

# Verify (signature defaults to <manifest>.sig)
gateos verify examples/environments/gaming.yaml --sig examples/environments/gaming.yaml.sig --key-dir ./mykeys
```

Details: [docs/security/signing.md](docs/security/signing.md).

### Security model

| Aspect | Today | Planned |
|---|---|---|
| Auth | Static token (env or file) and OIDC bearer | mTLS, per-environment scopes |
| Capability policy | Allowlist validation | Policy bundles |
| Isolation | Container flags, AppArmor and seccomp profiles | Namespaces |
| Supply chain | Signed manifests, signed-manifest test, SBOM on the release | Digest-pinned images, provenance attestation, GPG-signed release |
| Secrets | Environment variables and token file | Vault or KMS integration |

### Static token

Resolution order: the first line of the file in `GATEOS_API_TOKEN_FILE`, then `GATEOS_API_TOKEN`, then OIDC if `GATEOS_OIDC_ISSUER` is set. The token is re-read on each request, so rotation needs no restart. The shipped systemd unit generates a token into `/var/lib/gateos/api.token` on first start.

```bash
gateos gen-token
export GATEOS_API_TOKEN="<token>"
# or store it in a file
gateos gen-token > ~/.config/gateos/token
export GATEOS_API_TOKEN_FILE=~/.config/gateos/token
```

## Ultra AI

[Ultra AI](https://github.com/Ultra-Cube/Ultra-AI) is the optional local AI layer. Gate-OS is designed to move away from the "install an app for everything" model. The AI connects to developer libraries and APIs and adapts the interface to what the user needs, building and connecting personal web apps on demand.

*Example:* a business owner who needs news, market status and stocks no longer browses many sites or installs many apps. Ultra AI uses unified accounts and APIs and presents everything in one interface shaped around that person. Generated interfaces would run sandboxed with least-privilege access, and the user can always pin or override the layout.

**Status: Planned.** Only an offline mock contract exists. Per [docs/ai-native/SPEC.md](docs/ai-native/SPEC.md):

- AI proposals are untrusted data. Gate-OS renders only approved native components and routes every action through local policy.
- The prototype supports `gateos.ui.v1` specs (dashboard, list and focus layouts with text, metric, list, calendar and status tiles), preview, accept and revert, and an in-memory audit log.
- It does not execute model code, connector calls, shell commands, filesystem operations or network requests.
- Connector manifests (`gateos.connector.v1`) must declare provider, auth method, scopes, privacy class and an Ed25519 payload digest. Secrets belong in the OS keyring, never in prompts or logs.
- Generated web apps are a **Target**: a sandboxed WebView with strict CSP, connector-only network allow-lists, per-app capability tokens and diffable stored code. This is not implemented.

The repository also contains `gateos_mcp/` and `ultra_ai_mcp/`, two MCP packages covered by the test suite. See [docs/ai-workspace/mcp.md](docs/ai-workspace/mcp.md).

## Control API

Start it with `gateos api` (default `127.0.0.1:8088`). Interactive docs are at `http://localhost:8088/docs`.

Authenticate with the `x-token` header, or with `Authorization: Bearer <token>` (static token or OIDC).

| Method and path | Auth | Purpose |
|---|---|---|
| `GET /environments` | Required | List environments (name and category) |
| `GET /environments/{name}` | Required | Full manifest of one environment |
| `POST /switch/{name}` | Required, rate-limited | Switch to an environment. Returns status, environment and correlation id. |
| `POST /auth/rotate-token` | Required | Rotate the static API token |
| `POST /shutdown` | Required | Flush telemetry and accept a shutdown request (for CI and tests) |
| `GET /metrics` | Required | Prometheus text metrics |
| `WS /ws/status` | Required | Real-time status stream |

When `GATEOS_API_RATE_LIMIT` is set, `/switch/{name}` returns `X-RateLimit-Limit`, `X-RateLimit-Remaining` and `X-RateLimit-Reset` headers and answers `429` over the limit. Without it, rate limiting is off. Send `x-correlation-id` to tag a request; the API generates one if absent, and it appears in logs and telemetry.

Reference: [docs/api/control-api.md](docs/api/control-api.md), [docs/diagrams/api-flow.md](docs/diagrams/api-flow.md).

### WebSocket status stream

Endpoint: `ws://<host>:8088/ws/status`. Send the token as the `token` query parameter or as an `Authorization: Bearer` header. Unauthenticated clients are closed with code `4401`.

| Message type | Direction | Description |
|---|---|---|
| `status` | Server to client | Sent on connect (`info: connected`, client count) |
| `switch_done` | Server to client | Broadcast after a switch, with the active environment |
| `pong` | Server to client | Reply to any client message, echoing it |

The message schema also defines `switch_start` and `error`. Full reference: [docs/mobile/companion-api.md](docs/mobile/companion-api.md).

```javascript
const ws = new WebSocket("ws://localhost:8088/ws/status?token=" + token);
ws.onmessage = (event) => {
  const msg = JSON.parse(event.data);
  console.log(msg.type, msg.active_env);
};
```

## CLI reference

`gateos` has these subcommands (source: `gateos_manager/cli.py`):

| Command | Purpose |
|---|---|
| `gateos validate <paths...>` | Validate one or more manifest files |
| `gateos api [--host H] [--port P] [--schema S]` | Run the Control API (defaults `127.0.0.1`, `8088`) |
| `gateos gen-token [--length N]` | Print a random API token |
| `gateos sign <manifest> [--key-dir D]` | Sign a manifest with the Ed25519 private key |
| `gateos verify <manifest> [--sig F] [--key-dir D]` | Verify a manifest signature |
| `gateos gen-keypair [--key-dir D]` | Generate an Ed25519 key pair (development and key rotation) |
| `gateos check-update [--feed URL] [--include-prerelease]` | Check GitHub Releases for a newer version |
| `gateos apply-update [--dry-run] [--yes]` | Stage an update. Dry-run by default; `--yes` downloads. |

## Observability

Structured JSON logs go to stdout. Add a file sink with `GATEOS_TELEMETRY_FILE`. Correlation ids are attached per request and emitted in logs and telemetry.

### Telemetry modes

- Immediate: stdout or file JSON lines (`GATEOS_TELEMETRY_ENABLED=1`).
- OTLP single: each event is POSTed individually (`GATEOS_TELEMETRY_OTLP_HTTP`).
- OTLP batch: a queue with size and interval flush and a drain at exit (`GATEOS_TELEMETRY_BATCH=1`).

See [docs/observability/otlp.md](docs/observability/otlp.md).

### Prometheus metrics

`GET /metrics` on the Control API (port 8088, authenticated). Metrics exposed:

| Metric | Type | Description |
|---|---|---|
| `gateos_switch_total` | Counter | Environment switches (labels `env`, `status`) |
| `gateos_switch_latency_seconds` | Gauge | Latest switch duration |
| `gateos_switch_latency_p99_seconds` | Gauge | Rolling P99 over the last 100 switches |
| `gateos_switch_latency_hist` | Histogram | Switch latency distribution |
| `gateos_active_environment` | Gauge | 1 for the active environment |
| `gateos_api_requests_total` | Counter | API requests (labels `method`, `path`, `status_code`) |
| `gateos_memory_delta_bytes` | Gauge | RSS change after the last switch |
| `gateos_build_info` | Gauge | Always 1, carries version labels |

Scrape example. Supply the token your API expects:

```yaml
scrape_configs:
  - job_name: gateos
    metrics_path: /metrics
    authorization:
      type: Bearer
      credentials: "<token>"
    static_configs:
      - targets: ["localhost:8088"]
```

A standalone metrics server is also available from code. Its default port is `GATEOS_METRICS_PORT` or `9090`:

```python
from gateos_manager.telemetry.prometheus import start_metrics_server
start_metrics_server(port=9090)
```

See [docs/observability/metrics.md](docs/observability/metrics.md).

## OTA updates

Gate-OS can check GitHub Releases for a newer version and stage a download. There is no rollback.

```bash
gateos check-update                       # check for updates
gateos check-update --include-prerelease  # include pre-releases
gateos apply-update                       # dry-run: checks the download URL only
gateos apply-update --yes                 # download and stage the update
```

Disable update checks with `GATEOS_UPDATE_DISABLE=1`. Verification follows the security posture. See [docs/ota/how-it-works.md](docs/ota/how-it-works.md).

## Install options

| Option | Status | Best for |
|---|---|---|
| A. ISO | **Available** (pre-release) | Trying Gate-OS in a VM, or on a disk you can wipe |
| B. Overlay on existing Ubuntu 24.04 | **Planned** | Keeping your current system |
| C. Manager only | **Available** from source | Developers and CI |

### Option A: ISO

1. Download and verify the ISO (see [Download](#download)).
2. Boot it in a VM, or write it to a USB stick (4 GB or more). Everything on the stick is erased.

   ```bash
   lsblk -o NAME,SIZE,MODEL,TRAN
   sudo dd if=gate-os-2.0.0-alpha.2-amd64.iso of=/dev/<your-usb-device> bs=4M status=progress conv=fsync
   sync
   ```

   On Windows use Rufus in DD Image mode or balenaEtcher.
3. QEMU example (BIOS). Remove `-enable-kvm` if the host has no KVM:

   ```bash
   qemu-system-x86_64 -m 4096 -smp 2 -enable-kvm \
     -cdrom gate-os-2.0.0-alpha.2-amd64.iso -boot d
   ```

4. The live session starts the Control API (`gateos-api.service`). Check it:

   ```bash
   systemctl status gateos-api.service
   ```

UEFI, VirtualBox, USB and troubleshooting steps are in [docs/INSTALL.md](docs/INSTALL.md). The default image omits `linux-firmware` to stay under the 3.0 GiB budget, so Wi-Fi and some GPUs may not work. Build with `--with-firmware` for broader hardware ([docs/BUILDING.md](docs/BUILDING.md)).

### Build the ISO yourself

Needs a Linux host with root, or a GitHub-hosted `ubuntu-24.04` runner. WSL2 is not supported. Full guide: [docs/BUILDING.md](docs/BUILDING.md).

```bash
bash iso/preflight.sh --verbose        # static checks, no root
sudo bash iso/build.sh --output dist/iso
```

Other helpers: `make iso-check`, `make iso`, `make qemu-boot ISO=path/to.iso` and `make qemu-boot-uefi ISO=path/to.iso`.

### Option B: Overlay on Ubuntu 24.04 (Planned)

The goal is to install the manager and its systemd unit on a running Ubuntu 24.04 system. This is not available. No `.deb` is published, and the builder in `gateos_manager/packaging` has no production caller. Until then use Option C. The unit file is `data/systemd/gateos-api.service`.

### Option C: Manager only

See the next section.

## Developer quick start

Requires Python 3.10 or newer, and Git. `podman` or `docker` is optional; without them the manager runs in dry-run mode.

```bash
git clone https://github.com/Ultra-Cube/Gate-OS.git
cd Gate-OS
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev,watch]"
make test
gateos --help
gateos validate examples/environments/dev.yaml
```

Extras (from `pyproject.toml`):

| Extra | Contents |
|---|---|
| `dev` | pytest, pytest-asyncio, pytest-cov, ruff, watchdog, coverage-badge |
| `watch` | `watchdog`, for manifest hot reload |
| `ui` | PyGObject (GTK4 and Libadwaita bindings) |

### Dry-run demo

Run the API in permissive mode with all runtime calls in dry-run. Never use these settings on a system you care about.

```bash
export GATEOS_SECURITY_ENFORCE=0
export GATEOS_CONTAINER_DRY_RUN=1 GATEOS_SYSTEMD_DRY_RUN=1 GATEOS_PROFILE_DRY_RUN=1
export GATEOS_API_TOKEN="$(gateos gen-token)"
gateos api &
curl -H "x-token: $GATEOS_API_TOKEN" http://localhost:8088/environments
curl -X POST -H "x-token: $GATEOS_API_TOKEN" http://localhost:8088/switch/dev
```

The API loads manifests from `examples/environments/` relative to the working directory, so start it from the repository root. More: [docs/getting-started/quickstart.md](docs/getting-started/quickstart.md).

## Configuration

All runtime behavior is set with environment variables. No config file is required. Reference: [docs/getting-started/configuration.md](docs/getting-started/configuration.md). Every variable below was found in the source.

### API and auth

| Variable | Purpose |
|---|---|
| `GATEOS_API_TOKEN` | Static API token |
| `GATEOS_API_TOKEN_FILE` | File whose first line is the token |
| `GATEOS_API_RATE_LIMIT` | Requests per window for `/switch`. Unset disables the limit. |
| `GATEOS_API_RATE_WINDOW` | Rate-limit window in seconds (default 60) |
| `GATEOS_API_URL` | Manager API base URL, used by clients |
| `GATEOS_WATCH_ENABLED` | `1` enables manifest watch and reload |
| `GATEOS_OIDC_ISSUER` | Enables OIDC; issuer URL and expected `iss` |
| `GATEOS_OIDC_CLIENT_ID` | Expected `aud` (required with OIDC) |
| `GATEOS_OIDC_JWKS_URL` | Override for the JWKS endpoint |
| `GATEOS_OIDC_ALGORITHMS` | Comma-separated allowlist (default `RS256`) |

### Container and runtime

| Variable | Purpose |
|---|---|
| `GATEOS_CONTAINER_DRY_RUN` | `1` skips the container runtime |
| `GATEOS_CONTAINER_RUNTIME` | Force `podman` or `docker` |
| `GATEOS_CONTAINER_START_TIMEOUT` | Start timeout in seconds |
| `GATEOS_CONTAINER_STOP_TIMEOUT` | Stop timeout in seconds |
| `GATEOS_SYSTEMD_DRY_RUN` | `1` skips real systemd calls |
| `GATEOS_PROFILE_DRY_RUN` | `1` skips real profile application |
| `GATEOS_UI_NO_DISPLAY` | `1` runs the GTK UI headless |

### Telemetry

| Variable | Purpose |
|---|---|
| `GATEOS_TELEMETRY_ENABLED` | `1` enables stdout telemetry |
| `GATEOS_TELEMETRY_FILE` | Append telemetry JSON lines to this file |
| `GATEOS_TELEMETRY_OTLP_HTTP` | OTLP HTTP endpoint for events |
| `GATEOS_TELEMETRY_BATCH` | `1` enables OTLP batch mode |
| `GATEOS_TELEMETRY_BATCH_INTERVAL` | Batch flush interval in seconds (default 2) |
| `GATEOS_TELEMETRY_BATCH_SIZE` | Maximum events per batch (default 50) |
| `GATEOS_OTLP_ENDPOINT` | OTLP trace endpoint (default `http://localhost:4318/v1/traces`) |
| `GATEOS_OTLP_DISABLE` | `1` disables all OTLP export |
| `GATEOS_METRICS_PORT` | Port for the standalone metrics server (default 9090) |
| `GATEOS_LOG_LEVEL` | Log verbosity (default `INFO`) |

### Security and signing

| Variable | Purpose |
|---|---|
| `GATEOS_SECURITY_ENFORCE` | `0` relaxes the enforcement posture. Unset means enforcing. |
| `GATEOS_REQUIRE_MANIFEST_SIGNATURES` | Explicit override for manifest signatures |
| `GATEOS_REQUIRE_DIGESTS` | Explicit override for image digest pins |
| `GATEOS_REQUIRE_PLUGIN_SIGNATURES` | Explicit override for plugin signatures |
| `GATEOS_UPDATE_REQUIRE_VERIFY` | Explicit override for OTA verification |
| `GATEOS_KEY_DIR` | Ed25519 key directory (default `/etc/gateos/keys`) |
| `GATEOS_PLUGIN_KEY_DIR` | Key directory for plugin signatures |

### OTA updates

| Variable | Purpose |
|---|---|
| `GATEOS_UPDATE_DISABLE` | `1` disables update checks |
| `GATEOS_UPDATE_FEED` | Custom release feed URL |
| `GATEOS_UPDATE_DIR` | Download staging directory |
| `GATEOS_DISABLE_ENTRYPOINT_PLUGINS` | `1` disables plugin entry-point discovery |

## Extensibility

### Plugins and hooks

At startup the manager loads Python entry points in the group `gateos.plugins`. Each entry point resolves to a callable whose import registers hooks. Disable discovery with `GATEOS_DISABLE_ENTRYPOINT_PLUGINS=1`.

| Hook | Timing | Use cases |
|---|---|---|
| `pre_switch` | Before container activation | Policy gating, environment diff checks |
| `post_switch` | After a successful switch | UI refresh, metrics |
| `shutdown` | On orchestrator failure or process exit | Cleanup, persistence |

See [docs/extensions/plugin-development.md](docs/extensions/plugin-development.md) and [examples/plugins/sample_plugin.py](examples/plugins/sample_plugin.py). Plugin signatures are verified in the enforcing posture, and hooks run in-process.

### Manifest versioning

A manifest may declare a top-level `schemaVersion`. A supported version is validated against the matching packaged schema. An unsupported version fails to load with a clear error. Schema: [docs/architecture/schemas/environment-manifest.schema.yaml](docs/architecture/schemas/environment-manifest.schema.yaml).

## Project structure

| Path | Contents |
|---|---|
| `gateos_manager/` | The manager: CLI, API, switch engine, manifests, security, telemetry, containers, UI, packaging |
| `gateos_mcp/`, `ultra_ai_mcp/` | MCP packages |
| `iso/` | live-build tree, Calamares config, boot and install scripts |
| `examples/environments/` | The seven signed environment manifests |
| `examples/plugins/` | Sample plugin |
| `profiles/apparmor/`, `profiles/seccomp/` | Isolation profiles |
| `menus/`, `schemas/` | Gate Menu definitions and their JSON schemas |
| `shell/gate-menu/`, `web/gate-menu/` | Plasmoid source and web simulator |
| `keys/` | Project public signing key |
| `data/systemd/` | Service unit |
| `scripts/` | Build, boot-test and install-test scripts |
| `tests/` | Test suite |
| `docs/` | Documentation |
| `rfcs/` | Proposals (scaffold) |
| `assets/` | Logo and icons |

## Development workflow

```bash
make setup      # create the venv and install dev dependencies
make test       # run all tests
make test-cov   # tests with coverage
make lint       # ruff check
make lint-fix   # ruff auto-fix
make validate   # validate all example manifests
make check      # lint, validate and test
make docs       # build MkDocs strictly (needs the docs toolchain)
```

Without `make`:

```bash
ruff check .
pytest -q
pytest --cov=gateos_manager --cov-report=term-missing
```

Latest local result: 673 passed, 1 skipped, coverage 93%. The CI coverage gate is 90%.

### Contribution workflow

1. Fork and branch from `main` with a typed prefix (`feat/`, `fix/`, `docs/`, `ci/`, `chore/`, `sec/`). See [Branch model](#branch-model).
2. Change code or a manifest, and add tests. Re-sign any edited manifest.
3. Run `ruff` and `pytest`.
4. Update `CHANGELOG.md` under Unreleased.
5. Open a PR (the template applies automatically) with rationale and risk notes.
6. Merge on approval and passing CI.

### Branch model

`main` is the only long-lived code branch. All work lands through a short-lived branch and a pull request; nobody pushes to `main` directly.

```mermaid
gitGraph
    commit id: "main"
    branch feat/topic
    checkout feat/topic
    commit id: "work"
    commit id: "tests"
    checkout main
    merge feat/topic id: "PR merged"
    branch fix/bug
    checkout fix/bug
    commit id: "fix"
    checkout main
    merge fix/bug id: "PR merged "
    commit id: "tag v2.0.0-alpha.N" tag: "v2.0.0-alpha.N"
```

| Branch | Kind | Purpose | Rule |
|---|---|---|---|
| `main` | permanent | Source of truth; every release tag is cut from it | Protected: PR required, checks `lint-and-validate`, `Build documentation`, `api-tests` must pass, no force-push, no deletion |
| `feat/*`, `fix/*`, `docs/*`, `ci/*`, `chore/*`, `sec/*`, `refactor/*` | short-lived | One topic per branch and per PR | Branch from `main`, rebase on `main` before merge; deleted automatically when the PR merges |
| `dependabot/*` | short-lived | Dependency bumps opened by Dependabot | Merged or closed after CI; deleted on merge |
| `release-manifest` | permanent data branch | Holds the signed `releases-manifest.json` and `.sig` that `gateos update check` reads | Written only by `.github/workflows/release-manifest.yml`; never merged into `main` |
| `gh-pages` | permanent data branch | Built documentation site served by GitHub Pages | Written only by the docs deploy; never merged into `main` |

Releases are tags on `main` (`vMAJOR.MINOR.PATCH[-pre]`). A tag push builds the ISO, the release assets and the add-on packages. Nightly builds publish the rolling `nightly-YYYYMMDD` pre-release. The record of deleted branches and their restore SHAs is [docs/review/BRANCH-CLEANUP.md](docs/review/BRANCH-CLEANUP.md).

### Code quality tenets

- Deterministic over clever.
- Explicit errors. No silent `except` unless a telemetry event records it.
- Minimal surface by default; features are opt-in.
- Observability first: a log and a telemetry event.
- No hidden global mutation outside the designated managers.

## Roadmap

The only plan of record is [docs/ROADMAP.md](docs/ROADMAP.md). It keeps the Steel Gate programme phases and breaks the ISO work into I0 to I9.

| Item | State |
|---|---|
| Live ISO, BIOS and UEFI boot proof | Done |
| Scripted install proof, BIOS and UEFI | Done |
| Gate Menu in the image | Done; rendering checked by CI screenshot |
| Signed manifests, enforced by the image | Done |
| SBOM and v2.0.0-alpha.1 / alpha.2 pre-releases | Done |
| Digest-pinned images, real container workloads | Next |
| Calamares GUI run in a VM | Next |
| GPG signing key and signed releases | Planned |
| Hardware matrix | Planned |
| Secure Boot (shim and signed GRUB) | Planned |
| Environment packs, Ultra AI integration | Planned |

Version history: [CHANGELOG.md](CHANGELOG.md). Task board: [TODO.md](TODO.md).

## Documentation map

Start at [docs/README.md](docs/README.md).

### Product and strategy

- Vision and mission: [docs/business/vision-mission.md](docs/business/vision-mission.md)
- Market analysis: [docs/business/market-analysis.md](docs/business/market-analysis.md)
- Product features: [docs/product/features.md](docs/product/features.md)

### Architecture and engineering

- Overview: [docs/architecture/overview.md](docs/architecture/overview.md)
- Schemas: [docs/architecture/schemas/](docs/architecture/schemas/environment-manifest.schema.yaml)
- Control API: [docs/api/control-api.md](docs/api/control-api.md)
- Environment manifests: [docs/environments/manifest-authoring.md](docs/environments/manifest-authoring.md)
- Security: [docs/security/overview.md](docs/security/overview.md), [threat model](docs/security/threat-model.md), [capability policy](docs/security/capability-policy.md)
- Supply chain: [docs/architecture/supply-chain.md](docs/architecture/supply-chain.md)
- Diagrams: [docs/diagrams/README.md](docs/diagrams/README.md)
- AppArmor and seccomp profiles: [profiles/apparmor/](profiles/apparmor/gateos-env-dev), [profiles/seccomp/](profiles/seccomp/gateos-default.json)

### Operations and process

- Governance: [docs/contribution/governance.md](docs/contribution/governance.md)
- Contributing: [CONTRIBUTING.md](CONTRIBUTING.md), [Code of Conduct](CODE_OF_CONDUCT.md)
- Release checklist: [docs/release-checklist.md](docs/release-checklist.md)
- Changelog: [CHANGELOG.md](CHANGELOG.md)
- Reviews: [docs/review/EXECUTION-PLAN.md](docs/review/EXECUTION-PLAN.md)

### UI and UX

- Branding: [docs/ui-ux/branding.md](docs/ui-ux/branding.md)
- Gate Menu: [docs/ui-ux/gate-menu.md](docs/ui-ux/gate-menu.md)
- Desktop integration (draft): [docs/ui-ux/desktop-integration.md](docs/ui-ux/desktop-integration.md)
- Design concepts: [docs/design/README.md](docs/design/README.md)

### Examples and extensions

- Examples: [examples/README.md](examples/README.md)
- Plugin development: [docs/extensions/plugin-development.md](docs/extensions/plugin-development.md)
- Manifest authoring: [docs/environments/manifest-authoring.md](docs/environments/manifest-authoring.md)

### Research and history

- Reverse-engineering findings: [docs/re/TARGET-REGISTER.md](docs/re/TARGET-REGISTER.md)
- Beta release notes (historical): [docs/release/v1.0.0-beta.md](docs/release/v1.0.0-beta.md)
- Mobile companion API: [docs/mobile/companion-api.md](docs/mobile/companion-api.md)
- Proposals: [rfcs/](rfcs/)

## Contributing

Contributions are welcome in code, tests, documentation, design and hardware testing. Start with [CONTRIBUTING.md](CONTRIBUTING.md), [docs/contribution/governance.md](docs/contribution/governance.md) and the [Code of Conduct](CODE_OF_CONDUCT.md). Focus areas: core manager, environment manifests, UI shell, security isolation.

Good first areas:

- Replace mutable image tags in the example manifests with digests.
- Run the Calamares GUI installer in a VM and report the result.
- Log boots on real hardware.

```bash
git clone https://github.com/Ultra-Cube/Gate-OS.git
cd Gate-OS
./scripts/setup-dev-env.sh
pip install -e ".[dev]"
make check
```

## FAQ

**Is Gate-OS a new Linux kernel or a fork of Ubuntu?** Neither. It is an Ubuntu 24.04 LTS based image built with live-build, plus a manager service and a shell layer.

**Is this a full distribution today?** It is a developer pre-release: a live ISO that boots and installs in QEMU, with the manager and Gate Menu inside. Real environments are not shipped yet.

**Can I use it as my daily system?** No. The tested install is a scripted one in QEMU, the Calamares installer has never been run, and there is no real-hardware testing.

**Do I need Docker or Podman?** Not for dry-run. In real container mode the manager detects podman, then docker.

**How stable are the APIs?** The Control API is marked experimental. Breaking changes are recorded in [CHANGELOG.md](CHANGELOG.md).

**Is there a GUI?** The ISO carries the Gate Menu plasmoid. A GTK4 and Libadwaita shell exists in the source tree (extra `ui`, headless mode with `GATEOS_UI_NO_DISPLAY=1`).

**Is there mobile control?** The WebSocket API at `/ws/status` streams switch events. No mobile app exists. See [docs/mobile/companion-api.md](docs/mobile/companion-api.md).

**How do I get updates?** `gateos check-update` and `gateos apply-update`. Disable with `GATEOS_UPDATE_DISABLE=1`.

**How do I sign manifests?** `gateos gen-keypair`, then `gateos sign <manifest>`, then `gateos verify <manifest>`. See [Manifest signing](#manifest-signing-ed25519).

**Which architectures?** amd64 first ([ADR-0001](docs/decisions/ADR-0001-ubuntu-wayland-installer.md)). Nothing else is tested.

**Is the license permissive?** The code is GPL-3.0-or-later. Bundled upstream components keep their own licenses, tracked in [docs/LICENSES-AND-THIRD-PARTY.md](docs/LICENSES-AND-THIRD-PARTY.md).

If something you expected is missing, open an issue.

## Glossary

| Term | Definition |
|---|---|
| Environment | A declarative bundle describing a role: tooling, services and policies |
| Switch | The operation that changes the active environment |
| Manifest | A YAML environment definition validated against a schema and signed |
| Capability allowlist | A security gate restricting privileged operations |
| Dry-run mode | A non-executing simulation of container operations |
| Hook | A plugin callback run at a lifecycle point |
| EaC | Environment-as-Code, like infrastructure-as-code for workstation roles |
| Gate Menu | The launcher and environment sidebar shipped as a Plasma plasmoid |
| Posture | Whether security controls enforce (default) or are relaxed for development |
| Steel Gate | The name of the v2.0 programme |

## License and trademarks

GPL-3.0-or-later. See [LICENSE](LICENSE). Third-party components keep their own licenses: [docs/LICENSES-AND-THIRD-PARTY.md](docs/LICENSES-AND-THIRD-PARTY.md).

"Gate-OS" and "Ultra Cube" are trademarks of Ultra Cube Tech. Usage guidance: [docs/legal/licensing.md](docs/legal/licensing.md). Brand assets may require permission for commercial use.

Copyright (c) 2025-2026 Ultra Cube Tech.

## Contact

- Website: <https://www.ucubetech.com>
- Email: <info@ucubetech.com>
- GitHub: <https://github.com/Ultra-Cube>

---

**Gate-OS is built by Ultra Cube and belongs to the Ultra Zone community.** Ultra Cube is the company behind Ultra Zone, a developer-focused community dedicated to open-source innovation, collaboration, and building impactful software projects. All Ultra Zone releases are open source and freely available for developers to explore, use, modify, and contribute to. Our mission is to empower developers, encourage knowledge sharing, and create an environment where innovative ideas can grow into meaningful projects that benefit the global developer community. Through this initiative, Ultra Cube aims to bring developers together to build large-scale, useful, and sustainable open-source solutions that push the boundaries of technology and make a lasting impact. **Build together. Innovate freely. Open source for everyone.** Ultra Zone: <https://ultra-zone.ucubetech.com/> · Ultra Cube team: <https://github.com/orgs/Ultra-Cube/teams/ultra-zone>

<div align="center">

Created by [Fadhel (@Fadhel-SH)](https://github.com/Fadhel-SH) · Built by [Ultra Cube Tech (@ucubetech)](https://github.com/ucubetech) · Developed with the [Ultra Zone team (@Ultra-Zone)](https://github.com/Ultra-Zone) and the [UltraCube-AI agent (@UltraCube-AI)](https://github.com/UltraCube-AI)

[Organization: Ultra-Cube](https://github.com/orgs/Ultra-Cube) · [Team: ultra-zone](https://github.com/orgs/Ultra-Cube/teams/ultra-zone) · [Official site: gate-os.ucubetech.com](https://gate-os.ucubetech.com/)

</div>
