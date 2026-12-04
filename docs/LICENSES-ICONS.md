# Icon & font licenses (Gate Menu)

Rule: only open-licensed assets ship in the ISO. Third-party artwork, logos,
wallpapers and trade dress are never bundled — runtime art comes from the
user's own libraries/caches only.

## Vendored Gate-OS icons (`assets/icons/`)

| Asset | License | Source |
|---|---|---|
| `gateos:*` SVG set (environment, menu glyphs) | Gate-OS original, GPL-3.0-or-later | this repo |

## System icon theme

Menu tiles resolve `theme:` icons through the **Breeze** icon theme shipped by
KDE (GNU LGPL-2.1-or-later / GPL-3.0 for artwork depending on file — see
upstream `kde-breeze` packaging). Non-square icons are composited onto tinted
squircles by the icon pipeline (S5) — the pipeline output is a derivative work
of the upstream icon; attribution stays with the upstream theme.

## Fonts

| Font | License | Coverage |
|---|---|---|
| Noto Sans / Noto Sans Arabic | SIL OFL-1.1 | Latin + Arabic |

## Pending license review (do not ship until cleared)

- [ ] Final icon pack selection for the squircle grid (S5)
- [ ] Any third-party font additions
- [ ] Kodi base-skin license/attribution for `skin.gateos` (S7)
- [ ] Stremio component licensing review (kept untouched; nothing bundled)

## Generated squircles (E5)

`assets/icons/squircle/<env>.svg` are produced by
`scripts/icons/build-squircles.mjs` from the accent colors declared in each
`menus/<env>/menu.json`. They are pure generated geometry — no upstream
pixels, no third-party artwork — so they carry the repository licence and
need no attribution. `SQUIRCLES.manifest.json` records sha256 digests for
reproducibility. The staged copies live at
`/usr/share/gateos/icons/squircle/` on the ISO.
