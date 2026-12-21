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

# Environment brand names

Each environment manifest (`examples/environments/<id>.yaml`) carries an additive
`metadata.brand` field, and each Gate Menu definition (`menus/<dir>/menu.json`)
carries `meta.brand`. Ids, directories and existing `name`/`title` values are unchanged.
When `brand` is absent, consumers fall back to the old name
(`gateos_manager.manifest.loader.display_name`).

| id | menu dir | brand |
|---|---|---|
| `everyday` | `everyday` | `Stream-Everyday-Environment` |
| `gaming` | `gaming` | `StickBox-Gaming-Environment` |
| `dev` | `development` | `Lab-Development-Environment` |
| `design` | `design` | `Studio-Design-Environment` |
| `media` | `media` | `StageHubMedia-Environment` |
| `security` | `security` | `Sentinel-Security-Environment` |
| `business` | `business` | `Office-Business-Environment` |

!!! note "Naming inconsistency"
    `StageHubMedia-Environment` has no hyphen between `StageHub` and `Media`, unlike
    the others (`Stream-Everyday-…`, `StickBox-Gaming-…`). It is kept exactly as
    specified by the owner. Decide whether it should become `StageHub-Media-Environment`;
    changing it later means editing the manifest, menu and test, then re-signing the manifest.

Editing a manifest invalidates its `.sig`; re-sign with `gateos sign` (see `docs/security/signing.md`).
