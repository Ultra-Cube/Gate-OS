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

# Schedule Apply

> **Status:** early implementation, not yet verified. Source of truth: `schedule_apply()` in `gateos_manager/updater.py`. There is no `gateos schedule-apply` command, no systemd timer and no `--strategy`, `--interval` or `--poll-interval` option. Earlier versions of this page described those; they do not exist in the code.

After `gateos apply-update --yes` has staged a package and its `.ready` marker, `schedule_apply()` arranges installation at the next start of `gateos-api.service`.

## Strategies, in order

1. **systemd drop-in.** Writes `/etc/systemd/system/gateos-api.service.d/apply-update.conf` with `ExecStartPre=` lines that run `dpkg -i` on the staged `.deb`, then remove the package, the marker and the drop-in. Runs `systemctl daemon-reload`.
2. **Flag file.** If writing the drop-in raises `PermissionError`, writes the package path to `<GATEOS_UPDATE_DIR>/apply-at-boot.flag`. The code comments name `gate-os-updater.service` as the reader of this flag. No unit with that name exists in the repository; the shipped API unit is `gateos-api.service`.

If no `.ready` marker or no staged `.deb` exists, it raises `UpdateError`.

## Not yet verified

- Running the drop-in on a booted Gate-OS system.
- Any update flow against a real published release.
