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

# Deepin interface (dde-launcher) feasibility

Status: proposal, research only. No code in this change builds or ships dde-launcher.

The owner states the intended interface is the Deepin Desktop Environment, specifically
[linuxdeepin/dde-launcher](https://github.com/linuxdeepin/dde-launcher), and that Gate-OS must be
developed and built on a copy of it. This document records what was verified, compares three
ways to get there, and recommends a path.

Evidence labels: **Verified** means the cited URL was read on the research date. **Not verified**
means it was not read or not tested. Nothing below was built or booted.

## 1. What dde-launcher is, and what a fork implies

### 1.1 Facts

- Description: "DDE Launcher Application", the launcher of the Deepin Desktop Environment.
  Language C++ (Qt). Default branch `master`, last push 2025-06-24, not archived.
  Sources: [repo](https://github.com/linuxdeepin/dde-launcher),
  [API](https://api.github.com/repos/linuxdeepin/dde-launcher).
- Branches: `master`, `develop/snipe`, `release/5.4.4`. Latest tag seen: `6.0.19`.
  Sources: [branches](https://api.github.com/repos/linuxdeepin/dde-launcher/branches?per_page=100),
  [tags](https://api.github.com/repos/linuxdeepin/dde-launcher/tags?per_page=8). GitHub Releases
  were not checked.
- Qt generation: **Qt5 and DTK5.** `CMakeLists.txt` calls `find_package(Qt5 ... Widgets Svg
  X11Extras DBus Concurrent)`, `Qt5Gui Private` and `find_package(Dtk ... Core Widget Gui)`.
  It uses `xcb-ewmh`, `gsettings-qt` and `gio`.
  Source: [CMakeLists.txt](https://raw.githubusercontent.com/linuxdeepin/dde-launcher/master/CMakeLists.txt).
- Build dependencies (debian/control): `qtbase5-dev`, `qtbase5-private-dev`, `qttools5-dev-tools`,
  `libqt5svg5-dev`, `libqt5x11extras5-dev`, `libxcb-ewmh-dev`, `libdtkwidget-dev (>=5.4.19)`,
  `libdtkcore5-bin`, `libdtkcore-dev (>=5.4.14)`, `libdtkgui-dev (>=5.4.13)`,
  `libgsettings-qt-dev`, `libgtest-dev`, `libgmock-dev`, `libglib2.0-dev`, `cmake`, `pkg-config`.
  Source: [debian/control](https://raw.githubusercontent.com/linuxdeepin/dde-launcher/master/debian/control).
- Runtime dependencies (debian/control): `qtxdg-dev-tools`, `deepin-desktop-schemas (>=5.9.14)`,
  `dde-daemon (>=5.13.12)`, `startdde (>=5.8.9)`, `lastore-daemon (>=5.2.9)`, `libxcb-util1`.
  It declares `Conflicts`/`Replaces: dde-launchpad`. Same source.
- It talks to DDE services over D-Bus (generated from `org.deepin.dde.Display1`, `Appearance1`,
  `Accounts1`, `SessionManager1`, `XEventMonitor1`, `ImageBlur1`, `ImageEffect1`, `Gesture1`
  and `com.deepin.wm`). The app list comes from `dde-session-initializater` over D-Bus.
  Sources: CMakeLists.txt above and
  [technology-overview.md](https://raw.githubusercontent.com/linuxdeepin/dde-launcher/master/technology-overview.md).
  Consequence: the launcher is not a standalone app. Without those services it will not
  populate or position correctly (inference from the sources; not tested).
- Features relevant to Gate Menu (technology-overview.md): a fullscreen mode with a free-grid and
  a category mode, a windowed mode and a mini mode, a search box, and a D-Bus service
  (`Show`, `Hide`, `Toggle`, `IsVisible`, `UninstallApp`). Recently-used panel is optional.
- Successor: `linuxdeepin/dde-launchpad` "replaces dde-launcher" and states
  "licensed under GPL-3.0-or-later". Source: [dde-launchpad](https://github.com/linuxdeepin/dde-launchpad).
  Qt version of dde-launchpad was **not verified** here; it belongs to the DDE v23 line, which
  moved to Qt6/DTK6 (not read in this research).

### 1.2 License implications of a fork

- GitHub's API reports `GPL-3.0` (the `LICENSE` file). The `.reuse/dep5` file assigns
  `GPL-3.0-or-later` to images, translations, xml, json and conf, `CC0-1.0` to build and packaging
  files, and `CC-BY-4.0` to docs. The root `CMakeLists.txt` header says `CC0-1.0`.
  Source: [.reuse/dep5](https://raw.githubusercontent.com/linuxdeepin/dde-launcher/master/.reuse/dep5).
- **Flag (mismatch):** the `LICENSE` file is GPL-3.0 text while the per-file SPDX data says
  `-or-later`. The licence of the C++ sources was not checked file by file. Before a fork, run a
  REUSE or `licensee` scan and record the per-file result. Do not assume "or-later" for the code.
- Obligations if we modify and distribute (standard GPL-3.0 terms; confirm with counsel):
  1. Ship the complete corresponding source of our modified version, including build scripts, for
     every ISO we distribute (a public fork plus a pinned tag satisfies this).
  2. Keep copyright, license notices and the UnionTech attribution. Mark our changes with dates.
  3. License our modifications under the same GPL terms.
  4. No further restrictions on recipients. Gate-OS Ed25519 signing of artifacts is fine, but
     the ISO must not forbid redistribution of the GPL parts.
- Branding: the Deepin and UnionTech names and logos are not covered by the GPL grant as far as
  we know. Trademark terms were **not verified**. Rename the fork's visible product strings and
  icons to Gate-OS unless the owner confirms permission.
- Icons and images under `src/widgets/images/`, `src/skin/` and `data/deepin-launcher.svg` are
  UnionTech GPL-3.0-or-later (dep5). Copying them is license-compatible, but it conflicts with
  the Gate Shell v2 rule to use Gate-OS's own visual identity (prompt section 1, rule 1).
- Linking: dtkwidget, dtkcore and dtkgui license was **not verified** here.

## 2. Package availability for Ubuntu 24.04 (noble) and Debian 13 (trixie)

Results from packages.ubuntu.com and packages.debian.org name searches.

| Package | noble | trixie | Source |
|---|---|---|---|
| dde-launcher | not found | not found | [noble](https://packages.ubuntu.com/search?keywords=dde-launcher&searchon=names&suite=noble&section=all), [all Debian suites](https://packages.debian.org/search?keywords=dde-launcher&searchon=names&suite=all&section=all) |
| libdtkwidget-dev | 5.5.48-3build4 (universe) | 5.7.12-1 | [noble](https://packages.ubuntu.com/search?keywords=libdtkwidget-dev&searchon=names&suite=noble&section=all), [Debian](https://packages.debian.org/search?keywords=libdtkwidget-dev&searchon=names&suite=all&section=all) |
| dde-qt5integration | 5.5.23-1build9 (universe) | 5.7.12-1 | [noble source search](https://packages.ubuntu.com/search?keywords=dde&searchon=sourcenames&suite=noble&section=all), [Debian source search](https://packages.debian.org/search?keywords=dde&searchon=sourcenames&suite=all&section=all) |
| dde-qt-dbus-factory | 5.5.22-1build3 (universe) | 6.0.1-1 | same |
| dde-calendar, dde-account-faces, dde-network-utils, dde-store | present (universe) | present | same |
| dde-qt6integration, dde-qtplatform-plugins | not found | forky/sid only | same |

The source-name search for `dde` lists no `dde-daemon`, `dde-session-shell`, `dde-shell`,
`dde-dock`, `dde-launchpad`, `dde-session-ui` or `dde-api` in noble, trixie, forky or sid.
`startdde`, `deepin-desktop-schemas` and `lastore-daemon` do not contain "dde" and were **not
searched**: not verified. A search for `deepin` in noble timed out: not verified.

Third-party sources:

- UbuntuDDE (Ubuntu remix with DDE). The org page only describes the 20.04 focal release and
  links to ubuntudde.com. Source: [UbuntuDDE](https://github.com/UbuntuDDE). Whether a noble
  repository or PPA with DDE v20 or v23 packages exists and is maintained was **not verified**.
- The Deepin project's own apt repository for Ubuntu: **not verified**.

Interpretation: neither noble nor trixie ships the DDE session or the launcher. Only the toolkit
and a few apps are in the archives. Any DDE install on noble depends on a third-party repository.

## 3. Gate Shell v2 spec versus dde-launcher

Spec source: `.prompt-source.md` lines 160-394 (Gate Shell v2, section 2.2 and 2.3), read from the
work copy. Launcher facts: technology-overview.md and CMakeLists.txt above.

| Spec item | dde-launcher | Gap |
|---|---|---|
| Fullscreen start-style launcher | Yes, fullscreen frame | none |
| Left rail of seven environments, bottom block User/Files/Settings/Power | Not present. Fullscreen has a category navigation | New code |
| Pinned tile groups, S/M/W/L sizes, live tiles | Not present (grid of app icons) | New code |
| Squircle icon grid, pages, folders, edit mode | Grid and folders exist in fullscreen free mode (not verified in running UI); squircle mask, widgets row and page dots not evidenced | New code |
| Search | Yes, search box with type-to-search | Needs environment actions and "Ask Ultra AI" |
| Touch and tablet (48 dp targets, swipe-up, long-press) | No touch design evidenced; uses `Gesture1` D-Bus from DDE | Not verified; likely new work |
| Wayland | Uses `X11Extras`, `xcb-ewmh`, `XEventMonitor` | X11 oriented. Wayland behavior not verified |
| RTL and Arabic | Qt gives some RTL; launcher RTL not verified | Test required |
| Controller navigation | Not evidenced | New code |
| Qt6 | No (Qt5/DTK5) | Matches noble's Qt 5.15 |

Conclusion: dde-launcher covers the fullscreen shell and search. The environment rail, tiles,
templates, touch and controller input are all new work in any option.

## 4. Feasibility matrix

Current state: Ubuntu 24.04 live-build, KDE Plasma 5.27, Gate Menu plasmoid under
`shell/gate-menu/` (see its README and ADR-0003). ISO is about 1.95 GB (owner figure, prompt
section 0) against a 2 GiB release-asset limit.

| | A. Packaged DDE on noble | B. Fork dde-launcher, build on noble Qt5 | C. Keep Plasma, reskin Gate Menu to dde-launcher's design |
|---|---|---|---|
| What changes | Replace Plasma session with DDE session packages | Add a forked launcher binary (and probably its D-Bus peers) to the image | Restyle the existing QML only |
| Package availability | **Not available in noble archive** for `dde-launcher`, `dde-daemon`, `dde-session-shell`, `dde-shell`, `dde-dock` (see section 2). Needs an external repository: not verified | Build deps on noble are partly present: Qt5 dev (standard), `libdtkwidget-dev` 5.5.48 satisfies `>=5.4.19`. `libdtkcore-dev`, `libdtkgui-dev`, `libdtkcore5-bin`, `libgsettings-qt-dev` on noble: not verified | None needed |
| Builds on noble | n/a | **Not verified.** No build was run. Qt5 and DTK5 targets match noble's major versions, but the launcher also needs DDE D-Bus services at runtime and `DtkTools` at configure time | n/a |
| Runs on noble | Not verified | Runtime depends on `dde-daemon`, `startdde`, `lastore-daemon`, `deepin-desktop-schemas`, which are not in noble. Without them the app list and display calls have no provider: **high risk** | Yes, already boots in QEMU per README (earlier commits) |
| Size impact | Not measured. A full DDE session plus dependencies is large, and the ISO has about 50 MiB of headroom under 2 GiB (2048 MiB minus about 1.95 GB). Likely exceeds the limit unless Plasma is removed: not verified | Small for the binary and DTK libs; not measured. Runtime peers add more | About zero |
| Effort | Very high. Session, login greeter, settings, compositor and Gate Menu all change; Gate Menu control API integration, Waydroid and Kodi flows need rework | High. Fork and CI, plus a decision on how to run without the full DDE services (stub/adapter D-Bus services, or port app listing to plain `.desktop` scanning) | Low to medium. QML and tokens only |
| Risk | Third-party repo trust and update cadence; Wayland and touch status unverified; conflicts with ADR-0003 | GPL scan, maintenance of a divergent fork of a Qt5 line while upstream moves to dde-launchpad, X11 dependence, tablet gaps | Does not give the owner "built on a copy of dde-launcher" |
| Meets owner statement | Partly (real DDE, but not a copy of the launcher) | Yes | No, only visually |
| Gate Shell v2 coverage | Still needs rail, tiles, tablet work | Still needs rail, tiles, tablet work | Already has rail, seven menus, search, confirm flow |

## 5. Recommended path

Recommendation: **B in a staged form, keeping Plasma as the session until B passes its gates.**
Use C's tokens as the design bridge. Reject A for the first release.

Reasons: it is the only option that satisfies "a copy of dde-launcher", it avoids a session
swap, and noble ships the toolkit versions the launcher needs (`libdtkwidget-dev` 5.5.48). Its
main risk, the missing DDE runtime services, is tested early with a cheap probe before any larger
commitment.

### Phases

1. **Phase 0, decisions and legal.** Owner answers the questions in section 5.1. Run a REUSE
   scan on a clone of tag `6.0.19`. Record per-file licenses and trademark position.
2. **Phase 1, build probe on noble (no ISO change).** In a noble container, install the build
   dependencies from debian/control, run the upstream steps (`cmake`, `make`), and record the
   outcome. Gate: the log shows build success or an exact list of missing packages. This turns
   the "builds on noble" row from unverified to verified or refuted.
3. **Phase 2, runtime viability.** Start the built binary under Xorg in QEMU on the existing
   Plasma image without DDE services. Record what fails. Decide between: (a) stub the needed
   D-Bus services, (b) replace `AppsManager`'s D-Bus data source with a `.desktop`/Gate menu.json
   reader, (c) abandon B and fall back to C. The upstream design says the app list is behind
   `dde-session-initializater`, so (b) is the likely route.
4. **Phase 3, Gate Menu content on the forked launcher.** Add the environment rail, per-environment
   data from `menus/*/menu.json`, bottom block, confirmation flow through the Control API, and
   rename and re-skin visible strings and icons.
5. **Phase 4, tablet and RTL.** Touch gestures, swipe-up trigger, RTL mirroring, on-screen keyboard
   integration. Wayland decision: X11 session only, or XWayland, or port.
6. **Phase 5, ISO integration.** Package as `.deb` with source, add to `iso/config/package-lists/`
   or a local apt repo, measure size, switch the Super key and panel button to the new launcher.
   Keep the plasmoid as fallback for one release.

### CI proofs required (screenshot gates)

- Phase 1: build log artifact on noble (success or missing-package list).
- Phase 2: QEMU screenshot of the launcher running, plus a log of D-Bus errors.
- Phase 3: screenshots of all seven environments' menus, light and dark, from the real ISO
  (per prompt section 1 rule 6; mockups do not count).
- Phase 4: LTR and RTL screenshots, a touch-injection run, desktop and tablet sizes.
- Phase 5: ISO size gate (fail above budget), source-offer check (fork tag matches the `.deb`
  source), and the existing menu tests (`tests/test_menu_schema.py`, `tests/test_menu_enter.py`).

### 5.1 Owner decisions needed

1. Create the fork under the org (for example `Ultra-Cube/dde-launcher`), or vendor under
   `shell/dde/`. A separate fork keeps GPL history and attribution clean. Vendoring
   puts GPL code into a repository that may carry other licenses.
2. Base: stay on Ubuntu 24.04, or move to Debian 13. Section 2 shows trixie has newer toolkit
   packages (`libdtkwidget-dev` 5.7.12) but also lacks the DDE session. Neither base removes the
   need for a third-party repo for a full DDE.
3. ISO size: accept going above 2 GiB (split assets, external mirror), or cut content. Prompt
   section 7 item 6 targets 1.5 GB.
4. Session: keep Plasma as the session with the launcher as a replacement start menu, or commit
   to a full DDE session later (option A).
5. Branding: confirm whether Deepin/UnionTech marks may stay in the UI. Default here is to rename.
6. Whether to base on `dde-launcher` (Qt5, `master`) or on `dde-launchpad` (successor, Qt version
   not verified).

## 6. Mapping the seven environment menus onto the launcher

Each `menus/<env>/menu.json` (schema v1.1) stays the data source. The fork gets one view per
environment fed by that file. The launcher's own category mode is not reused for environments.

| Environment | Launcher surface | Notes |
|---|---|---|
| Everyday | Fullscreen free-grid mode with search | Closest to dde-launcher's default |
| Gaming | New view: top nav, hero tile, tile rows | No launcher equivalent; controller input is new |
| Development | Fullscreen category mode, tile groups | Live tiles are new |
| Design | Category mode plus project shelf | Project shelf is new |
| Media | Entry tile that enters Kodi (shell-host) | Launcher only lists the entry |
| Security | Category mode, dark template, consent banner | Banner is new |
| Business | Dashboard tiles from the business suite API | Tiles are new |

Left rail: a new widget replacing the launcher's category nav, with the seven environments, the
active-indicator bar, RTL mirroring and the User/Files/Settings/Power block. Selecting an
environment only browses it. Entering one goes through the existing confirmation sheet and
Control API call, as in `shell/gate-menu/README.md`.

## 7. Risks

- **Runtime coupling (high):** the launcher expects `dde-daemon`, `startdde`, `lastore-daemon`
  and `dde-session-initializater`. None are in noble. The Phase 2 probe tests this.
- **Upstream direction (medium):** the project describes dde-launchpad as the replacement.
  A fork of the older launcher may stop receiving fixes. Last push on dde-launcher is 2025-06-24.
- **License handling (medium):** `LICENSE` versus per-file SPDX mismatch, UnionTech trademarks.
- **X11 dependence (medium):** `X11Extras` and `xcb-ewmh`. Prompt section 2 expects Wayland and
  layer-shell surfaces. Not tested.
- **Tablet fit (medium):** no touch design evidenced.
- **Size (medium):** about 50 MiB headroom under 2 GiB; unmeasured additions.
- **Scope conflict with ADR-0003 (low):** the accepted decision is a Plasma applet. A new ADR is
  needed before shipping.
- **Upstream-untouched rule (low):** the prompt's section 5 rule applies to environment apps;
  a launcher fork is Gate-OS's own artifact, but the owner should confirm this reading.

## 8. Verified and not verified

Verified (URLs above): dde-launcher is Qt5/DTK5 C++ with GPL licensing metadata; branch and tag
layout; build and runtime dependency lists; D-Bus coupling; fullscreen, windowed and mini modes;
dde-launcher is absent from noble and from every Debian suite; `libdtkwidget-dev` versions in
noble and trixie; DDE session components absent from the same name searches; dde-launchpad
exists and states GPL-3.0-or-later.

Not verified: any build or run of dde-launcher; noble versions of `libdtkcore-dev`,
`libdtkgui-dev`, `libgsettings-qt-dev`; `startdde`, `lastore-daemon`, `deepin-desktop-schemas` in
noble; UbuntuDDE or Deepin repositories for noble; DDE v20 versus v23 mapping of each tag;
GitHub Releases; per-file source licenses; Deepin trademark terms; Wayland, touch and RTL
behavior; installed size of any DDE package; dde-launchpad Qt version.
