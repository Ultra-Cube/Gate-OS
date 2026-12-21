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

# PR #19 re-verification checkpoint

**Date:** 2026-12-06
**Branch:** `feat/gate-shell-v2-menus`; run 100 verified boot/install but failed to open Gate Menu
**Local main:** synchronized to `origin/main` at `a7e2d1b`
**History:** no commits rewritten. Attribution, documentation, and initial DDE adapter seam changes are pushed. Run 100 proved BIOS/UEFI boot and scripted installs, but the Meta+Alt+G screenshot gate failed on both firmware paths. A QML-declared shortcut follow-up is local. No unrelated workspace changes are included.

## Phase S0 — actual desktop and build state

The ISO is Ubuntu 24.04 with a KDE Plasma 5.27 / Qt 5.15 session and a Plasma
Gate Menu applet. Deepin DDE is not installed. Its installer remains fail-closed
because a supported, signed Ubuntu 24.04 package source and session integration
have not been proven. The current shell stack and gaps are recorded in
[`AUDIT-SHELL.md`](../AUDIT-SHELL.md).

ISO workflow run 100 built and checksummed the ISO, passed the squashfs budget,
SBOM, ownership scan, BIOS/UEFI boot, and BIOS/UEFI install proofs. The live
probe reported `qml-errors 0`, seven menu documents, and an applet in-panel.
Both screenshot jobs nevertheless failed: after the desktop rendered, the
seeded Meta+Alt+G shortcut did not visibly open Gate Menu after 36 probes.
Artifact inspection of the UEFI desktop shows only the default Kickoff
launcher. The probe confirms applet registration, not usability. See [ISO run
100](https://github.com/Ultra-Cube/Gate-OS/actions/runs/47615362407).

The screenshot harness waits for a rendered desktop and requires an opened
frame to differ from the baseline. Runtime log inspection also found optional
QML values assigned to bool/string properties and a self-shadowed
`providerRuntime` id; those bindings and a tile icon size binding were
corrected with static regressions. To address the failed shortcut,
`main.qml` now declares `Plasmoid.globalShortcut: "Meta+Alt+G"` when the
applet loads, in addition to the panel seed assignment. Run 101 must prove the
visible overlay on both firmware paths; menu rendering remains **UNVERIFIED**.

## Commit attribution and reusable commit skill

Public GitHub REST lookups on 2026-12-06 reconfirmed all user/organization IDs
and types in [`IDENTITIES.md`](../attribution/IDENTITIES.md). The team is a
non-user team page and cannot be used as a commit author. The local installer
confirmed `Fadhel-SH`, the verified noreply address, `.githooks`, and
`.gitmessage` are active for this checkout.

The first local PR-range check found an old commit with required trailers
separated by blank lines. The attribution checker now normalizes that legacy
layout before parsing and makes new trailers contiguous. The repository
workflow is documented in `.github/skills/git-commit/SKILL.md`.

Manual Git Bash hook checks passed for editor, `-m`, `-F`, merge, squash,
amend, rebase, and cherry-pick message sources. Each ran prepare twice and
commit-message validation once. The focused Python suite reports 10 passed,
8 skipped (POSIX integration cases skip on Windows). The exact PR #19
commit range and maintainer PR description both pass the attribution checker
locally after the legacy trailer normalization.

## Page credits

The English and Arabic READMEs already include the requested linked credits.
The MkDocs global footer uses safe external-link attributes. A strict build to
a temporary directory produced 113 HTML pages; all 113 contained the
organization footer and `rel="noopener noreferrer"`. The separate public
product website source is not present in this checkout, so its shared footer,
JSON-LD, and Arabic page coverage remain unverified here.

## Copyright header gate

No source-file headers have been inserted. The repository's `LICENSE` text
identifies GPL version 3 but does not explicitly grant use of later versions;
`README.md`, `README.ar.md`, and `pyproject.toml` declare
`GPL-3.0-or-later`. The required SPDX value is therefore unresolved and must
not be guessed. Header generation and application remain paused until the
maintainer selects the intended identifier; the history-rewrite phase remains
unapproved and untouched.

## Local verification evidence

```text
uv run --frozen --extra dev pytest -q
917 passed, 9 skipped, 1 warning

uv run --frozen --extra dev pytest tests/test_menu_screenshot_validation.py -q
14 passed

bash -n scripts/qemu-menu-shots.sh
All checks passed

uv run --frozen --extra dev ruff check scripts/ci/screen_stats.py scripts/ci/validate_menu_screenshots.py tests/test_screen_stats.py tests/test_menu_screenshot_validation.py tests/test_gate_menu_qml_static.py
All checks passed!

uv run --frozen --extra docs mkdocs build --strict --site-dir <temporary-directory>
Documentation built successfully

uv run --frozen --extra dev pytest tests/test_commit_attribution.py -q
10 passed, 8 skipped

uv run --frozen --extra dev pytest tests/test_gate_menu_qml_static.py -q
50 passed

uv run --frozen --extra dev ruff check scripts/check_commit_attribution.py tests/test_commit_attribution.py tests/test_gate_menu_qml_static.py
All checks passed!

scripts/check_commit_attribution.py check-range --base a7e2d1b --head 5a6b52f
PR commit attribution range: PASS

scripts/check_commit_attribution.py check-pr-description --author-login Fadhel-SH
PR description attribution: PASS

uv run --frozen --extra docs mkdocs build --strict --site-dir <temporary-directory>
Documentation built successfully; 113 HTML pages; missing footers: 0
```

Remote checks for ISO run 99 / head `3d2d15c`:

```text
Gate-OS CI: success
Commit attribution: success
Docs and design evidence: success
ISO preflight/build/size/SBOM/ownership scan: success
BIOS/UEFI boot and scripted install proofs: success
Gate Menu runtime QML probe: 0 errors
BIOS/UEFI boot proofs: success
BIOS/UEFI install proofs: success
BIOS/UEFI menu screenshot jobs: failed; desktop rendered but assumed launcher coordinate was empty
Post-readiness Meta+Alt+G capture trigger and desktop-difference check: local, awaiting a new ISO run
```

The changed Python files pass Ruff. A whole-repository Ruff invocation still
reports 48 pre-existing findings across unrelated Kodi, scripts, and tests;
those files were not changed to hide or broaden this work's scope.

The pushed QML adds long-press-to-edit interaction and suppresses the click
paired with a hold. Static checks, the full test suite, and Ruff pass locally.
Touch-device behavior remains unverified pending ISO/QEMU or real-device input
evidence. The screenshot harness update is local only and must pass the next
remote ISO run before it can close that visual capture gate.
