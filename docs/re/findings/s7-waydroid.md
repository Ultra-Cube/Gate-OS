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

# S7 — Waydroid integration

- **Classification:** A — `waydroid/waydroid` (Apache-2.0 tooling; LineageOS-based
  images carry their own licenses; GApps deliberately excluded)
- **Mode:** read source (`/work/waydroid` clone) + official docs (docs.waydro.id)
- **Confidence:** high for integration model; medium for GPU/perf edge cases.

## Architecture (verified from README + repo)

- Container-based: Linux namespaces (user, pid, uts, net, mount, ipc) run a full
  Android 13 system (LineageOS-based minimal image). Direct hardware access inside
  the container — GPU via host drivers.
- Manager = Python CLI (`waydroid.py`, `tools/actions/*`: container_manager,
  session_manager, app_manager, initializer, prop, status, upgrader, bugreport)
  - D-Bus services (`tools/services/`: hardware, notification, clipboard,
  user managers) + systemd units in `systemd/`.
- Sessions: `waydroid session start` (no sudo) + `sudo waydroid container start`.
  GUI modes: `show-full-ui` (fullscreen Android UI) vs **multi-window** via
  `waydroid prop set persist.waydroid.multi_windows true`.

## Wayland integration

- Waydroid renders through the host **Wayland session** (requires Wayland, not X11 —
  Ubuntu 22.04+ docs stress this). Android surfaces become native Wayland windows
  in multi-window mode; `show-full-ui` = single fullscreen surface.
- Works under mutter/weston/wayfire/cage — docs give per-compositor session files.
  **Wayland-only session is a documented, supported config** (relevant to Gate-OS
  which defaults Wayland).

## File sharing

- No built-in shared-folder service: use `mount --bind ~/Documents
  ~/.local/share/waydroid/data/media/0/Documents` (per-folder), or `bindfs --mirror`
  for ownership-mapped whole-storage mount. Media appears under Android
  `/sdcard/` paths (Documents/Download/Music/Pictures/Movies conventions).
- Implication: Gate-OS should automate bind-mounts per environment at setup, not
  expect users to do it.

## Input / gamepad / resources

- Input forwarded through Wayland; Android sees touch+keyboard+gamepad via the
  session. On-screen keyboard can be disabled (`docs/faq/disable-on-screen-keyboard`).
- GPU: direct rendering; **no GPU passthrough needed**; VM/nVidia-unsupported cases
  documented. Resource control via host cgroups — Gate-OS can cap Waydroid's slice.
- Clipboard + notifications bridged via the D-Bus services above.

## AppArmor / security

- Waydroid upstream ships AppArmor profiles for its components (deb packaging);
  container itself uses namespaces — the security boundary is Linux namespaces +
  the minimal image, NOT a VM. For Gate-OS Security env, treat Waydroid as
  **untrusted-code-adjacent**: keep it in Everyday/Gaming, never inside the
  Security environment's isolated context.

## Implications for Gate-OS

1. **Everyday + Gaming envs**: package `waydroid` + `android-tools` (adb for the
   "phone-style launcher" tests in I4/I5). Multi-window = default for desktop use;
   full-ui only for kiosk/tv mode.
2. Session lifecycle belongs to gateos-manager: `container start` needs root/polkit
   — define a polkit rule or systemd unit, don't run sudo from the shell.
3. Shared folders: provision bind-mounts in the env manifest (`mounts:` already
   supported per Phase-13 manifest schema — verify media/0 path mapping).
4. OTA images: pin image version + checksums; images come from ota.waydro.id —
   supply-chain entry for SBOM/license audit (LineageOS Apache/GPL mix).
5. Wayland-only session aligns with I0's "Wayland default" decision — good.
6. Backup: Seedvault documented for app-data backup.

## Limitations

- No runtime test in container (needs kernel binder/ashmem + GPU — do in QEMU/ISO phase).
- Prop list details in docs.waydro.id/usage/waydroid-prop-options (multi_windows,
  cursor, etc.) — pull exact keys when implementing I4.
