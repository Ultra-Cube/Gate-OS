---
name: squircle-icon-pipeline
description: "Generate squircle-masked, per-environment-tinted app icons for Gate Menu from open-licensed sources, with caching and license records."
---
<!--
[UCUBETECH-COPYRIGHT] Gate OS · Ultra Cube Tech · ucubetech.com · github.com/Ultra-Cube/Gate-OS
-->

## Procedure

Implement the icon pipeline: SVG clip-path or QML superellipse (n≈4–5) mask with uniform padding and subtle gradient backgrounds; composite non-square upstream icons onto tinted squircles; cache rendered PNG/SVG per environment accent; ship only open-licensed icon packs and record every license in `docs/LICENSES-ICONS.md`. Runtime art comes only from the user's own libraries/caches — never bundled third-party artwork.

## Pitfalls

Copying Apple glyph shapes or any trademarked icon, shipping upstream app icons unmodified at sizes that break the squircle grid, unlicensed icon packs.

## Verification

Visual regression baseline of the icon grid; license file reviewed; icons render identically in shell and web simulator.
