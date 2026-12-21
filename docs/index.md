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

> **One OS · All Environments** — Switch between development, gaming, design, media, and security profiles instantly.

[![Status](https://img.shields.io/badge/status-pre--alpha-red)](ROADMAP.md)
[![Tests](https://img.shields.io/badge/tests-570%20passed%2C%201%20skipped-brightgreen)](https://github.com/Ultra-Cube/Gate-OS)
[![License](https://img.shields.io/badge/license-GPLv3-blue)](https://github.com/Ultra-Cube/Gate-OS/blob/main/LICENSE)

---

## What is Gate-OS?

Gate-OS is an intelligent Linux environment manager that lets you switch between fully isolated OS profiles — each with its own services, container stack, kernel tuning, AppArmor policy, and resource allocation — in seconds.

Think of it as a **context-switch for your entire operating system**.

```text
# Design intent, via the control API (the CLI has no `switch` command):
curl -X POST http://127.0.0.1:8088/switch/gaming -H "Authorization: Bearer $GATEOS_API_TOKEN"
```

---

## Features

| Category | Capability |
|----------|-----------|
| **Switching** | Systemd service orchestration, container lifecycle, kernel profiles |
| **Security** | AppArmor per-environment, seccomp profiles, manifest Ed25519 signing |
| **Observability** | Prometheus `/metrics`, OTLP/HTTP tracing |
| **Mobile** | WebSocket real-time status, REST remote switch |
| **OTA** | GitHub Releases check and download logic (no release is published yet) |
| **UI** | GTK4 Adwaita desktop panel, system tray icon |
| **ISO** | live-build ISO that boots unattended in QEMU (BIOS and UEFI) in CI. Not installable to disk yet |

---

## Quick Start

> **[Gate-OS v2.0.0-alpha.1](https://github.com/Ultra-Cube/Gate-OS/releases/tag/v2.0.0-alpha.1) is a developer pre-release.** CI published it only after the ISO booted and installed to disk on BIOS and UEFI under QEMU. It is not GPG-signed and does not support Secure Boot. The Calamares GUI installer and real hardware are untested. See [INSTALL.md](INSTALL.md) and [BUILDING.md](BUILDING.md).

<!-- MkDocs Material content tabs indent their code blocks. -->
<!-- markdownlint-disable MD046 -->

=== "Option A — Build the ISO"

    ```bash
    # Needs root, a Linux host and about 20 GiB scratch space
    make iso
    make qemu-boot ISO=path/to/image.iso
    ```
=== "Option C — Developer Install"

    ```bash
    git clone https://github.com/Ultra-Cube/Gate-OS.git
    cd Gate-OS
    make setup    # creates .venv, installs all deps
    make test     # last measured: 662 passed, 1 skipped (2026-11-30)
    make api      # starts the control API on :8088
    ```

---

## Architecture

```text
┌─────────────────────────────────────────────────────────┐
│                     Gate-OS Manager                     │
├──────────────┬──────────────────┬───────────────────────┤
│  GTK4 UI     │  Control API     │  WebSocket /ws/status │
│  (Adwaita)   │  FastAPI :8088   │  Mobile Companion     │
├──────────────┴──────────────────┴───────────────────────┤
│              Switch Orchestrator                        │
│  pre_switch → services → profile → containers → post   │
├────────────┬────────────────┬───────────────────────────┤
│ SystemdMgr │ ContainerMgr   │ ProfileApplicator         │
│ (services) │ (podman/docker)│ (CPU gov / GPU / NIC)     │
├────────────┴────────────────┴───────────────────────────┤
│              Security Layer                             │
│  AppArmor profiles · seccomp JSON · Ed25519 signing     │
└─────────────────────────────────────────────────────────┘
```

---

## Project Status

Gate-OS is pre-alpha with no release. Verified: the CI ISO build and unattended BIOS and UEFI boot proofs. Test suite: 570 passed, 1 skipped (2026-11-29). Coverage: 92% on `gateos_manager`, `gateos_mcp` and `ultra_ai_mcp`, measured before the latest changes. The CI coverage gate is 70%. See the [roadmap](ROADMAP.md) and [audit](AUDIT.md) for what remains.

---

## License

Gate-OS is licensed under the [GNU General Public License v3.0](https://github.com/Ultra-Cube/Gate-OS/blob/main/LICENSE).
