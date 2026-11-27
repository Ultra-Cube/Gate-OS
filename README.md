<!-- Gate-OS Root README -->
# Gate-OS 🐧

<div align="center">

![Gate-OS Logo](assets/logo.svg)

**The Universal Linux Distribution - One OS for All Environments**
*Seamlessly switch between gaming, development, design, and media environments*

[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](LICENSE)
[![CI](https://github.com/Ultra-Cube/Gate-OS/actions/workflows/ci.yml/badge.svg)](.github/workflows/ci.yml)
[![Coverage](./coverage.svg)](coverage.xml)
[![Dev Check](https://github.com/Ultra-Cube/Gate-OS/actions/workflows/dev-check.yml/badge.svg)](.github/workflows/dev-check.yml)
[![Docs](https://img.shields.io/badge/docs-index-brightgreen.svg)](docs/README.md)
[![Version](https://img.shields.io/badge/status-Steel%20Gate%20development-orange.svg)](CHANGELOG.md)
[![Tests](https://img.shields.io/badge/tests-403%20passing-brightgreen.svg)](tests/)
[![Roadmap](https://img.shields.io/badge/status-actively%20verified-orange.svg)](docs/ROADMAP.md)
[![Ultra Cube Tech](https://img.shields.io/badge/by-Ultra%20Cube%20Tech-blue.svg)](https://www.ucubetech.com)

</div>

---

## Current evidence and boundaries

The latest local regression run reports **403 passing tests**. Phase 0 measured **94% coverage** with `make test-cov`; coverage and compatibility figures are repository measurements, not universal support claims. The ISO builder targets Ubuntu 24.04 LTS amd64, but an installable release is not claimed until CI produces a checksum-verified ISO, SBOM, signature, BIOS/UEFI boot evidence, and a fresh VM installation.

Gate-OS is an active manager and distribution prototype. OIDC/JWKS validation, secure manifest digest enforcement, enforced container isolation flags, and secure OTA SHA-256 staging are implemented in the current development line. Manifest signature enforcement during switching, Ed25519 OTA verification, cryptographic plugin verification, real ISO installation evidence, and hardware compatibility remain open work. See [the audit](docs/AUDIT.md), [Steel Gate roadmap](docs/ROADMAP.md), [build guide](docs/BUILDING.md), and [license register](docs/LICENSES-AND-THIRD-PARTY.md).

> **Gate-OS is built by Ultra Cube and belongs to the Ultra Zone community.** Ultra Zone: https://ultra-zone.ucubetech.com/ · Team: https://github.com/orgs/Ultra-Cube/teams/ultra-zone

## 📋 Table of Contents

<div align="center">

| | Section | | Section |
|:---:|:---|:---:|:---|
| 🔗 | [Quick Links](#quick-links) | 🎯 | [Overview](#-overview) |
| 🌟 | [Vision & Mission](#-vision--mission-summary) | 🏗️ | [Architecture](#️-architecture-snapshot) |
| 📚 | [Documentation Map](#-documentation-map) | 🚀 | [Current Status](#-current-status) |
| 🛠️ | [Stack](#️-stack) | 🧩 | [Environments](#-environments-planned-v1) |
| 🔄 | [Switching Concept](#-switching-concept-high-level) | 🧪 | [KPIs](#-kpis) |
| 🔒 | [Security](#-security) | 📊 | [Observability](#-observability) |
| 📱 | [Mobile Companion API](#-mobile-companion-api) | 🔄 | [OTA Updates](#-ota-updates) |
| 📦 | [Installation](#-installation) | 👨‍💻 | [Development Setup](#-development-setup) |
| 🔐 | [Auth & Token](#-auth-token--security-basics) | 🛰️ | [Control API](#️-running-the-control-api) |
| ⚙️ | [Environment Variables](#️-key-environment-variables) | 🤝 | [Contributing](#-contributing) |
| 🗺️ | [Roadmap](#️-roadmap-inline-snapshot) | ❓ | [FAQ](#-faq) |
| 🧾 | [Glossary](#-glossary) | 📄 | [License](#-license) |
| 📞 | [Contact](#-contact) | | |

</div>

### 📦 Installation Options

<div align="center">

| Option | Description | Best For |
|:------:|:------------|:---------|
| 🖥️ [**Option A — ISO build path**](docs/BUILDING.md) | CI/VM verification before installation | Builders and testers |
| 🔧 [**Option B — Ubuntu Overlay**](#option-b--overlay-on-existing-ubuntu-2404) | `.deb` package on existing Ubuntu 24.04 | Existing systems |
| 🐍 [**Option C — Manager Only**](#option-c--manager-only-for-developers--ci) | `pip install` editable | Developers & CI |

</div>

### 🔒 Security Sections

<div align="center">

| | Topic |
|:---:|:------|
| 🛡️ | [AppArmor Profiles (5 environments)](#apparmor-profiles) |
| 🔐 | [Seccomp Profiles](#seccomp-profiles) |
| ✍️ | [Manifest Signing — Ed25519](#manifest-signing-ed25519) |

</div>

---

## Quick Links

| Area | Link |
|------|------|
| Documentation Index | [docs/README.md](docs/README.md) |
| Vision & Mission | [docs/business/vision-mission.md](docs/business/vision-mission.md) |
| Architecture Overview | [docs/architecture/overview.md](docs/architecture/overview.md) |
| Roadmap & Milestones | [docs/roadmap/milestones.md](docs/roadmap/milestones.md) |
| Product Features | [docs/product/features.md](docs/product/features.md) |
| Governance | [docs/contribution/governance.md](docs/contribution/governance.md) |
| UI/UX Guidelines | [docs/ui-ux/branding.md](docs/ui-ux/branding.md) |
| Legal & Licensing | [docs/legal/licensing.md](docs/legal/licensing.md) |
| Security Policy | [SECURITY.md](SECURITY.md) |
| Changelog | [CHANGELOG.md](CHANGELOG.md) |
| Examples Index | [examples/README.md](examples/README.md) |
| Beta Release Notes | [docs/release/v1.0.0-beta.md](docs/release/v1.0.0-beta.md) |
| Mobile Companion API | [docs/mobile/companion-api.md](docs/mobile/companion-api.md) |


## 🎯 Overview

Gate-OS is a universal Linux distribution that unifies multiple specialized
environments—gaming, development, design, and media—into a single, modular
operating system. Users can seamlessly switch between these environments,
each optimized for its purpose, without needing multiple OS installs.

### Elevator Pitch

Gate-OS turns one workstation into many purpose‑built machines – without reboot rituals,
multi‑boot clutter, or fragile dotfile juggling. Define an "environment" as code
(manifests + container bundle + profile) and switch in seconds. It's the convergence
layer between a traditional Linux distro, a developer platform, and a tuned
workstation appliance.


## About Gate-OS

Gate-OS is an open-source, completely free operating system built on Linux that rethinks what a
distribution should be. Instead of shipping a separate edition for every purpose, and making you reboot
to move between them, Gate-OS ships **one adaptable edition** that changes shape at runtime through
switchable **work environments**, and uses AI to adapt the experience to the person using it.

### Four pillars
1. **Open source and free**: every part of the system is open and freely usable, modifiable and shareable.
2. **Extensible**: built to be adapted for many different uses.
3. **One edition**: a single adaptable system, not a family of editions.
4. **Adaptive at runtime**: switch environments without rebooting.

### Work environments
Each environment is a complete sub-system with its own interface, tools, app menu, settings and resource
profile: Everyday User, Gaming, Development, Design, Media, Security and Business.
Environments are assembled from real, existing open-source projects. Gate-OS connects them to the system,
adds a unified interface and supporting software, and runs each one isolated from the others, so every
environment gets the resources it needs and stays separated while running. Each is also linked to the
built-in AI layer for added flexibility.

### Ultra AI and the adaptive experience
Gate-OS is designed to move away from the "install an app for everything" model. Through
[Ultra AI](https://github.com/Ultra-Cube/Ultra-AI), the system connects to developer libraries and APIs
and adapts the interface to what the user needs, building and connecting personal web apps on demand
instead of making the user search for, install and learn many applications.

*Example:* a business owner who needs news, market status and stocks no longer browses many sites or
installs many apps. Ultra AI uses unified accounts (such as Google) and APIs, and presents everything in
a single interface shaped around that person. Generated interfaces run sandboxed with least-privilege
access, and the user can always pin or override the layout.

### Back to simple operating systems
Early operating systems were simple, before the flood of applications that overwhelm users or turn out to
be malicious. Gate-OS returns to that simplicity: a small, extensible core where development focuses on
libraries, tools and APIs, and the system adapts to the sources that feed the user's needs.

### Freedom for developers
Developers who want custom builds or their own variants get an open base and the freedom to build them.

### Status
v2.0.0 "Steel Gate" is the planned release (roadmap P16 to P25, Q4 2026 to Q4 2027). See the roadmap for
what is implemented today and what is planned.


### Why It Matters

| Problem Today | Gate-OS Solution |
|---------------|------------------|
| Multiple OS installs for gaming/dev/design | Deterministic environment switching on one base install |
| Manual toolchain isolation | Declarative manifests + container encapsulation |
| Context switching overhead | One command / API trigger to pivot workflows |
| Drift & config snowball | Versioned, auditable environment definitions |
| Security friction | Capability allowlists, policy gates, and enforced-mode isolation flags |

### Key Differentiators

- Environment-as-Code (EaC) schema: reproducible switching
- Pluggable orchestration: pre/post/shutdown hooks
- Container runtime abstraction (podman / docker / dry-run)
- Structured telemetry + OTLP export for fleet / ops insight
- Designed for future UI shell integration & remote companion control

### Vision in One Line

One OS install that becomes any workstation you need – instantly, predictably, safely.

### Core Value

- One install, many roles
- Deterministic environment switching
- Modular, enterprise-aligned architecture

### Feature Matrix

| Capability | Status | Notes |
|------------|--------|-------|
| Manifest schema validation | ✅ | JSON/YAML validated against spec |
| Switch orchestration core | ✅ | Dry-run + container start pipeline |
| Container runtime detection | ✅ | podman → docker → dry-run fallback |
| Plugin hooks (pre/post/shutdown) | ✅ | Python entrypoints registry |
| Telemetry (stdout/file/OTLP) | ✅ | Batch + atexit flush |
| Rate-limited Control API | ✅ | Token auth + headers |
| Capability allowlist (security) | ✅ | Enforced for security domain manifests |
| AppArmor profiles | ✅ | 5 environments: dev, gaming, security, design, media |
| Seccomp JSON profiles | ✅ | `gateos-default` and `gateos-security` |
| Manifest signing (Ed25519) | ✅ | `gateos sign/verify/gen-keypair` CLI |
| Desktop shell integration | ✅ | GTK4 + Libadwaita env list + switch panel |
| GUI Switch Panel | ✅ | Phase 3: status bar, tray, headless mode |
| Prometheus metrics | ✅ | `/metrics` endpoint, zero external dependencies |
| WebSocket companion API | ✅ | `/ws/status` real-time switch broadcast |
| Mobile companion docs | ✅ | [docs/mobile/companion-api.md](docs/mobile/companion-api.md) |
| OTA update checks | ✅ | `gateos check-update` / `apply-update` CLI |
| Ubuntu 24.04 LTS ISO builder | ✅ | `gateos_manager/packaging/` module |
| systemd service unit | ✅ | `gateos-manager.service` |
| Signed environment bundles | 🧪 | Ed25519 signing CLI exists; activation enforcement remains |

Legend: ✅ shipped · 🧪 experimental · ⏳ planned (roadmap)

---

## 🌟 Vision & Mission (Summary)

See full: [docs/business/vision-mission.md](docs/business/vision-mission.md)

| Pillar | Summary |
|--------|---------|
| Unified Experience | Seamless cross-domain workflows |
| Performance | Low-overhead switching & tuned profiles |
| Security & Trust | Isolation + auditable manifests |
| Community | Open governance, extensibility |

---

## 🏗️ Architecture Snapshot

Detailed design: [docs/architecture/overview.md](docs/architecture/overview.md)

```text
Core Kernel / Base
  ├─ Core Services (env registry, policy)
  ├─ Environment Manager (switch orchestration)
  ├─ Container Layer (Docker/Podman)
  ├─ UI Shell (GTK4 / Libadwaita)
  └─ Telemetry & Security (planned)
```

### Layer Deep Dive (Concise)

| Layer | Responsibility | Extensibility |
|-------|----------------|---------------|
| Manifest Schema | Define environment intent | Versioned spec + validation |
| Switch Orchestrator | Coordinates validation → containers → hooks | Plugin lifecycle hooks |
| Container Manager | Abstracts runtime differences & isolation | Additional runtimes (future) |
| Telemetry Emitter | Unified event bus (logs/OTLP/file) | Export adapters (custom) |
| Security Module | Capability policy + isolation stubs | Profiles (seccomp/AppArmor) |
| API Server | Programmatic control & automation | Additional auth backends |

---

## 📚 Documentation Map

High-level index for faster navigation across all knowledge domains.

### Product & Strategy

- Vision & Mission: [docs/business/vision-mission.md](docs/business/vision-mission.md)
- Market Analysis: [docs/business/market-analysis.md](docs/business/market-analysis.md)
- Product Features: [docs/product/features.md](docs/product/features.md)
- Roadmap & Milestones: [docs/roadmap/milestones.md](docs/roadmap/milestones.md)

### Architecture & Engineering

- Overview: [docs/architecture/overview.md](docs/architecture/overview.md)
- Schemas: [docs/architecture/schemas/](docs/architecture/schemas/)
- Control API: [docs/api/control-api.md](docs/api/control-api.md)
- Environment Manifests: [docs/environments/](docs/environments/)
- Security Policy & Capability Allowlist: [docs/security/](docs/security/)
- Diagrams: [docs/diagrams/](docs/diagrams/) (planned)
- Threat Model: [docs/security/threat-model.md](docs/security/threat-model.md)
- Supply Chain & Integrity: [docs/architecture/supply-chain.md](docs/architecture/supply-chain.md)
- AppArmor Profiles: [profiles/apparmor/](profiles/apparmor/)
- Seccomp Profiles: [profiles/seccomp/](profiles/seccomp/)

### Operations & Processes

- Governance: [docs/contribution/governance.md](docs/contribution/governance.md)
- Contribution Guide: [CONTRIBUTING.md](CONTRIBUTING.md)
- Code of Conduct: [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- Security Disclosure: [SECURITY.md](SECURITY.md)
- Changelog: [CHANGELOG.md](CHANGELOG.md)

### UI / UX

- Branding & Guidelines: [docs/ui-ux/branding.md](docs/ui-ux/branding.md)
- Desktop Integration (Draft): [docs/ui-ux/desktop-integration.md](docs/ui-ux/desktop-integration.md)

### Examples & Extensions

- Examples Overview: [examples/README.md](examples/README.md)
- Environment Manifests: `examples/environments/*.yaml`
- Sample Plugin: [examples/plugins/sample_plugin.py](examples/plugins/sample_plugin.py)
- Plugin Development: [docs/extensions/plugin-development.md](docs/extensions/plugin-development.md)
- Manifest Authoring: [docs/environments/manifest-authoring.md](docs/environments/manifest-authoring.md)
- Design Environment (Blender + publish workflow): [examples/environments/design.yaml](examples/environments/design.yaml)

### Release Notes

- v1.0.0-beta (Iron Gate): [docs/release/v1.0.0-beta.md](docs/release/v1.0.0-beta.md)

### Mobile & Companion

- Companion API Reference: [docs/mobile/companion-api.md](docs/mobile/companion-api.md)

### Future / Planned

- RFCs: [rfcs/](rfcs/) (scaffold; add proposal template)
- Telemetry Exporter Guide
- v1.0.0 Stable Release Notes

---

---

## 🚀 Current Status

**Steel Gate development** — 403 tests passing locally; release checkpoints remain open.
Refer to: [`CHANGELOG.md`](CHANGELOG.md) · [`docs/ROADMAP.md`](docs/ROADMAP.md) · [`docs/AUDIT.md`](docs/AUDIT.md)

| Phase | Version | Status | Tests | Notes |
|-------|---------|--------|-------|-------|
| P0 Foundation | – | ✅ | – | Project scaffold, docs, CI |
| P1 Switch Engine | – | ✅ | 64 | Orchestrator, rollback, telemetry |
| P2 API & Security Base | – | ✅ | 100 | Rate-limited Control API, capability allowlist |
| P3 GTK4 UI Shell | v0.1.0 | ✅ | 100 | Adwaita env list, switch panel, tray |
| P4 ISO Builder | v0.2.0 | ✅ | 114 | Ubuntu 24.04 LTS ISO, systemd service |
| P5 Security Hardening | v0.3.0 | ✅ | 147 | AppArmor (5 envs), seccomp, Ed25519 signing |
| P6 Observability | v0.4.0 | ✅ | 166 | Prometheus metrics, `/metrics` endpoint |
| P7 Mobile Companion | v0.5.0 | ✅ | 178 | WebSocket `/ws/status`, switch broadcast |
| Steel Gate hardening | development | 🧪 | 403 | Security, ISO, UI, and AI-native work are being verified |

## 🛠️ Stack

| Layer | Tech |
|-------|------|
| Base | Ubuntu 24.04 LTS (Noble Numbat) |
| Manager | Python 3.12 + GTK4 |
| Containers | Docker / Podman |
| UI | GTK4 + Libadwaita (headless: `GATEOS_UI_NO_DISPLAY=1`) |
| Display | Wayland (X11 compat) |
| Security | AppArmor · seccomp · Ed25519 signing |
| Metrics | Prometheus-compatible `/metrics` (stdlib, no external deps) |
| Companion | WebSocket `/ws/status` (FastAPI) |
| Updates | OTA via GitHub Releases API |

---

## 🧩 Environments (Planned v1)

| Env | Focus | Key Tools |
|-----|-------|-----------|
| Gaming | Performance | Steam, Lutris, Proton |
| Dev | Toolchains | VS Code, Docker, K8s |
| Design | Creative | GIMP, Blender, Krita |
| Media | Production | Kodi, OBS, Resolve |
| Security | Pentest & Diagnostics | Kali toolset, Burp, nmap |

Companion & future: Mobile control app (local network) + optional Deepin Desktop integration.

More detail: [docs/product/features.md](docs/product/features.md)

---

## 🔄 Switching Concept (High-Level)

1. Validate target environment manifest
2. Quiesce conflicting services
3. Activate container bundle + apply profile
4. Refresh UI shell context
5. Emit telemetry event

### Cross-Environment Workflow (Design → Media)

Blender (Design) outputs renders automatically showcased in the Media (Kodi) environment:

1. Blender container writes renders to `~/GateOS/work/design/renders`.
2. Export helper (`asset-export` in `examples/environments/design.yaml`) detects new files.
3. Helper triggers Kodi library refresh (planned plugin: `publish_to_kodi`).
4. Media environment (Kodi) surfaces latest assets for demo / review.

Benefit: frictionless creative iteration → showcase loop; no manual copying.

---

## 🧪 KPIs

| Metric | Target (v1) | Status |
|--------|-------------|--------|
| Switch Latency | < 3s | 🧪 Measured in dry-run |
| Crash-Free Activation | target only | 🧪 403 tests are not a crash-free production metric |
| Memory Overhead | < 8% over base | ⏳ Pending profiling |
| Cold Boot to Ready | < 35s | ⏳ Pending real hardware |

---

## 🔒 Security

Gate-OS security hardening is under active verification; it is not currently claimed as production-ready.

### AppArmor Profiles

Located in `profiles/apparmor/`. One profile per environment:

| Profile | Environment | Restrictions |
|---------|-------------|--------------|
| `gateos-env-dev` | Development | Network: full; filesystem: limited to home + project dirs |
| `gateos-env-gaming` | Gaming | Network: Steam/game servers; no system write |
| `gateos-env-security` | Security / Pentest | Capabilities: NET_ADMIN, SYS_PTRACE; read-only rootfs stubs |
| `gateos-env-design` | Design (Blender/GIMP) | GPU access; no network write |
| `gateos-env-media` | Media (Kodi/OBS) | Audio/video devices; no SSH socket |

### Seccomp Profiles

Located in `profiles/seccomp/`:
- `gateos-default.json` — baseline allowlist (safe for all envs)
- `gateos-security.json` — extended capabilities for pentest environment

### Manifest Signing (Ed25519)

```bash
# Generate a key pair (stored in GATEOS_KEY_DIR or ~/.config/gateos/keys/)
gateos gen-keypair

# Sign a manifest before distribution
gateos sign examples/environments/gaming.yaml

# Verify before applying
gateos verify examples/environments/gaming.yaml gaming.yaml.sig
```

---

## 📊 Observability

Gate-OS exposes Prometheus-compatible metrics at `/metrics` (default port `9100`).

### Available Metrics

| Metric | Type | Description |
|--------|------|-------------|
| `gateos_switch_total` | Counter | Total environment switches (label: `env`) |
| `gateos_switch_duration_seconds` | Histogram | Switch latency distribution |
| `gateos_api_requests_total` | Counter | Control API requests (label: `method`, `path`) |
| `gateos_active_env` | Gauge | Currently active environment (1 = active) |

### Scrape Configuration (Prometheus)

```yaml
scrape_configs:
  - job_name: gateos
    static_configs:
      - targets: ["localhost:9100"]
```

Start metrics server (automatic when API starts, or standalone):

```python
from gateos_manager.telemetry.prometheus import start_metrics_server
start_metrics_server(port=9100)
```

---

## 📱 Mobile Companion API

Real-time WebSocket endpoint for mobile or external clients.

**Endpoint:** `ws://<host>:8088/ws/status`

| Message Type | Direction | Description |
|-------------|-----------|-------------|
| `welcome` | Server → Client | Sent on connect with current active env |
| `switch_done` | Server → Client | Broadcast after every environment switch |
| `ping` | Client → Server | Keepalive; echoed back as `pong` |

**Example connection:**
```javascript
const ws = new WebSocket("ws://localhost:8088/ws/status");
ws.onmessage = (event) => {
  const msg = JSON.parse(event.data);
  console.log(msg.type, msg.active_env); // e.g. "switch_done", "gaming"
};
```

Full reference: [docs/mobile/companion-api.md](docs/mobile/companion-api.md)

---

## 🔄 OTA Updates

Gate-OS can check for and apply updates from GitHub Releases.

```bash
# Check for available updates
gateos check-update

# Check including pre-release builds
gateos check-update --include-prerelease

# Apply the latest update (will prompt unless --yes)
gateos apply-update

# Dry-run (HEAD check only, no download)
gateos apply-update --dry-run
```

Disable update checks entirely: `export GATEOS_UPDATE_DISABLE=1`

---

## 📦 Installation

Gate-OS offers three installation paths depending on your use-case:

| Path | When to Use |
|------|-------------|
| [Option A — Full OS ISO](#option-a--full-os-installation-iso) | New machine or bare-metal install |
| [Option B — Overlay on Existing Ubuntu](#option-b--overlay-on-existing-ubuntu-2404) | Keep your current system, add Gate-OS on top |
| [Option C — Manager Only (Dev/CI)](#option-c--manager-only-for-developers--ci) | Development, testing, or CI environments |

---

### Option A — Full OS Installation (ISO)

> Installs Gate-OS as the primary operating system using a bootable Ubuntu 24.04 LTS base image with Gate-OS pre-installed.

#### Step 1 — Build the ISO (or download a release)

```bash
git clone https://github.com/Ultra-Cube/Gate-OS.git
cd Gate-OS
# Build the ISO (requires: debootstrap, squashfs-tools, grub-pc-bin, xorriso)
sudo bash scripts/build-iso.sh --version 1.0.0-beta --output ~/gateos.iso
```

Or download the pre-built ISO from [Releases](https://github.com/Ultra-Cube/Gate-OS/releases).

#### Step 2 — Write to USB (minimum 4 GB)

```bash
# Linux / macOS
sudo dd if=~/gateos.iso of=/dev/sdX bs=4M status=progress && sync

# Windows — use Rufus (dd mode) or balenaEtcher
```

#### Step 3 — Boot and Install

1. Set USB as first boot device in BIOS/UEFI
2. Select **"Install Gate-OS"** from the GRUB menu
3. Follow the Ubuntu-based installer (language, disk, user)
4. On first login, the `gateos-api.service` systemd unit starts automatically

#### Step 4 — Verify

```bash
systemctl status gateos-api.service
gateos --version          # should print 1.0.0-beta
gateos validate examples/environments/dev.yaml
```

---

### Option B — Overlay on Existing Ubuntu 24.04+

> Installs the Gate-OS manager and systemd service on top of your running Ubuntu system.

#### Step 1 — Install the .deb Package

```bash
# Download the latest .deb from Releases
wget https://github.com/Ultra-Cube/Gate-OS/releases/download/v1.0.0-beta/gateos-manager_1.0.0-beta_amd64.deb

# Install
sudo dpkg -i gateos-manager_1.0.0-beta_amd64.deb
sudo apt-get install -f   # resolve any missing dependencies
```

Or build the package locally:

```bash
git clone https://github.com/Ultra-Cube/Gate-OS.git
cd Gate-OS
python3 -m venv .venv && source .venv/bin/activate
pip install -e '.[dev]'
python3 -c "
from gateos_manager.packaging import build_deb
from pathlib import Path
build_deb(Path('.'), '1.0.0-beta', Path('/tmp/gateos-pkg'))
"
sudo dpkg -i /tmp/gateos-pkg/gateos-manager_1.0.0-beta_amd64.deb
```

#### Step 2 — Load AppArmor and Seccomp Profiles (Optional but Recommended)

```bash
# Load AppArmor profiles for your environments
sudo apparmor_parser -r profiles/apparmor/gateos-env-dev
sudo apparmor_parser -r profiles/apparmor/gateos-env-gaming

# Profiles are applied automatically when switching environments
```

#### Step 3 — Start and Enable Service

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now gateos-api.service
```

#### Step 4 — Verify

```bash
systemctl status gateos-api.service
gateos --version
gateos validate examples/environments/dev.yaml
```

---

### Option C — Manager Only (for Developers / CI)

Prerequisites:

- Python 3.10+ (`python3`, `python3-venv`)
- Git
- (Optional) `podman` or `docker` for real container switching

Clone & install (editable) with development extras:

```bash
git clone https://github.com/Ultra-Cube/Gate-OS.git
cd Gate-OS
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -e '.[dev,watch]'
```

Verify CLI:

```bash
gateos --version
gateos --help
```

Extras available:

| Extra | Contents |
|-------|----------|
| `dev` | pytest, ruff, coverage tooling |
| `watch` | `watchdog` for hot manifest reload |
| `ui` | GTK4 / Libadwaita bindings |

Minimal runtime only (no dev tools):

```bash
pip install -e .
### Quick Start (Dry-Run Demo)

```bash
git clone https://github.com/Ultra-Cube/Gate-OS.git
cd Gate-OS
python3 -m venv .venv && source .venv/bin/activate
pip install -e '.[dev]'
GATEOS_API_TOKEN=$(gateos gen-token) gateos api &  # start API
curl -H "x-token: $GATEOS_API_TOKEN" http://localhost:8000/environments
```

Add a sample manifest under `examples/environments/dev.yaml` then perform a switch (placeholder endpoint once implemented):

```bash
curl -X POST -H "x-token: $GATEOS_API_TOKEN" -H 'Content-Type: application/json' \
  -d @examples/environments/dev.yaml http://localhost:8000/switch
```

---

## 👨‍💻 Development Setup

Common one-liner after cloning:

```bash
python3 -m venv .venv && source .venv/bin/activate && pip install -e '.[dev,watch]'
```

Run linters & tests:

```bash
ruff check .
pytest -q
```

Format code:

```bash
ruff format .
```

Run full coverage:

```bash
pytest --cov=gateos_manager --cov-report=term-missing
```

Update dependencies (if `pyproject.toml` changed):

```bash
pip install -e '.[dev,watch]' --upgrade
```

---

## 🔐 Auth Token & Security Basics

The Control API uses a simple token (temporary dev mechanism). Resolution precedence:

1. `GATEOS_API_TOKEN_FILE` (first non-empty line wins if file exists & readable)
2. `GATEOS_API_TOKEN` (environment variable)
3. If neither → auth disabled (development / test mode)

Runtime changes apply immediately (no restart) because the token is re-read on each request.


Generate a token:

```bash
gateos gen-token
```

Use via env var (fast):

```bash
export GATEOS_API_TOKEN="<token>"
```

Or store in file (default permissions 600):

```bash
gateos gen-token > ~/.config/gateos/token
export GATEOS_API_TOKEN_FILE=~/.config/gateos/token
```

Security capability allowlist is enforced for manifests in the `security` category – see `docs/security/capability-policy.md`.

### Security Model (Foundations)

| Aspect | Current | Planned |
|--------|---------|---------|
| Auth | Static token (env/file) | OIDC / mTLS / per-env scopes |
| Capability Policy | Allowlist validation | Policy bundles + signing |
| Isolation | Logging stub | Seccomp/AppArmor profiles + namespaces |
| Supply Chain | Manual review | Signed manifest + provenance attestation |
| Secrets Handling | Env var pass-through (controlled) | Vault / KMS integration |

Threat model & hardening guidance will ship prior to first beta tag.

---

## 🛰️ Running the Control API

Basic launch (port 8000):

```bash
GATEOS_API_TOKEN=$(gateos gen-token) gateos api --host 0.0.0.0 --port 8000
```

Enable file watch (auto-reload manifests) & custom rate limit:

```bash
export GATEOS_WATCH=1          # enable watchdog reloads
export GATEOS_RATE_LIMIT=120   # requests/minute
GATEOS_API_TOKEN=$(gateos gen-token) gateos api
```

OpenAPI docs: <http://localhost:8000/docs>

Headers returned include rate limiting: `X-RateLimit-Limit`, `X-RateLimit-Remaining`, `X-RateLimit-Reset`.

Switch example (curl):

```bash
curl -H "x-token: $GATEOS_API_TOKEN" http://localhost:8000/environments
```

---

## 🔍 Observability

Structured JSON logs go to stdout. Add a telemetry file sink:

```bash
export GATEOS_TELEMETRY_FILE=telemetry.log
GATEOS_API_TOKEN=$(gateos gen-token) gateos api
```

Correlation IDs are injected per request and emitted in both logs & telemetry events for traceability.

### Manifest Versioning (Draft)

Manifests optionally declare a top-level `schemaVersion` (currently `"1.0"`).

Behavior:

- If `schemaVersion` present and supported → validated against packaged schema `environment-manifest-v<version>.yaml`.
- If absent → falls back to provided schema path (legacy behavior).
- If unsupported → load fails with a clear error.

Roadmap: multiple concurrent schema versions + upgrade assistant.

### Plugin Discovery

At startup the manager attempts to load Python entry point plugins in group `gateos.plugins`.
Each plugin entry point should resolve to a callable whose import triggers hook registration.

Disable auto discovery: `export GATEOS_DISABLE_ENTRYPOINT_PLUGINS=1`.

Hooks exposed:

- `pre_switch`
- `post_switch`
- `shutdown`

See: `docs/extensions/plugin-development.md` & `examples/plugins/`.

### Telemetry Modes

- Immediate: stdout/file JSON lines
- OTLP Single: each event POSTed individually
- OTLP Batch: queue + size/interval based flush + graceful atexit drain

Future: metrics aggregation, span modeling, structured switch performance stats.

---

## ⚙️ Key Environment Variables

### API & Auth
| Variable | Purpose | Example |
|----------|---------|---------|
| `GATEOS_API_TOKEN` | Direct token auth | `export GATEOS_API_TOKEN=abc123` |
| `GATEOS_API_TOKEN_FILE` | Path to token file | `~/.config/gateos/token` |
| `GATEOS_API_RATE_LIMIT` | Requests/min (integer) | `120` |
| `GATEOS_API_RATE_WINDOW` | Rate limit window (s) | `60` |
| `GATEOS_API_URL` | Manager API base URL | `http://127.0.0.1:8088` |

### Container & Runtime
| Variable | Purpose | Example |
|----------|---------|---------|
| `GATEOS_CONTAINER_DRY_RUN` | Avoid real runtime, in-memory state | `1` |
| `GATEOS_CONTAINER_RUNTIME` | Override container runtime binary | `podman` |
| `GATEOS_CONTAINER_START_TIMEOUT` | Container start timeout (s) | `30` |
| `GATEOS_CONTAINER_STOP_TIMEOUT` | Container stop timeout (s) | `10` |
| `GATEOS_WATCH_ENABLED` | Enable manifest watch reload | `1` |

### Telemetry
| Variable | Purpose | Example |
|----------|---------|---------|
| `GATEOS_TELEMETRY_ENABLED` | Enable/disable telemetry | `1` |
| `GATEOS_TELEMETRY_FILE` | Append telemetry JSON lines | `telemetry.log` |
| `GATEOS_TELEMETRY_OTLP_HTTP` | OTLP HTTP endpoint | `http://localhost:4318/v1/traces` |
| `GATEOS_TELEMETRY_BATCH` | Enable OTLP batch mode | `1` |
| `GATEOS_TELEMETRY_BATCH_INTERVAL` | Batch flush interval (s) | `2` |
| `GATEOS_TELEMETRY_BATCH_SIZE` | Max events per batch POST | `50` |
| `GATEOS_METRICS_PORT` | Prometheus metrics server port | `9100` |

### Security & Signing
| Variable | Purpose | Example |
|----------|---------|---------|
| `GATEOS_SECURITY_ENFORCE` | Enable AppArmor/seccomp enforcement | `1` |
| `GATEOS_SECURITY_PROFILE` | Named isolation profile | `strict` |
| `GATEOS_KEY_DIR` | Ed25519 key directory (signing) | `~/.config/gateos/keys` |
| `GATEOS_PROFILE_DRY_RUN` | Skip real profile application | `1` |

### OTA Updates
| Variable | Purpose | Example |
|----------|---------|---------|
| `GATEOS_UPDATE_DISABLE` | Disable all update checks | `1` |
| `GATEOS_UPDATE_FEED` | Custom GitHub Releases feed URL | `https://api.github.com/repos/Ultra-Cube/Gate-OS/releases` |
| `GATEOS_UPDATE_DIR` | OTA download staging directory | `/tmp/gateos-updates` |

### Misc
| Variable | Purpose | Example |
|----------|---------|---------|
| `GATEOS_LOG_LEVEL` | Logging verbosity | `DEBUG` |
| `GATEOS_UI_NO_DISPLAY` | Run UI in headless mode | `1` |
| `GATEOS_SYSTEMD_DRY_RUN` | Skip real systemd calls | `1` |
| `GATEOS_DISABLE_ENTRYPOINT_PLUGINS` | Disable plugin entrypoint discovery | `1` |

---

## 🤝 Contributing

Read: [docs/contribution/governance.md](docs/contribution/governance.md)

```bash
git clone https://github.com/Ultra-Cube/Gate-OS.git
cd Gate-OS
./scripts/setup-dev-env.sh
pip install .[dev]  # install manager & dev tooling
gateos validate examples/environments/*.yaml --schema docs/architecture/schemas/environment-manifest.schema.yaml
pytest -q
```

Focus Areas: Core Manager, Environment Manifests, UI Shell, Security Isolation.

### Contribution Workflow (Condensed)

1. Fork & branch: `feature/<topic>`
2. Add/adjust manifest or code + tests
3. Run `ruff`, `pytest` (ensure green)
4. Update `CHANGELOG.md` under Unreleased
5. Open PR (template auto-applies) – include rationale & risk notes
6. Merge on approval + passing CI

### Code Quality Tenets

- Deterministic over clever
- Explicit errors (no silent except unless telemetry)
- Minimal surface by default (opt-in features)
- Observability first (logs + telemetry event)
- No hidden global mutation outside designated managers

### Extensibility: Plugin Hooks

| Hook | Timing | Use Cases |
|------|--------|-----------|
| `pre_switch` | Before container activation | Policy gating, env diff checks |
| `post_switch` | After successful activation | UI refresh, metrics emission |
| `shutdown` | On orchestrator failure or process exit path | Cleanup, persistence |

Register via entry point or dynamic discovery (see `examples/plugins`).

---

## 📄 License

Core licensed under **GPLv3**. See `LICENSE`.

Commercial extensions (future) governed separately.

---

## 🛡️ Trademark & Branding

“Gate-OS” & “Ultra Cube” are trademarks of Ultra Cube Tech. Usage guidance: [docs/legal/licensing.md](docs/legal/licensing.md).

---

## 📞 Contact

Website: <https://www.ucubetech.com>
Email: <info@ucubetech.com>
GitHub: <https://github.com/Ultra-Cube>

---



### ✨ One OS to Rule Them All – Gate-OS ✨

---

## 🗺️ Roadmap (Inline Snapshot)

| Quarter | Theme | Status | Highlights |
|---------|-------|--------|------------|
| Q3 2025 | Core Orchestration | ✅ Done | Switch pipeline, telemetry, plugin lifecycle |
| Q4 2025 | Isolation & UI Shell | ✅ Done | Seccomp/AppArmor profiles, GTK4 Adwaita shell |
| Q1 2026 | Signed Environments | ✅ Done | Ed25519 manifest signing, seccomp profiles |
| Q1 2026 | Remote Control & Metrics | ✅ Done | WebSocket companion API, Prometheus metrics |
| Q2 2026 | Beta Release | 🧪 Verification required | OTA update path and release evidence are still being verified |
| Q3 2026 | Stable v1.0 | ⏳ Planned | Hardware integration, enterprise profiles, GUI installer |

Full detail lives in [docs/roadmap/milestones.md](docs/roadmap/milestones.md) (kept canonical).

## ❓ FAQ

| Question | Answer |
|----------|--------|
| Is this a full distro today? | Not yet – currently the manager + scaffolding running on Ubuntu 24.04 LTS base. |
| Do I need Docker installed? | Not for dry‑run; real container mode auto-detects runtime if present. |
| Is the beta stable? | No stability guarantee yet – 403 local tests pass, but ISO, hardware, security, and release evidence remain open. |
| How stable are APIs? | The Control API and WebSocket API are stable within the 1.x line; breaking changes tracked in CHANGELOG. |
| Is there a GUI? | Yes – GTK4 + Libadwaita shell is complete (Phase 3). Headless mode available (`GATEOS_UI_NO_DISPLAY=1`). |
| Is there mobile control? | Yes – WebSocket API at `/ws/status` streams real-time switch events. See [docs/mobile/companion-api.md](docs/mobile/companion-api.md). |
| How do I get OTA updates? | Run `gateos check-update` and `gateos apply-update`. Disable with `GATEOS_UPDATE_DISABLE=1`. |
| How do I sign manifests? | `gateos gen-keypair`, then `gateos sign <manifest>`. Verify with `gateos verify <manifest> <sig>`. |

## 🧾 Glossary

| Term | Definition |
|------|------------|
| Environment | Declarative bundle describing a role (tooling + policies). |
| Switch | Operation transitioning active environment context. |
| Manifest | JSON/YAML env definition validated against schema. |
| Capability Allowlist | Security gate restricting privileged ops. |
| Dry-Run Mode | Non-executing simulation of container operations. |
| Hook | Plugin callback executed at lifecycle points. |
| EaC | Environment-as-Code paradigm (like IaC for workstation roles). |

---

If something you expected isn't here (no external wiki), open an issue – gaps are tracked aggressively during pre‑beta.

---

---
Built by **Ultra Cube**, part of the [Ultra Zone](https://ultra-zone.ucubetech.com/) open-source developer
community. *Build together. Innovate freely. Open source for everyone.*

## © Copyright

Copyright (c) 2025-2026 **Ultra Cube Tech**. All rights reserved.

This project is released under the terms of the GPLv3 (see [LICENSE](LICENSE)).

Trademarks and brand assets remain the property of Ultra Cube Tech and may
require additional permission for commercial use.
