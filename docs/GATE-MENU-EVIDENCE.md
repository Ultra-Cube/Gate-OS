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

# Gate Menu runtime evidence

A non-gating serial diagnostic that shows whether the `io.gateos.menu`
plasmoid is installed and loaded in the live session. It is separate from the
six-marker boot contract in `ci-markers.sh` and never changes a CI verdict.

## Lines

| Line | Meaning |
|---|---|
| `GATEOS-MENU: installed <yes\|no>` | `/usr/share/plasma/plasmoids/io.gateos.menu` exists with `metadata.json` or `metadata.desktop` |
| `GATEOS-MENU: plasmashell <running\|absent>` | `plasmashell` appeared within 120 s |
| `GATEOS-MENU: in-panel <yes\|no\|unknown>` | a panel widget of type `io.gateos.menu` exists, asked via `evaluateScript`. `unknown` means the query returned nothing usable |
| `GATEOS-MENU: menus <count>` | `menu.json` files under `/usr/share/gateos/menus` |

## Components

- `usr/lib/gateos/gate-menu-probe.sh`: the probe. Always exits 0.
- `etc/xdg/autostart/gateos-gate-menu-probe.desktop`: starts it in the Plasma session.
- `usr/lib/systemd/system/gateos-gate-menu-relay.service`: root relay from the journal to `/dev/ttyS0`.

## Why an autostart entry and not a systemd user unit

A user unit under `/usr/lib/systemd/user` is inert until enabled with
`systemctl --global enable`, which needs a hook edit, and a unit started before
the session environment is imported cannot reach the session bus. The XDG
autostart entry needs no enabling, runs after the session starts, and uses the
same mechanism KDE uses for other session helpers.

## Serial path

The live user may not be able to write `/dev/ttyS0`. The probe writes there
when it can. Otherwise it calls `logger -t gateos-gate-menu`, and the relay
unit follows that tag in the journal and writes to the serial port.

The hook `iso/config/hooks/0110-gate-menu.chroot` enables the relay with:

```sh
systemctl enable gateos-gate-menu-relay.service || log "WARNING: could not enable gateos-gate-menu-relay.service"
```

## Reporting in CI

`write_summary` in `scripts/qemu-boot-test.sh` prints a "gate menu (non-gating)" section with this line:

```sh
        { printf '\ngate menu (non-gating):\n'; grep -a 'GATEOS-MENU:' "$SERIAL_LOG" 2>/dev/null | tr -d '\r' | sed 's/^/  /'; } || true
```

`linger_for_menu` in the same script waits up to 240 s (`QEMU_BOOT_MENU_GRACE`) after a passing boot proof for the `GATEOS-MENU: menus` line. It does not change the verdict.

## Runs so far

| Run | Commit | Probe section |
|---|---|---|
| [46511309433](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46511309433/jobs) | `9210068` | First ISO containing the plasmoid. Probe lines not recorded in this document. |
| [46515608649](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46515608649/jobs) | `7daa4d8` | Empty: the harness stopped at `GATEOS-CI-OK` before the probe could report. |

Commit `f033c81` adds the bounded wait. No run with it is recorded here. **Whether the plasmoid renders or loads in plasmashell is unverified.**

## Unverified

Not yet run on a real Plasma session: that `evaluateScript` returns
`print()` output on Plasma 5.27, that the journal relay ordering reaches the
serial log before the test deadline, and that the autostart runs after the
panel exists (the probe retries for up to 120 s).

## Result — run 46591948194 (commit f033c81, 2026-11-30)

The probe reported on both firmwares, inside the live Plasma 5.27 session:

| Line | BIOS | UEFI |
|---|---|---|
| `GATEOS-MENU: installed` | yes | yes |
| `GATEOS-MENU: plasmashell` | running | running |
| `GATEOS-MENU: in-panel` | yes | yes |
| `GATEOS-MENU: menus` | 7 | 7 |

Reported about 150 s after boot under TCG. Each line appears twice in the
serial log, once forwarded by journald to the console and once by the relay.
That duplication is cosmetic.

**What this proves:** the plasmoid package is installed, plasmashell runs,
the seed script added a widget with plugin id `io.gateos.menu` to the first
panel, and all seven menu files are present.

**What it does not prove:** that the QML loaded without errors. When an applet
fails to load, Plasma shows an error placeholder that keeps the same plugin
id, so `in-panel yes` cannot tell a working menu from a broken one. The next
step is to read plasmashell's QML errors from the journal in the probe, and to
take a screendump with the menu open.

## QML errors — runs 46691730716 and 46698422950

The probe gained a fifth line, `GATEOS-MENU: qml-errors <count> [first
message]`. It counts plasmashell log lines that name this plasmoid's own QML
files, so unrelated Plasma messages do not count.

| Run | Commit | BIOS | UEFI |
|---|---|---|---|
| 46691730716 | f753408 | `qml-errors 1 contents/ui/gatemenu/MenuTile.qml:21:5: Cannot override FINAL property` | same |
| 46698422950 | de7dcc9 | `qml-errors 0` | `qml-errors 0` |

The first run found a real defect. A custom `property string locale` on a
`Button` clashed with Qt Quick Controls' own `Control.locale`, which is FINAL,
so the tile component never loaded. The widget sat in the panel with no
working tiles. Renaming the property to `localeName` in all five components
fixed it. `tests/test_gate_menu_qml_static.py` now rejects any redeclared
Control, AbstractButton or Item property.

Because the probe caught that error, it is shown to read the right log
source. `qml-errors 0` is therefore meaningful evidence that the plasmoid's
QML loads without errors in the live Plasma 5.27 session.

Still not verified: what the menu looks like and how it behaves (opening it,
browsing environments, RTL). That needs a screendump with the menu open, or a
person at a VM.

## Visual check — runs 47040599095 to 47195408673

The QML-error probe could not see the screen. The boot proof now takes screendumps, measures how much of the screen is lit (`scripts/ci/screen_stats.py`), opens the menu with its global shortcut Meta+Alt+G and keeps `<iso>.menu.png`.

| Run | What the screenshot showed | Cause | Fix |
|---|---|---|---|
| 47040599095 | [Black screen with a cursor](images/black-screen-before-fix.png), lit 0.0% | The session came up on X11 (casper's `/etc/sddm.conf` overrides our drop-in), and `kwin_x11` segfaulted on llvmpipe in a restart loop | `gateos-sddm-session.service` selects Plasma Wayland |
| 47090776339 | Black, lit 0.00% | `kwin_wayland`: *Failed to create AR24 framebuffer* on QEMU std VGA / bochs-drm | A systemd user environment generator sets `KWIN_COMPOSE=Q` when there is no GPU render node |
| 47094295711 | [Full desktop](images/live-desktop.png), lit 99.99% | — | The screen check becomes a gate (exit 16 below 20% lit) |
| 47108350946 | Menu opens, but tiles and sidebar are empty | `org.kde.desktop` paints a Button's label in its background, which the tiles override | Explicit `IconLabel` content items |
| 47188139263 | Labels and sidebar icons show; app icons are solid black squares | Theme icons were tinted like mask icons | Tint only `gateos:` icons |
| 47195408673 | [Menu correct](images/gate-menu-open.png): seven environment icons, Everyday tiles with real icons, bottom row | — | — |

Still not checked visually: tile actions (launching an app, the switch confirmation), Arabic right-to-left layout, the other six environment menus, and the installed system's desktop.
