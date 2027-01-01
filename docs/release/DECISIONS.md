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

# Release decisions (PROMPT-1 §8)

## D1 — alpha.2 release status: **pre-release** (decided)

`v2.0.0-alpha.2` stays a **pre-release**, not "Latest".

Reasons:

- Installer GUI path, real hardware, Secure Boot and placeholder environment
  bundles are still unverified (§7 items open).
- The "Latest" badge signals stability to newcomers.
- The OTA updater only skips pre-releases unless `--include-prerelease` is
  used; marking an unfinished alpha as Latest could push it to update checks.

Revisit "Latest" at **beta** once the §7 gates are green.

## D2 — notes-only Releases for the 6 old tags: **yes** (decided)

Create Releases for the six historical tags containing **no installable ISO**,
marked **pre-release**, never "Latest", with a clear "no ISO — historical
notes" banner and content derived from `CHANGELOG.md`.

Precondition (must be verified before executing): the OTA updater **ignores
releases that have no installable asset** — add a test for this before
publishing the notes-only releases.

## D3 — shell technology (carried from ADR-0003, updated by S0 audit)

Keep the Plasma plasmoid + Look-and-Feel path with the Plasma-free `gatemenu`
QML module as the baseline. A standalone Qt6/QML layer-shell client reusing the
same module remains the fallback (option A) pending the PoC comparison and the
Plasma 5→6 decision. DDE remains a separate, blocked optional-session study:
the UbuntuDDE PPA is marked unsupported and untrusted, and no supported, signed
Noble package source has been verified. See
[`docs/ui-ux/desktop-integration.md`](../ui-ux/desktop-integration.md).

## D4 — desktop-session API credential for Gate Menu/Kodi bridge: **deferred** (open)

`gateos-api.service` writes its token to `/var/lib/gateos/api.token`
(`gateosd`-owned, mode 0600). The Plasma plasmoid and the Kodi bridge run
in the interactive `gateos` session and currently have **no** credential
path, so `ControlApiClient.baseUrl/token` stay empty and `MenuStore` uses
the `file://` fallback (`/usr/share/gateos/menus`). Menu browsing, the
EnterButton state machine and provider *declarations* therefore work on
the ISO today; live provider fetches, enter-state facts and `/switch`
calls need one of:

1. a second, user-scoped token file provisioned at session start
   (e.g. systemd `ExecStartPost` + `setfacl`, or a `gateos-menu-session`
   oneshot that installs a 0400 copy owned by `gateos`), or
2. a local relay socket with peer-credentials auth (more code, cleaner
   revocation), or
3. accepting the file:// fallback permanently for menus and keeping the
   API token out of the session entirely (switch then needs another
   privileged path).

Decision deferred to the ISO verification phase — it needs a real boot to
check casper user creation order and `/home/gateos` availability.
