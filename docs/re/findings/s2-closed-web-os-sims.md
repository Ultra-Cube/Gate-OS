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

# S2 — Closed web OS simulators (clean-room UX study)

- **Target:** `https://www.meqly.com/` ("Meqly OS" — browser-based desktop environment by Tariqul Islam)
- **Class:** C — third-party, closed, publicly viewable. **Clean room only.** No source, assets, or text copied.
- **Mode:** clean-room (headless Chromium, Playwright, container `gateos-re`). No login, no DRM circumvention.
- **Date:** 2026-11-27
- **Confidence:** medium — DOM/CSS metrics verified; **visual review limited** (see Limitations).

## Method

1. Loaded `https://www.meqly.com/` in headless Chromium at 1440/768/390 widths; waited for `networkidle`.
2. Captured full-page + viewport screenshots → `docs/re/evidence/captures/meqly-*.png`.
3. Extracted computed styles: background/color/font stacks, font-size scale, border-radius scale, heading texts, nav/button inventory, ARIA roles.
4. Raw token dump → `docs/re/evidence/captures/meqly-tokens.json`.
5. Attempted interaction probes (button inventory, "Launch Live OS" click) — the simulator is embedded in the landing page itself.

## What was observed (observable facts only)

### Information architecture

Single-page app: marketing sections (hero, app catalog, specifications, developer) **plus an embedded live OS demo** — the "Demo Simulator" section renders a working windowed environment inline, with theme switcher and app launcher visible without leaving the page.

### Windowing / shell features (from visible UI text)

- Multi-window workspace with **8-directional tiling/resizing** and snapping.
- **Spotlight command palette (Ctrl+K)** — search/launch entry point.
- **Action Center + widget drawers** (quick-settings style panels).
- Interactive virtual file system (VFS).
- ~**116 sandboxed applications** across categories: Productivity 17, Communication 15, Finance 16, Utilities 21, Games 15, Media 16, Business 16.
- Named subsystems visible in marketing copy: `useWindowManager.ts`, `vfsDatabase.ts`, `useSystemTelemetry.ts`, `useSpotlight.ts` — i.e. a Zustand-style hook architecture (consistent with OrbitOS finding in S1).
- Terminal emulator, code IDE, system monitor, 3D renderer (WebGPU/Vantage3D), WASM AOT compiler claims, "zero-trust sandbox" claims, IndexedDB persistence.

### Themes observed

Slate, Abstract, Polish, Solarized Sunset, Cyber Nebula, Matrix Grid — **6 named themes** switchable from the demo UI.

### Design tokens measured (1440px viewport)

- **Font stack:** system sans (`-apple-system, "Segoe UI", Roboto, "Noto Sans"…`); sizes observed: 8, 9, 10, 11, 12, 14, 16, 18, 20, 30, 36, 48, 96px — dense scale, large display headings (36–96px).
- **Radii:** 3–16px plus fully-rounded pills (`3.35e7px` = pill). Mixed sharp-ish + rounded language.
- **Color language:** near-black surfaces (`rgb(7,7,9)`, `oklch(0.21 …)`), off-white text (`oklch(0.967 …)`), one strong accent `rgb(99,102,241)` (indigo) + semantic set: emerald `rgb(16,185,129)`, rose `rgb(244,63,94)`, amber `rgb(245,158,11)`, violet `rgb(139,92,246)`, cyan `rgb(6,182,212)`. OKLCH used for surface/text tones — modern CSS color usage.
- **Layout:** fixed top nav (`z-[1000]`), Tailwind utility classes in DOM (`fixed top-0 left-0 right-0`).

## Implications for Gate-OS

1. **Embedded live demo on the marketing page** is a strong pattern: the "Live" simulator should be reachable without install and *be* the product tour. Confirms M13 direction (same `menu.json` drives real shell + web sim).
2. **Command palette (Ctrl+K)** as primary launcher maps directly to Gate Menu's unified search requirement — budget a palette component in the shell, not just a search box.
3. **8-direction tiling + Action Center + widget drawers** are the three interaction patterns users now expect from a "modern OS"; Gate Menu phases already cover tiles/widgets — tiling should be listed as a shell requirement for the Live page.
4. **Theme-per-environment precedent:** 6 themes ≈ our 7 environments; per-env accent color + tile pattern is validated by market precedent.
5. **Token scale:** keep a dense UI scale (8–16px body, 30–48px section heads) with pill radii for chips and 8–12px for cards — consistent with current Gate-OS token direction; record measured values as *reference only*, do not copy.
6. **Category-count catalog** (116 apps in 8 categories) suggests our app registry/manifest should support categories + counts early — already in `menu.json` groups design.

## Visual/geometry pass (DOM-measured, 2026-11-27 follow-up)

Deeper automated pass measuring element geometry + computed styles (supplements the token dump; still no human eyeball review):

