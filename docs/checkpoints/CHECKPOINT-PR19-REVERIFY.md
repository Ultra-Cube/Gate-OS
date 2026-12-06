# PR #19 re-verification checkpoint

**Date:** 2026-12-06
**Branch:** `feat/gate-shell-v2-menus` at `75bfb15567cff1a2572e46661f7264887108c388` (latest pushed head)
**Local main:** synchronized to `origin/main` at `a7e2d1b`
**History:** no commits rewritten. Attribution, documentation, QML, and DDE adapter changes are pushed to the feature branch; the newest screenshot-harness fix is local only.

## Phase S0 — actual desktop and build state

The ISO is Ubuntu 24.04 with a KDE Plasma 5.27 / Qt 5.15 session and a Plasma
Gate Menu applet. Deepin DDE is not installed. Its installer remains fail-closed
because a supported, signed Ubuntu 24.04 package source and session integration
have not been proven. The current shell stack and gaps are recorded in
[`AUDIT-SHELL.md`](../AUDIT-SHELL.md).

ISO workflow run 97 built and checksummed the ISO, passed the squashfs budget
and ownership scan, and passed BIOS/UEFI boot and install proofs. Its runtime
probe reported `qml-errors 0`, confirming the previous null-header and
unbound-index QML errors are gone. The QEMU menu screenshot gate still failed:
some captures were blank/intermittently black, while dark menu captures with
real content fell below the old 1% brightness threshold. A local screenshot
harness update now retries transient captures and accepts dark frames only
when both brightness and sampled color variation show visible content. That
harness update still needs a fresh remote run. See [ISO run 97](https://github.com/Ultra-Cube/Gate-OS/actions/runs/47607604373)
and [CI run 94](https://github.com/Ultra-Cube/Gate-OS/actions/runs/47580237510).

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
906 passed, 9 skipped, 1 warning

uv run --frozen --extra dev pytest tests/test_menu_screenshot_validation.py tests/test_gate_menu_qml_static.py -q
63 passed

bash -n scripts/qemu-menu-shots.sh
All checks passed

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

Remote checks for `75bfb15`:

```text
Gate-OS CI: success
Commit attribution: success
Docs and design evidence: success
ISO preflight/build/size/SBOM/ownership scan: success
BIOS/UEFI boot and scripted install proofs: success
Gate Menu runtime QML probe: 0 errors
Menu screenshot validation: failed; capture retry and dark-frame threshold fix is local and awaits CI
```

The pushed QML adds long-press-to-edit interaction and suppresses the click
paired with a hold. Static checks, the full test suite, and Ruff pass locally.
Touch-device behavior remains unverified pending ISO/QEMU or real-device input
evidence. The screenshot harness update is local only and must pass the next
remote ISO run before it can close that visual capture gate.
