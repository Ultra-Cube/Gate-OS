# PR #19 re-verification checkpoint

**Date:** 2026-12-06
**Branch:** `feat/gate-shell-v2-menus` at `bfd7ff201c932f8f77be9a4545c4f0305d34512c` (latest pushed head)
**Local main:** synchronized to `origin/main` at `a7e2d1b`
**History:** no commits rewritten. Attribution, documentation, and CI dependency fixes are pushed to the feature branch; tablet long-press work is local only.

## Phase S0 — actual desktop and build state

The ISO is Ubuntu 24.04 with a KDE Plasma 5.27 / Qt 5.15 session and a Plasma
Gate Menu applet. Deepin DDE is not installed. Its installer remains fail-closed
because a supported, signed Ubuntu 24.04 package source and session integration
have not been proven. The current shell stack and gaps are recorded in
[`AUDIT-SHELL.md`](../AUDIT-SHELL.md).

CI run 94 built the ISO successfully. BIOS and UEFI boot probes passed and
reported a lit desktop; both scripted install proofs passed. The Gate Menu
probe saw the applet installed and in-panel with seven menus, but the menu
screenshot jobs failed because `GateMenu.qml` dereferenced a null `header`.
The optional header and estimate are guarded in the pushed feature branch.
The current ISO workflow (run 96) has passed preflight and is still building;
checksum, size, artifact, and post-build probes have not completed. A fresh
QEMU screenshot result is not available yet, so the real-shell fix remains
unverified. See [CI run 94](https://github.com/Ultra-Cube/Gate-OS/actions/runs/47580237510)
and [current ISO run 96](https://github.com/Ultra-Cube/Gate-OS/actions/runs/47589647595).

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
a temporary directory produced 112 HTML pages; all 112 contained the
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
903 passed, 9 skipped, 1 warning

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
Documentation built successfully; 112 HTML pages; missing footers: 0
```

Remote checks for `bfd7ff2`:

```text
Gate-OS CI: success
Commit attribution: success
Docs and design evidence: success
ISO preflight: success
ISO build: in progress; no artifact or QEMU conclusions yet
```

The live worktree adds long-press-to-edit interaction and suppresses the click
paired with a hold. Static checks, the full test suite, and Ruff pass locally.
Touch-device behavior remains unverified pending ISO/QEMU or real-device input
evidence.
