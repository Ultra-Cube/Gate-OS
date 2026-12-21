---
name: menu-json-schema
description: "Maintain schemas/menu.schema.json and per-environment menu.json files, the user-override overlay, and their validators/tests."
---
<!--
[UCUBETECH-COPYRIGHT] Gate OS · Ultra Cube Tech · ucubetech.com · github.com/Ultra-Cube/Gate-OS
-->

## Procedure

`schemas/menu.schema.json` is JSON Schema draft 2020-12, versioned (`gateos.menu.v1.1`); each `menus/<env>/menu.json` carries header, views, sections, controlStrip, providers, pinnedToTaskbar, userOverrides. Items reference manifest ids/desktopIds only — never paths, commands, URLs, or scripts (menu data is inert). User edits live in a sparse overlay validated by `schemas/menu-overrides.schema.json`; deleting it restores defaults. All strings carry `en` and `ar`. Unsupported controls (`requires`) are hidden, not silently disabled.

## Pitfalls

Bumping schemaVersion without migrating files, letting menu JSON execute anything, clobbering user overlays on update, missing `ar` strings.

## Verification

`tests/test_menu_schema.py` validates all seven files plus negative cases; i18n key coverage test; schema and web simulator consume identical files.
