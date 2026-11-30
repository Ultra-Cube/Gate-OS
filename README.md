# Gate-OS

<div align="center">

![Gate-OS logo](assets/logo.svg)

**One open-source Linux workstation that changes shape: gaming, development, design, media, security and business environments on a single Ubuntu 24.04 base.**

[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](LICENSE)
[![CI](https://github.com/Ultra-Cube/Gate-OS/actions/workflows/ci.yml/badge.svg)](https://github.com/Ultra-Cube/Gate-OS/actions/workflows/ci.yml)
[![Status](https://img.shields.io/badge/status-pre--alpha-orange.svg)](docs/ROADMAP.md)

</div>

**Gate-OS is built by Ultra Cube and belongs to the Ultra Zone community.** Ultra Cube is the company behind Ultra Zone, a developer-focused community dedicated to open-source innovation, collaboration, and building impactful software projects. All Ultra Zone releases are open source and freely available for developers to explore, use, modify, and contribute to. Our mission is to empower developers, encourage knowledge sharing, and create an environment where innovative ideas can grow into meaningful projects that benefit the global developer community. Through this initiative, Ultra Cube aims to bring developers together to build large-scale, useful, and sustainable open-source solutions that push the boundaries of technology and make a lasting impact. **Build together. Innovate freely. Open source for everyone.** Ultra Zone: https://ultra-zone.ucubetech.com/ · Ultra Cube team: https://github.com/orgs/Ultra-Cube/teams/ultra-zone

---

## Status: pre-alpha, no release

Gate-OS is an early open-source Linux distribution project. Read this section before anything else.

| Question | Answer | Evidence |
|---|---|---|
| Is there a release? | **No.** No signed ISO, no download page. | [docs/INSTALL.md](docs/INSTALL.md) |
| Does an ISO build? | Yes, in CI, from the `iso/` live-build tree. | [CI run 46437480171](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46437480171/jobs), commit `23943d7` |
| How big is it? | About 1.8 GiB, inside the 3.0 GiB budget. | same run, [ADR-0002](docs/decisions/ADR-0002-i0-base-stack.md) |
| Does it boot? | In QEMU only. BIOS and UEFI both reach the final serial marker `GATEOS-CI-OK` with no keystroke. | same run |
| Can I install it to disk? | **Not yet.** A Calamares configuration exists but has never been run end to end. The scripted install proof is in progress, not yet passing. | [docs/ROADMAP.md](docs/ROADMAP.md), item I2; [docs/INSTALL-TEST.md](docs/INSTALL-TEST.md) |
| Real hardware? | **Not verified.** | none |
| Secure Boot? | **Not supported.** The GRUB binary is unsigned. | [docs/INSTALL.md](docs/INSTALL.md) |
| Are the security controls on? | In code, yes by default (`GATEOS_SECURITY_ENFORCE=0` relaxes them). The live image relaxes manifest signatures and digest pins; isolation flags are not attached by default. | [docs/AUDIT.md](docs/AUDIT.md) |
| Tests | 592 passed, 1 skipped (local run, Python 3.14, 2026-11-30). | [tests/](tests/) |

The Python manager also works on its own for development, without the ISO. See [Quick start for developers](#quick-start-for-developers).

## What Gate-OS is

Most Linux distributions ship one edition per purpose and make you reboot or multi-boot to change roles. Gate-OS aims to ship **one adaptable edition**. A work environment is defined as code: a manifest, a container bundle and a resource profile. Switching environments is an API or CLI call that runs a pipeline with rollback, not a reinstall.

Planned pillars:

1. **Open source and free.** GPL-3.0-or-later. See [LICENSE](LICENSE).
2. **One edition.** A single adaptable system, not a family of spins.
3. **Switchable environments** without a reboot, each isolated from the others.
4. **A small core.** Heavy environments arrive as opt-in, signed, digest-pinned packs rather than being baked into the base image.
5. **Optional local AI layer** ([Ultra AI](https://github.com/Ultra-Cube/Ultra-AI)) that proposes interface changes the user previews and can revert. Only an offline mock contract exists today; see [docs/ai-native/SPEC.md](docs/ai-native/SPEC.md).

## Architecture

```mermaid
flowchart TB
    subgraph Image["Live ISO (live-build, Ubuntu 24.04 noble, amd64)"]
        Boot["isolinux and GRUB boot chain"] --> Casper["casper live filesystem"]
        Casper --> Plasma["KDE Plasma session"]
        Plasma --> Menu["Gate Menu and sidebar (planned)"]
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
    Ctr --> Envs["Environments: Gaming, Development, Design, Media, Security, Business, Everyday"]
    Manifest --> Sign["Ed25519 signing and digest pins (opt-in)"]
```

Design detail: [docs/architecture/INTEGRATION.md](docs/architecture/INTEGRATION.md), [docs/diagrams/system-architecture.md](docs/diagrams/system-architecture.md).

The base-image decisions (live-build, KDE Plasma on Wayland with an X11 fallback, Calamares as installer) are recorded in [ADR-0001](docs/decisions/ADR-0001-ubuntu-wayland-installer.md) and [ADR-0002](docs/decisions/ADR-0002-i0-base-stack.md).

## The seven environments

Each row states what exists in the repository today, not what is planned.

| Environment | Manifest | AppArmor profile | Status |
|---|---|---|---|
| Everyday | None | None | Planned. Android layer (Waydroid) is a study only. |
| Gaming | `examples/environments/gaming.yaml` | Yes | Manifest only. GPU mode is a stub. Image uses a mutable tag. |
| Development | `examples/environments/dev.yaml` | Yes | Manifest only. |
| Design | `examples/environments/design.yaml` | Yes | Manifest only. Images use mutable tags. |
| Media | None | Yes | Planned. Kodi shell is a study only. |
| Security | `examples/environments/security.yaml` | Yes, plus a seccomp profile | Manifest only. One image path is a placeholder. |
| Business | None | None | Planned. Odoo is a study only. |

No environment is packaged into the ISO. Source: [examples/](examples/README.md), `profiles/`, [docs/AUDIT.md](docs/AUDIT.md).

## What works today

| Capability | State |
|---|---|
| Manifest loading and JSON-Schema validation | Works, tested. |
| Switch pipeline with best-effort rollback | Works in dry-run and with mocked runtimes. Not proven against real containers. |
| Control API, token auth, rate limiting, WebSocket status | Works. Authentication fails closed when no credential is configured; read endpoints require auth. |
| Ed25519 manifest signing (`gateos sign`, `verify`, `gen-keypair`) | Works as a tool. `switch_environment` enforces it by default; the live image relaxes it because no shipped manifest is signed. |
| Container isolation flags | Resource limits come from manifests. `cap-drop ALL` and a read-only root are not attached by default. |
| Prometheus metrics and OTLP export | Works. |
| Plugin hooks | Works. Signatures are verified against the host key directory; hooks run in-process. |
| Live ISO build and unattended boot proof | Works in CI. |
| Installer (passing test), Gate Menu in the image, signed release, ISO SBOM | Not done. Gate Menu schemas, menus, a QML skeleton and a web simulator exist, never run in a renderer. |

The full claims-versus-evidence table is in [docs/AUDIT.md](docs/AUDIT.md).

## Try it

### Test ISO (virtual machine)

The ISO is a CI artifact only. Follow [docs/INSTALL.md](docs/INSTALL.md) to download it, verify the SHA-256, and boot it in QEMU or VirtualBox. USB instructions (dd, Rufus, balenaEtcher) are there too, with the warning that you cannot install to disk yet.

### Build the ISO yourself

Follow [docs/BUILDING.md](docs/BUILDING.md). Builds need a Linux host with root, or a GitHub-hosted `ubuntu-24.04` runner. WSL2 is not supported.

```bash
bash iso/preflight.sh --verbose        # static checks, no root
sudo bash iso/build.sh --output dist/iso
```

### Quick start for developers

Requires Python 3.10 or newer.

```bash
git clone https://github.com/Ultra-Cube/Gate-OS.git
cd Gate-OS
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
make test
gateos validate examples/environments/dev.yaml
```

Run the control API and generate a token:

```bash
gateos gen-token
gateos api
```

Configuration reference: [docs/getting-started/configuration.md](docs/getting-started/configuration.md). API reference: [docs/api/control-api.md](docs/api/control-api.md).

## Security posture

Gate-OS is **not** claimed to be production-ready. State as of 2026-11-30:

- No `shell=True` at review time and no committed secrets.
- Controls enforce by default in code (`gateos_manager/security/posture.py`): fail-closed API auth, pinned OIDC algorithm with required audience, authenticated read endpoints, plugin signature verification, resource limits, posture-driven OTA and switch checks. `GATEOS_SECURITY_ENFORCE=0` relaxes them.
- The live image's `gateos-api.service` sets `GATEOS_REQUIRE_MANIFEST_SIGNATURES=0` and `GATEOS_REQUIRE_DIGESTS=0`, because no shipped manifest is signed and example images are placeholders.
- Still open: isolation flags (`cap-drop ALL`, read-only root) are not attached by default, manifests are unsigned, images are not pinned, and Secure Boot is unsupported.

Details and file references: [docs/AUDIT.md](docs/AUDIT.md), [docs/security/overview.md](docs/security/overview.md), [SECURITY.md](SECURITY.md). Report vulnerabilities through the process in `SECURITY.md`.

## Roadmap

The only plan of record is [docs/ROADMAP.md](docs/ROADMAP.md). It keeps the six Steel Gate phases and breaks the ISO work into I0 to I9. Done with evidence: live ISO builds, BIOS and UEFI boot proof, wheel packaging fix, the security items listed above. Next: get the scripted install proof green (I2), package the Gate Menu into the image (I3), isolation defaults, sign manifests and pin images, then checksums, SBOM and signing (I9). Version history: [CHANGELOG.md](CHANGELOG.md). Task board: [TODO.md](TODO.md).
## Documentation

| Topic | Link |
|---|---|
| Documentation home | [docs/index.md](docs/index.md) |
| Install and try the ISO | [docs/INSTALL.md](docs/INSTALL.md) |
| Build the ISO | [docs/BUILDING.md](docs/BUILDING.md) |
| Roadmap | [docs/ROADMAP.md](docs/ROADMAP.md) |
| Audit | [docs/AUDIT.md](docs/AUDIT.md) |
| Architecture | [docs/architecture/INTEGRATION.md](docs/architecture/INTEGRATION.md) |
| Design concepts | [docs/design/README.md](docs/design/README.md) |
| Third-party licenses | [docs/LICENSES-AND-THIRD-PARTY.md](docs/LICENSES-AND-THIRD-PARTY.md) |
| Reverse-engineering findings | [docs/re/TARGET-REGISTER.md](docs/re/TARGET-REGISTER.md) |
| Reviews | [docs/review/EXECUTION-PLAN.md](docs/review/EXECUTION-PLAN.md) |

## Contributing

Contributions are welcome in code, tests, documentation, design and hardware testing. Start with [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md). Good first areas: replacing mutable image tags in the example manifests with digests, writing the Calamares configuration, and logging boots on real hardware.

## FAQ

**Is Gate-OS a new Linux kernel or a fork of Ubuntu?** Neither. It is an Ubuntu 24.04 LTS based image built with live-build, plus a manager service and a shell layer.

**Can I use it as my daily system?** No. There is no installer and no real-hardware testing.

**Which architectures?** amd64 first ([ADR-0001](docs/decisions/ADR-0001-ubuntu-wayland-installer.md)). Nothing else is tested.

**Is the license permissive?** The code is GPL-3.0-or-later. Bundled upstream components keep their own licenses, tracked in [docs/LICENSES-AND-THIRD-PARTY.md](docs/LICENSES-AND-THIRD-PARTY.md).

## License

GPL-3.0-or-later. See [LICENSE](LICENSE).

---

**Gate-OS is built by Ultra Cube and belongs to the Ultra Zone community.** Ultra Cube is the company behind Ultra Zone, a developer-focused community dedicated to open-source innovation, collaboration, and building impactful software projects. All Ultra Zone releases are open source and freely available for developers to explore, use, modify, and contribute to. Our mission is to empower developers, encourage knowledge sharing, and create an environment where innovative ideas can grow into meaningful projects that benefit the global developer community. Through this initiative, Ultra Cube aims to bring developers together to build large-scale, useful, and sustainable open-source solutions that push the boundaries of technology and make a lasting impact. **Build together. Innovate freely. Open source for everyone.** Ultra Zone: https://ultra-zone.ucubetech.com/ · Ultra Cube team: https://github.com/orgs/Ultra-Cube/teams/ultra-zone
