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

# S6 — xDEX-UI (maintained eDEX-UI fork)

- **Classification:** A — `andreas-hartmann/xdex-ui`, GPL-3.0, Electron app (JS/HTML/CSS)
- **Mode:** read source (shallow clone → `/work/xdex-ui`); runtime not exercised
- **Why this fork:** eDEX-UI upstream archived Oct 2021; xDEX-UI is the actively maintained
  continuation (v3.0.0, Electron 41, node-pty). Also reviewed `theelderemo/eDEX-UI-security-patched`
  (CVE fixes) and `ippitenin/EDEX-macOS` as alternates.
- **Confidence:** high on architecture/security surface (source read); medium on runtime UX.

## What it is

Fullscreen sci-fi terminal + system monitor. Real shell via **node-pty** per tab;
each terminal tab = a `Pty.spawn` + a **WebSocket server on a localhost port**
bridging renderer xterm.js ↔ pty. Classes: terminal, cpuinfo, ramwatcher, netstat,
conninfo, filesystem, locationGlobe, mediaPlayer, keyboard (OSK), sysinfo,
toplist, docReader, updateChecker, fuzzyFinder, hardwareInspector, audiofx, clock.

## Security posture (the important part for Gate-OS Security env)

**Good:**

- WebSocket `verifyClient` enforces: Origin must be `null`/`file://` (CVE-2023-30856
  cross-site WebSocket hijacking fix), remoteAddress must be loopback, and **only one
  client at a time** — a malicious website cannot drive the terminal.
- Themes/keyboard layouts/fonts live in `userData`, loaded as data.

**Weak (do not copy):**

- `nodeIntegration: true`, `contextIsolation: false`, `nodeIntegrationInSubFrames: false`,
  `webSecurity: true` — renderer has full Node access; one XSS = shell. For Gate-OS
  we keep `contextIsolation: true`, `nodeIntegration: false`, `sandbox: true`,
  preload-only IPC.
- `@electron/remote` enabled — broad main-process reach; avoid.
- GPL-3.0: usable as *study reference*; cannot copy code into proprietary/other-license
  components without GPL obligations. Recreate behavior, not code.

## Process model

- Single Electron main (`_boot.js`) spawns pty per terminal tab; WebSocket per port;
  IPC channel `terminal_channel-<port>` for resize/cwd tracking.
- CWD tracking polls the pty foreground process (`_cwd`) to feed the directory viewer.

## Theming / launching

- Themes = folders under `userData/themes` (CSS injection + assets); OSK layouts under
  `keyboards/`; fonts under `fonts/` — hot-reloadable without rebuild.
- "Launching tools" = it *is* the tool host (terminal); no external-app launcher.

## Implications for Gate-OS Security environment

1. **Reference architecture for a terminal-first env**: pty-per-session + loopback
   WebSocket/xterm.js frontend is proven and simple — but harden auth (token in URL or
   Unix socket, not just loopback+origin).
2. The CVE-2023-30856 pattern (verify Origin + loopback + single-client) is the minimum
   bar for ANY local control socket we ship — applies to gateos-manager WebSocket too
   (already partially covered by Phase 13 auth; add origin checks).
3. Never ship `nodeIntegration:true`/`contextIsolation:false` in our shell or micro-apps.
4. GPL boundary: eDEX-UI can inspire the Security env's "hacker aesthetic" but code must
   be original; keep it optional/pluggable, not the default shell.
5. On-screen keyboard + touch support pattern is relevant for the everyday/kiosk use.

## Limitations

- Static analysis only; Electron runtime not launched (no display in container).
- GPL-3.0 means findings inform design; no code reuse.
- Wayland-native behavior unverified (it's an X11/Chromium app).
