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

# S1 — Open-source web OS simulators

- **Classification:** A (open source; per-repo licenses checked)
- **Mode:** read source directly (preferred over RE for Class A); Craft Anything not needed
- **Targets studied:**
  - `airshift1/OrbitOS` — MIT, React 19 + TS + Vite + Zustand, ~23 apps
  - `infinition/AcidOS` — MIT, React 18 via CDN + Babel standalone, single `app.jsx` (1,909 lines)
  - `ronbodnar/ronos` — GPL-3.0, React+TS (README-level only)
  - `tahaviw/Web-Os` — JS/React (README-level; license not confirmed → treat source-read only, no asset reuse)
- **Method:** shallow clones into `gateos-re` container (`/work/orbitos`, `/work/acidos`); source reading of stores, shell, lib.
- **Confidence:** high for OrbitOS/AcidOS architecture; medium for RonOS/Web-Os (README only).
- **Evidence:** container clones (not committed); key files cited inline.

## OrbitOS architecture (most complete reference)

- **Window manager:** Zustand store (`src/stores/useWindowStore.ts`, 311 lines).
  Flat `WindowState` rects + `zIndex` + `workspace` (4 virtual desktops). Single `topZIndex`
  counter; focus = max z among visible. `openWindow` cascades via `CASCADE_STEP=30`.
  `beginDrag` exits maximized/snap state keeping cursor on title bar; `snapWindow` applies
  precomputed zone rects with a transient `snapPreview` overlay.
- **App registry:** `src/apps/registry` maps `AppId` → `{name, icon, defaultWidth/Height,
  singleInstance}`. `launchApp` (`src/lib/launch.ts`) enforces single-instance focus,
  pushes to recents, plays sound. Apps are React components wrapped in OS-managed windows.
- **State split:** per-domain Zustand stores — windows, filesystem (253 lines, virtual FS),
  notifications, profile, system, notes. Session restore via `hydrate()` snapshot.
- **Shell components:** BootScreen, StartMenu, Taskbar, Spotlight (`Ctrl+K`), QuickPanel,
  Window + SnapOverlay + AppErrorBoundary (per-window crash isolation), ContextMenu,
  SaveDialog/FileDialogs, Desktop.
- **Window styles:** 6 themes (Flat/Dots/Traffic/Linux/Y2K/Aero); snap tiling 8-way;
  keyboard shortcuts via `useKeyboardShortcuts`; mobile = one full-screen window.
- **Security extras worth noting:** `security.ts`, `fsGuards.ts`, `SECURITY_AUDIT.md`,
  `security-headers.ts`, vercel.json headers — they take browser-side hardening seriously.

## AcidOS (minimal counter-example)

- Everything in one 1,909-line `app.jsx`: window state as `useState`, drag/resize via
  pointer offsets, widgets + layout persisted to `localStorage` (`w-*` keys), dark/light/
  cyberpunk themes. No framework state management, no tests, CDN React+Tailwind+Babel.
- Useful as the "simplest thing that works" baseline; not a model for Gate-OS scale.

## Implications for Gate-OS "Live" page / Gate Menu

1. **Window model:** flat rect + zIndex + workspace is sufficient for a web simulator;
   Gate-OS Live should adopt workspace-aware windows if it doesn't already.
2. **App registry pattern** (`AppId → metadata + component`, single-instance flag,
   recents) maps directly onto Gate-OS's environment `menu.json` app entries —
   same shape can drive both real menu and web simulator (supports M13 compatibility goal).
3. **Per-window error boundary** — a crashing micro-app must never take down the shell;
   required for I8 AI-native micro-apps too.
4. **State:** Zustand-style per-domain stores; persist via explicit `hydrate` snapshots
   (session restore) rather than ad-hoc localStorage keys.
5. **Spotlight/search** (`Ctrl+K`) is the expected global-search UX — matches unified-search phase.
6. **Do NOT copy:** OrbitOS widget set, wallpapers, fonts (IBM Plex/Newsreader are OFL —
   usable with attribution if wanted), icon choices. Learn patterns, write own code.
7. RTL: neither reference handles RTL seriously → Gate-OS RTL requirement (M11) is a
   differentiator; budget real testing, don't assume flexbox `dir=rtl` is enough.

## Limitations

- Did not run either app; analysis is static. Runtime perf claims unverified.
- RonOS/Web-Os only README-level; revisit if a second opinion is needed.
- Craft Anything `rebuild` not exercised (builder backend not signed in — ADR-0001).
