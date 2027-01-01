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

# Gate-OS Kodi skin — project notes

Status: **minimal skeleton** (S7). This add-on is Gate-OS-owned; Kodi core
stays untouched. Current contents: `skin.xml`, `1080i/` with `Font.xml`,
`Colours.xml`, `Includes.xml` (shared `GateBackground`), and a minimal
`Home.xml` (title, tagline, environment-router button →
`plugin://service.gateos.bridge/`, Videos/Music/Pictures shortcuts).
`media/bg.png` is a generated 1×1 white pixel tinted via `colordiffuse`.

Before release:

- [ ] Verify in QEMU that Kodi installs/selects the skin and `Home.xml`
      renders (texture path resolution + `RunPlugin`/`ActivateWindow`
      builtins are **UNVERIFIED** until then).
- [ ] Choose/verify base skin license + attribution requirements (we ship
      original XML + generated pixel; no third-party artwork bundled).
- [ ] Implement `720p`/`1080p` variants (only `1080i` exists today).
- [ ] Poster-row home screen matching the Media `menu.json` sections,
      fed by the bridge's Kodi JSON-RPC helpers.
- [ ] RTL layout pass for Arabic labels.
- [ ] License record in `docs/LICENSES-ICONS.md`.
