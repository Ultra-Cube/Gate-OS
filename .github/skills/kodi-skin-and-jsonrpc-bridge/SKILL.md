---
name: kodi-skin-and-jsonrpc-bridge
description: "Author the Gate-OS Kodi skin add-on and JSON-RPC bridge add-on that connects Kodi (Media shell-host) to the Gate-OS control API."
---
<!--
[UCUBETECH-COPYRIGHT] Gate OS · Ultra Cube Tech · ucubetech.com · github.com/Ultra-Cube/Gate-OS
-->

## Procedure

Create the skin as a separate Kodi add-on (Kodi core untouched; check base-skin license/attribution). Create the bridge add-on (Python service addon) exposing environment list/describe/switch and external-app launch via Kodi's supported builtins — verify builtin availability in the targeted Kodi version. Use Kodi JSON-RPC for library data (continue watching, recently added) with placeholders when offline. TV-mode session: boot/hotkey into Kodi as environment router.

## Pitfalls

Patching Kodi core, relying on undocumented builtins, shipping third-party streaming add-ons, blocking the Kodi UI on API calls.

## Verification

Kodi launches full-screen as Media shell-host in QEMU; bridge lists environments and launches an external app; screenshots; license of base skin recorded.
