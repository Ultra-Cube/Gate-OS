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
Plasma 5→6 decision (Deepin-provided DDE packages for Ubuntu are a documented
alternative under evaluation — see `docs/AUDIT-SHELL.md` §4).
