# Gate Menu icons

`svg/` holds the 17 glyphs that the Gate Menu files in `menus/` reference as `gateos:<name>`.
Every file is a single-colour 24x24 SVG that uses `currentColor`, so the shell can tint it.

## Provenance

All 17 glyphs are original geometric drawings made for Gate-OS. None is copied from a third-party
pack, and none depicts a company, product or store. `ICONS.manifest.json` lists each file with its
SHA-256 digest.

Declared licence: GPL-3.0-or-later, matching `pyproject.toml`. The root `LICENSE` file is a custom
text, so the owner needs to confirm this choice.

## Candidate packs (not vendored)

| Pack | Licence | Status |
| --- | --- | --- |
| [Lucide](https://github.com/lucide-icons/lucide) | ISC, plus MIT for icons derived from Feather | Licence text read from the upstream `LICENSE` file. Not vendored until the licence auditor signs off and a release is pinned. |

Application icons are never vendored. Menu tiles use `app:` (the application's own icon) or
`theme:` (the installed icon theme).
