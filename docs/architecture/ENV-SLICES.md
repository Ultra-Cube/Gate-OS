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

# Per-environment systemd slices

Every Gate-OS environment owns a cgroup slice, `gateos-<env>.slice`, shipped
under `iso/config/includes.chroot/usr/lib/systemd/system/`:

| Slice | CPUWeight | MemoryMax | Intended profile |
|---|---|---|---|
| `gateos-everyday.slice` | 400 | 4G | browser/office/comm — balanced default |
| `gateos-gaming.slice` | 800 | 6G | game launchers/streams — highest weight |
| `gateos-dev.slice` | 600 | 4G | IDEs, containers, toolchains |
| `gateos-design.slice` | 500 | 4G | creative suites (GIMP/Krita/Blender class) |
| `gateos-media.slice` | 500 | 4G | Kodi/shell-host + players |
| `gateos-security.slice` | 300 | 2G | analysis tools — deliberately small |
| `gateos-business.slice` | 300 | 2G | office/ERP light workloads |

## Inactive-environment policy (`backgroundPolicy.inactive`)

Manifest v2 components declare one of three policies for when their
environment is not active:

- **keep** — leave running (e.g. a download, a sync client, an SSH session).
  Safe default for anything with in-flight state.
- **freeze** — `systemctl freeze gateos-<env>.slice` (cgroup v2 freezer).
  Resume is instant and state is preserved, but freezing is **never**
  applied to databases mid-write, live audio/network streams, or active
  downloads without explicit user consent.
- **stop** — `systemctl stop` the unit; used for heavy shell-hosts and
  services that are cheap to restart (games, IDEs, Kodi).

Current state: the slice files ship in the image; the orchestrator does
not yet place containers/units into them — wiring is tracked as a
switch-engine TODO (`gateos_manager/switch/orchestrator.py`). Until then
the slices are inert resource ceilings, which is still useful: a runaway
environment process cannot exceed its MemoryMax.

## Rules

- Units belonging to an environment must set `Slice=gateos-<env>.slice`
  (or be started with `--slice=`) to land inside the cap.
- On switch, the orchestrator records the pre-switch state of every unit
  it stops so rollback can restore exactly that state — never assume
  "was inactive".
- A forced-failure switch must show rollback evidence on ISO
  (`docs/qa/menu-verification.md`, S8 row).
