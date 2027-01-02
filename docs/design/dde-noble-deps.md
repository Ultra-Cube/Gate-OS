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

# dde-launcher build dependencies on Ubuntu 24.04 (noble)

Status: availability checked by reading the package search pages; nothing was built yet. The CI
probe [dde-launcher-build.yml](https://github.com/Ultra-Cube/Gate-OS/blob/main/.github/workflows/dde-launcher-build.yml)
will confirm. Sources: `debian/control` and `CMakeLists.txt` of
[linuxdeepin/dde-launcher](https://github.com/linuxdeepin/dde-launcher) (master), and
`https://packages.ubuntu.com/search?keywords=<name>&searchon=names&suite=noble&section=all`.

## Build dependencies

| Package | Needed by | Noble version | Constraint in debian/control |
| --- | --- | --- | --- |
| `libdtkwidget-dev` | Dtk Widget | 5.5.48-3build4 (universe) | >= 5.4.19, met |
| `libdtkgui-dev` | Dtk Gui | 5.5.25-2build4 (universe) | >= 5.4.13, met |
| `libdtkcore-dev` | Dtk Core | 5.5.33-2ubuntu5 (universe) | >= 5.4.14, met |
| `libdtkcore5-bin` | DTK tools | 5.5.33-2ubuntu5 (universe) | none |
| `libdtkcommon-dev` | `find_package(DtkTools)` | 5.5.23-3build1 (universe) | not in control; added by us |
| `libgsettings-qt-dev` | `gsettings-qt` | 0.2-5build3 (universe) | none |
| `libxcb-ewmh-dev` | `xcb-ewmh` | 0.4.1-1.1build3 | none |
| `libqt5x11extras5-dev` | Qt5 X11Extras | 5.15.13-1 (universe) | none |
| `qtbase5-private-dev` | Qt5Gui Private | 5.15.13+dfsg-1ubuntu1 (universe) | none |
| `qttools5-dev-tools` | `lrelease` | 5.15.13-1 (universe) | none |
| `libqt5svg5-dev` | Qt5 Svg | 5.15.13-1 (universe) | none |

Not looked up individually (standard archive packages, assumed available): `qtbase5-dev`, `cmake`,
`pkg-config`, `libglib2.0-dev`, `libgtest-dev`, `libgmock-dev`, `build-essential`. The CI run
is the check for these.

`dde-qt-dbus-factory` / `libdframeworkdbus-dev` is not listed in the launcher's `debian/control`
or `CMakeLists.txt`, so it is not installed. The launcher generates its D-Bus proxies with
`dtk-xml2cpp` at configure time.

## Runtime dependencies (debian/control Depends)

| Package | In noble |
| --- | --- |
| `dde-daemon` | Not found (name search `dde` lists no such package) |
| `startdde` | Not found |
| `lastore-daemon` | Not found |
| `deepin-desktop-schemas` | Not found |
| `qtxdg-dev-tools`, `libxcb-util1` | Not looked up |

The DDE session services the launcher talks to over D-Bus are therefore absent from noble. The
build probe lists the D-Bus names it finds in the sources in `dbus-services.txt` and the ones
without a service file on the runner in `dbus-services-missing.txt`. Both lists mix service and
interface names, because they come from a text search.
