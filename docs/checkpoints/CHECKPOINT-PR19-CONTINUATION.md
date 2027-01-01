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

# Checkpoint — PR #19 continuation

**Date:** 2026-12-06

**Status:** Local work committed and tested; not merge-ready. Remote CI, real-ISO screenshots, license intent, and history policy remain open.

## Scope and branch state

Continued `feat/gate-shell-v2-menus` from the last local checkpoint. `origin/main` is `a7e2d1b` and is an ancestor of the feature branch; `git rev-list --left-right --count origin/main...HEAD` reports `0 75`. The local branch was eight commits ahead of `origin/feat/gate-shell-v2-menus` before this continuation was pushed; the remote PR head was `3c666756`.

The feature branch contains these continuation commits:

| Commit | Stage | Result |
|---|---|---|
| `4bcfbd4` | Main synchronization | Merged the latest `origin/main`; corrected the strict-Markdown fence and cross-repository reference in `docs/releasing.md`. |
| `2cbdaf4` | Part A — attribution | Made hooks and identity setup portable, staged executable hook modes, added maintainer-only PR-body validation, tests, and attribution guidance. |
| `3aca2aa` | Gate Menu regression | Bound `GateMenu` to `SearchBar.searchText` and added static regression coverage for the invalid `query` property. |
| `082a018` | DDE safety gate | Kept Plasma as the supported desktop; the DDE installer now refuses the unsupported/untrusted package source without host changes. |
| `73b2511` | Part B — footers | Added the bilingual footer to both READMEs and the static concept. |
| `e7d1888` | Screenshot evidence | Saved a browser render of the concept shell at `docs/design/screenshots/gate-os-concept-shell.png`; it is not a product or ISO screenshot. |

## Attribution evidence

The verified identities are recorded in [the identity register](../attribution/IDENTITIES.md):

| Login | ID | GitHub type | Use |
|---|---:|---|---|
| `Fadhel-SH` | `172836087` | User | Primary author and committer |
| `UltraCube-AI` | `364963749` | User | Co-author |
| `Ultra-Zone` | `231636225` | User | Co-author |
| `ucubetech` | `212409486` | User | Co-author |
| `Ultra-Cube` | — | Organization | Organization credit trailer only |
| `ultra-zone` | unverified | Team | Membership and numeric team ID were not verified; credit link only |

Example from commit `2cbdaf4`:

```text
chore(attribution): make local commit attribution portable

Co-authored-by: Ultra AI <364963749+UltraCube-AI@users.noreply.github.com>
Co-authored-by: Ultra-Zone <231636225+Ultra-Zone@users.noreply.github.com>
Co-authored-by: Ultra Cube Tech <212409486+ucubetech@users.noreply.github.com>
Organization: Ultra Cube <https://github.com/orgs/Ultra-Cube>
Team: Ultra Zone <https://github.com/orgs/Ultra-Cube/teams/ultra-zone>
Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>
```

The Git Bash hook flows exercised locally covered editor, `-m`, `-F`, merge, squash, amend, rebase, and cherry-pick sources. The focused attribution tests reported 9 passed and 8 POSIX integration tests skipped on Windows.

## Verification

| Command/evidence | Result |
|---|---|
| `uv run --frozen --extra dev pytest -q` | 900 passed, 9 skipped; one existing Starlette deprecation warning. |
| `uv run --frozen --extra dev pytest tests\test_gate_menu_qml_static.py -q` | 48 passed. |
| `uv run --frozen --extra dev pytest tests\test_dde_panel.py tests\test_dde_installer.py -q` | 10 passed. |
| `uv run --frozen --extra dev pytest tests\test_commit_attribution.py -q` | 9 passed, 8 skipped on Windows. |
| `uv run --frozen --extra dev ruff check gateos_manager\ui\dde_panel.py tests\test_dde_panel.py tests\test_dde_installer.py` | Passed. |
| `bash -n scripts\install-dde.sh` | Passed. |
| `uv run --frozen --extra docs mkdocs build --strict` | Passed; the generated site contains 112 HTML pages. |
| Generated-site footer and asset scan | All 112 HTML pages contain the English credit links with `rel="noopener noreferrer"`; the concept screenshot is in the site output. |
| PR checks before this continuation, on remote head `3c666756` | Not evidence for the new head. The old run reported the invalid `SearchBar.query` binding, `docs/releasing.md` MD040, attribution failure on published history, and three high-severity code-scanning alerts. |

## Remaining gates and plan delta

- **DDE is not implemented as an installable session.** No supported, signed Ubuntu 24.04 package source, versioned plugin API, or disposable-session proof has been verified. The installer remains intentionally fail-closed; do not enable the UbuntuDDE PPA.
- **Part B is partial.** README and MkDocs footers are in scope; the public product website is outside this checkout, so its shared footer, JSON-LD, language variants, and link checks remain unverified.
- **Part C is blocked.** `pyproject.toml` and README declare `GPL-3.0-or-later`, while `LICENSE` does not explicitly establish that later-version grant. No copyright headers or SPDX changes were made. The logo's source license is also pending.
- **Phase H is not approved.** No published commit was rewritten and no force-push was used. The existing remote attribution check may continue to fail until the maintainer explicitly authorizes a history rewrite or chooses a different policy.
- **Real-ISO visual evidence is still required.** The saved concept render is illustrative only. This Windows environment has no verified QEMU/ISO run; the corrected QML needs a fresh BIOS/UEFI run and the required screenshot matrix.
- The new commits still need to be pushed and their CI checks inspected. The previous PR checks must not be described as passing for this local head.

**Decision needed for Part C:** should the project's intended grant be `GPL-3.0-only` or `GPL-3.0-or-later`? Keep headers and license metadata unchanged until confirmed.
