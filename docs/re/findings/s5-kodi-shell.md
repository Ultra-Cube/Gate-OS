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

# S5 — Kodi as a media shell + external app launching

- **Classification:** A — Kodi GPL-2.0-or-later; skins/addons have per-package licenses
  (check each skin; e.g. Arctic Zephyr family licensing varies)
- **Mode:** read docs (kodi.wiki) + known addon mechanism; no binary RE needed
- **Confidence:** high for launch mechanisms (documented builtins); medium for
  full-screen-shell UX details.

## Running Kodi as a full-screen shell

- Kodi is a self-contained fullscreen UI (own window/renderer); it can be the session
  app — Gate-OS Media env can autostart `kodi-standalone` (or `kodi` with its own VT)
  and return to the shell on exit. No compositor-level tricks needed beyond a
  `.desktop` session or gateos-manager launching it fullscreen.
- Input: keyboard/mouse/gamepad native; CEC for TV; touch partial.

## Launching external apps from Kodi (verified mechanisms)

1. **`playercorefactory.xml` (userdata)** — declares `<player type="ExternalPlayer">`
   with filename+args+rules; appears under "Play using…". For *media playback*,
   not arbitrary apps — but the same pattern generalizes.
2. **Skin button `onclick` builtins** — any skin control can run
   `RunAddon(id)`, `RunPlugin(path)`, `RunScript(script[,args])`,
   `ActivateWindow(window)`, and legacy `\XBMC.System.Exec(path)\`.
   → A Gate-OS skin can expose "exit to shell"/"open file manager" buttons calling
   our own addon/script.
3. **Our own Kodi addon/script** (Python, in `~/.kodi/addons/`) — cleanest:
   a small `gateos-bridge` addon exposing `RunScript(gateos-bridge?command=…)`
   which calls back to gateos-manager over localhost API/WebSocket to switch envs
   or launch desktop apps. Kodi Python has full stdlib — trivial bridge.
4. **Advanced Launcher / AKL addons** — community game/rom launchers; heavyweight,
   GPL; prefer our own minimal bridge for v2.
5. **JSON-RPC** (`localhost:9090/jsonrpc`, optional HTTP) — remote control API;
   gateos-manager could poll/command Kodi (now playing, launch via
   `Player.Open`, `Input.ExecuteCommand`). Useful for "Now Playing" tiles in
   Gate Menu (live tile data-provider hook!).

## Skins

- Skin = XML window files + textures + fonts; must follow Kodi's XML schema and
  resolution includes (1080p etc.). Licensing per skin — do NOT ship a commercial
ed skin; write our own "Gate-OS Media" skin or use a permissively-licensed base
(check each; many are GPL/CC-BY — attribution required).
- Reuse implication: our media env branding ≠ copying a skin; write original XML.

## Implications for Gate-OS Media env (I7)

1. Ship Kodi + a minimal custom skin + `gateos-bridge` addon; addon handles
   env-switch/launch requests to gateos-manager (localhost, token auth).
2. Enable JSON-RPC with auth for Now-Playing/live-tile data (M8 data providers).
3. CEC + gamepad passthrough tested in I7 gates; document `kodi-standalone` VT.
4. License audit: Kodi GPL-2.0 fine; verify skin/addon licenses before bundling.
5. Alternative considered: Jellyfin Media Player (MPV-based) — lighter but less
   "living-room OS"; Kodi remains the right shell per spec.

## Limitations

- Docs-level study; no Kodi runtime test yet (I7). Verify `XBMC.System.Exec`
  availability on Linux builds (it's legacy; prefer addon+RunScript path).
