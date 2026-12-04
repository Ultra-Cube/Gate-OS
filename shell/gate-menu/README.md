# Gate Menu shell

The Gate Menu is a Plasma applet with a Plasma-free QML view module. The current ISO target is
Plasma 5.27 / Qt 5.15 on Ubuntu 24.04; the earlier Plasma 6 / Qt 6 plan is not the runtime shipped
by this branch. See [ADR-0003](../../docs/decisions/ADR-0003-gate-menu-shell.md) and the
[menu verification checklist](../../docs/qa/menu-verification.md).

## What is implemented

```text
plasmoid/io.gateos.menu/
  contents/ui/main.qml          Plasma 5.27 shim
  contents/ui/gatemenu/         QtQuick / Controls / Layouts view module
    GateMenu.qml                menu state, browse/switch flow, views and search
    MenuStore.qml               reads environment menu definitions
    EnvironmentSidebar.qml      seven environments, browse-only selection, RTL mirroring
    EnterButton.qml             environment-entry action and visible state
    ConfirmSheet.qml            confirmation and progress
    ProviderRuntime.qml         provider refresh and result mapping
    ControlApiClient.qml        Control API client
    EditSheet.qml               sparse menu-override editing
    BottomRegion.qml            user / files / settings / power / back to desktop
lookandfeel/io.gateos.lookandfeel/
  metadata.json                 Look-and-Feel package
```

The seven `menus/*/menu.json` files use schema v1.1. Menu data stays inert: app tiles resolve
through desktop IDs, and user changes are sparse overrides validated by the menu schemas.
`tests/test_menu_schema.py`, `tests/test_menu_enter.py`, provider tests, and menu API tests cover
the data and state contracts.

Environment selection only browses another menu. Entering an environment or opening an app that
requires another environment goes through confirmation before the Control API is called. On a
failed switch the UI retains the preview and reports the failure. The QML module does not import
Plasma APIs; only `main.qml` is the Plasma-specific host shim.

## Current host code and verification status

- The compact panel button opens a Plasma 5 `PlasmaCore.Dialog` at
  `PlasmaCore.Types.FullScreen` and Qt Quick `Window.FullScreen` visibility. The dialog
  hosts the existing `GateMenu` module; its `mode: "fullscreen"` setting does not itself
  control the host window geometry. The environment rail remains browse-only, environment
  entry still goes through the confirmation flow, Escape closes the menu (or cancels an
  active confirmation), and opening the dialog moves keyboard focus to the menu. The
  seeded `Meta+Alt+G` shortcut toggles the applet's expanded state; the host converts that
  activation into opening the full-screen dialog and immediately collapses the empty popup.
- The host uses Plasma's `FullScreen` dialog location and Qt Quick full-screen window
  state rather than hard-coded popup dimensions. The resulting geometry, panel overlap,
  focus activation, RTL rendering, and behavior on the target ISO still require runtime
  verification.
- Earlier commits have QEMU evidence for QML loading and the Everyday menu. This new
  full-screen host change has not been built into or tested on an ISO.
- App activation in the current shim logs the requested desktop ID and closes the menu; a
  production launch service is **not connected**.
- Search, Pinned / All Apps / Widgets controls, provider-backed sections, edit mode, and RTL
  mirroring exist in the view code. Their behavior on the current ISO remains **UNVERIFIED**.
- QEMU evidence records successful QML loading and an Everyday-menu screenshot on earlier
  commits. It does not prove the current branch's latest changes, the full seven-environment
  view, Arabic layout, touch/gamepad input, or switch rollback.
- The QEMU screenshot script captures the live desktop, each environment menu, a best-effort
  search attempt, and the closed menu. It does not yet generate the required theme, locale,
  viewport, or interaction-state matrix.

For reproducible build and boot commands, see [Building Gate-OS](../../docs/BUILDING.md).
Screenshots must come from the real ISO in QEMU; the website simulator is not evidence that the
shell works.