- **Fixed top nav:** 1440×65 px, `position:fixed`, `backdrop-blur-md`, `bg-zinc-950/95`, bottom border `white/[0.18]` — a thin, blurred, near-opaque bar.
- **Hero demo simulator:** inside a `bg-zinc-950/20` panel (~800 px tall) containing **two overlapping window frames** — `absolute`, `rounded-xl` (12 px), `bg-zinc-95…`, sizes ~540×380 and ~520×380 px, offset ~285 px horizontally → deliberate overlapping-window composition. Active window carries an **indigo glow**: `box-shadow rgb(99,102,241) 0 0 25px` — accent color used as focus/active indicator.
- **Marketing cards:** `rounded-2xl` (16 px), `border-white/[0.12]`, zinc-900→950 gradients, same indigo glow on highlighted cards. Consistent radius ladder: 6 px (small controls) → 12 px (windows) → 16 px (cards) → pill.
- **Grid:** 12-col Tailwind grid, `gap-8`, sections separated by `border-t white/[0.18]` hairlines, `scroll-mt-24` anchors — long single-page narrative (~13,600 px at 1440w).
- **Palette confirmation:** zinc-950 family surfaces + white-alpha borders + single indigo accent + 5 semantic colors — a restrained dark-first system.

Evidence: `docs/re/evidence/captures/meqly-demo-viewport.png` (viewport shot of the demo section).

## Second target: windows93.net (resolved — earlier "failure" was a wait-time issue)

`https://www.windows93.net/` **does** render in headless Chromium — it needs `domcontentloaded` + ~30 s (BIOS POST sequence is deliberate, then Enter advances to desktop). Earlier empty captures were premature screenshots, not incompatibility.

### Observed (clean-room, Class C)

- **Boot ceremony as product:** green-on-black BIOS POST screen (`#c3ff00` on `#000`, Tomo BIOS font) showing realistic system info (CPU cores, GPU via SwiftShader, RAM, network) → boot → Windows-93-styled desktop. The *boot sequence itself is the UX* — a lesson for our Live page: a short branded boot/POST intro is cheap and memorable.
- **Desktop:** ~20 folder/app icons in a fixed grid — 68×68 px cells at ~68 px pitch, white 12 px labels, custom pixel fonts (`sserife`, `Tomo`). Icons are grouped conceptually (Editors, Emulators, Games, Network, Video, Viewers…) — category-folder model similar to our `menu.json` groups.
- **Taskbar:** full-width 30 px bar, classic gray `rgb(212,208,200)` (9x palette), `Start` button left, live clock right (`05:41`). Minimal — no system tray crowding observed.
- **Start menu:** Programs / Documents / Settings / Find (`Ctrl+p`) / Run / Reboot / Session — includes **Reboot and Session** (session switcher) entries.
- **Terminal app:** opens as a window with ASCII-art banner; prompt accepts commands — "type help or some JavaScript" (JS-evaluable terminal, playful but real).
- **Easter eggs/joke apps** ("Totally not a virus.Trust me..im a dolphin", "Crazy​Error", "Hydra​.exe") — personality through humor; Gate-OS could adopt a *restrained* version (one or two tasteful items, never at the cost of clarity).

### Implications added

1. **Boot/POST intro for the Live page** — a 3–5 s branded startup sequence is a differentiator; keep it skippable.
2. **Category-folder desktop model** independently validates `menu.json` named groups.
3. **Session/Reboot entries** in system menu → our power menu already planned; add "Session" (switch user/environment) explicitly.
4. **JS-evaluable terminal** is a delightful pattern for the dev/security environments — cheap to build, high charm.

Evidence: `w93-desktop-{390,768,1440}.png`, `w93-boot-1024.png`, `w93-terminal2.png`, `w93-start.png` in `docs/re/evidence/captures/`.

## Limitations

- Screenshots captured; visual review done via **DOM geometry + computed styles only** (no human eyeball pass yet — PNGs are in `evidence/captures/` for the user to review). Claims above are measured, not guessed.
- Interaction depth limited: did not exercise tiling, Spotlight, or apps end-to-end (would need session-persistent automation; Craft Anything `rebuild` blocked — no builder backend, see ADR-0001).
- ~~windows93.net headless-incompatible~~ — resolved: renders fine with `domcontentloaded` + extended waits; see section above.
- Marketing claims (WebGPU, WASM AOT, sandbox) are **unverified** — treat as positioning, not evidence.

## Evidence pointers

- `docs/re/evidence/captures/meqly-{390,768,1440}.png`, `meqly-1440-viewport.png`, `meqly-os-1440.png` (full OS section)
- `docs/re/evidence/captures/meqly-tokens.json` (computed styles, type scale, color list, headings, navs)
- `docs/re/evidence/captures/w93-{boot-1024,desktop-390,desktop-768,desktop-1440,terminal2,start}.png` — windows93.net boot + desktop + terminal + start menu
- Probe scripts: `/work/cleanroom_capture.py` in container `gateos-re` (ephemeral)
