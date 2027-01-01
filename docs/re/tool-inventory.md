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

# Craft Anything — Tool Inventory

Source: `craft-anything-cli commands` @ v0.6.1, commit `3e59a9c` (see TOOLCHAIN.md).
Full JSON capture: `docs/re/evidence/tool-inventory.json` (regenerate with `commands`).
Availability per tool under Clean room vs Deep: `docs/re/evidence/capabilities.json` (`capabilities` output).

**330 tools across 17 toolsets.** Names below are CLI subcommand names (`craft-anything-cli <name>`).

## core (37) — Essentials

assets-image-generate, assets-model-generate, core-action-approve, core-archive-extract,
core-archive-show, core-archives-compare, core-brief-write, core-evidence-browse,
core-evidence-export, core-evidence-import, core-evidence-show, core-feature-find,
core-finding-edit, core-finding-record, core-handoff-write, core-hypothesis-record,
core-hypothesis-update, core-investigation-show, core-journal-read, core-overview-show,
core-person-ask, core-plan-update, core-report-save, core-report-write, core-session-show,
core-target-close, core-target-open, core-target-select, core-target-triage, core-targets-list,
core-text-read, core-unknown-add, core-unknown-edit, core-unknown-verify, core-unknowns-show,
native-function-study, rebuild-check

## native (55) — Native binary analysis

app-builds-line-up, native-address-offset-show, native-address-show, native-api-show,
native-bookmark-add, native-bookmark-remove, native-bookmarks-show, native-bytes-find,
native-bytes-show, native-call-graph-show, native-call-path-find, native-call-site-resolve,
native-comment-read, native-comment-write, native-cursor-address-show, native-cursor-back,
native-cursor-forward, native-cursor-function-show, native-cursor-goto, native-cursor-show,
native-cutter-command-run, native-cutter-sessions-list, native-data-show, native-document-show,
native-dos-image-show, native-function-address-show, native-function-callees-list,
native-function-callers-list, native-function-disassemble, native-function-find,
native-function-instructions-list, native-function-label, native-function-pseudocode,
native-function-references-list, native-function-show, native-functions-decompile,
native-functions-list, native-functions-search, native-inline-comment-read,
native-inline-comment-write, native-instruction-show, native-name-set, native-name-show,
native-name-xrefs-list, native-named-addresses-list, native-names-set, native-objdump-run,
native-open-documents-list, native-rizin-command-run, native-sections-list,
native-source-folder-write, native-strings-browse, native-strings-find, native-value-flow-show,
native-xrefs-list

## formats (37) — File format readers

app-folder-explain, core-packed-files-list, core-packed-files-unpack, engines-tshark-check,
firmware-image-extract, firmware-regions-list, formats-ai-weights-show, formats-bytecode-show,
formats-evm-interface-show, formats-sbpf-disassemble, formats-sbpf-show, formats-wasm-compare,
formats-wasm-module-show, game-archives-list, game-iostore-list, game-pak-extract, game-pak-list,
game-unity-asset-export, game-unity-bundle-list, game-unity-code-names-show, game-unity-list,
game-unreal-sound-export, game-unreal-texture-export, native-crash-show, native-go-binary-show,
native-layout-show, native-library-calls-list, native-offered-symbols-list,
native-pe-resources-list, native-publisher-show, native-rust-binary-show, packets-capture-show,
packets-fields-show, packets-inventory-show, radio-decoders-list, radio-recording-decode,
web-recording-show

## browser (24) — Website study *(needs Chromium — see verification gaps)*

web-browser-connect, web-coverage-measure, web-listeners-list, web-mcp-tools-list,
web-modules-trace, web-page-js-analyze, web-page-screenshot-take, web-page-show,
web-page-states-capture, web-page-watch, web-pages-list, web-pixels-compare, web-site-capture,
web-site-close, web-site-open, web-site-sign-in, web-site-sign-out, web-snapshots-compare,
web-standin-build, web-standin-show, web-standin-start, web-standin-stop, web-walkthrough-check,
web-walkthrough-record

## javascript (11)

js-app-map, js-electron-fuses-show, js-electron-page-show, js-electron-pages-list,
js-electron-walkthrough-record, js-runtime-code-match, js-runtime-watch, js-runtimes-list,
js-source-locate, js-sources-restore, web-scripts-save

## application (17) — Cross-version/graph comparison & rebuild checks

android-app-graph-build, app-call-path-find, app-changes-summarize, app-coverage-evaluate,
app-feature-follow, app-function-versions-compare, app-graphs-compare, app-ledger-build,
app-rebuild-claim-check, app-runtime-correlate, app-source-import, apple-app-graph-build,
core-evidence-exports-compare, harmony-app-graph-build, js-exports-compare, js-function-explain,
js-source-bundle-compare

## managed (8) — .NET

managed-app-graph-build, managed-assemblies-compare, managed-assembly-show,
managed-ilspy-decompile, managed-members-list, managed-native-calls-list,
managed-native-calls-verify, managed-reconstruction-check

## java (6)

java-archive-show, java-class-show, java-class-users-find, java-classes-find, java-method-show,
java-vineflower-decompile

## android (14)

android-class-show, android-class-users-find, android-classes-find, android-components-list,
android-dart-snapshot-show, android-flutter-identify, android-jeb-decompile, android-jeb-open,
android-jeb-units-browse, android-method-show, android-package-show, android-resources-read,
engines-apktool-check, engines-jeb-check

## apple (14)

apple-archive-decode, apple-assets-list, apple-dispatch-show, apple-dylibs-resolve,
apple-macho-show, apple-nib-decode, apple-objc-classes-list, apple-objc-protocols-list,
apple-plist-show, apple-signature-show, apple-slices-list, apple-swift-symbols-demangle,
apple-swift-types-list, apple-ui-action-trace

## adb (24) — needs adb engine (not installed)

adb-activity-open, adb-app-download, adb-app-force-stop, adb-app-install, adb-app-launch,
adb-app-remove, adb-app-show, adb-apps-find, adb-apps-list, adb-bugreport-save,
adb-device-features-list, adb-device-show, adb-devices-find, adb-display-show, adb-file-download,
adb-file-upload, adb-folder-list, adb-log-read, adb-running-processes-list, adb-screenshot-take,
adb-setting-get, adb-system-services-list, adb-window-show, engines-adb-check

## frida (9) — needs Frida (not installed)

frida-devices-find, frida-instrument-run, frida-script-forget, frida-script-run,
frida-session-begin, frida-session-continue, frida-session-end, frida-session-show,
frida-targets-list

## runtime (14)

apple-calls-observe, native-gdb-command-run, native-gdb-session-begin, native-gdb-session-end,
native-gdb-session-show, native-rizin-session-begin, native-rizin-session-command-run,
native-rizin-session-end, native-rizin-session-show, native-window-capture,
runtime-captures-compare, runtime-ui-read, runtime-ui-walkthrough-record,
runtime-walkthrough-record

## projects (30)

project-approvals-set, project-assets-allow, project-assets-budget, project-build-finish,
project-builder-set, project-delete, project-duplicate, project-inbox-answer, project-list,
project-open-folder, project-pin-create, project-pin-delete, project-pin-open, project-pin-rename,
project-pin-stop, project-pins-list, project-plan-fold, project-play, project-preview,
project-questions-set, project-rename, project-show, rebuild-activity-show, rebuild-note,
rebuild-note-withdraw, rebuild-question-ask, rebuild-questions-list, rebuild-start,
rebuild-status, rebuild-stop

## build (7)

build-checklist, build-command-run, build-file-edit, build-file-read, build-file-write,
build-files-list, build-files-search

## setup (22)

ai-model-options-set, ai-model-options-show, ai-model-set, ai-models-list, assets-key-remove,
assets-key-set, assets-key-status, engines-analysis-stop, engines-app-open, engines-install,
engines-list, plugins-add, plugins-list, plugins-refresh, plugins-remove, plugins-test,
settings-set, settings-show, setup-apply, setup-doctor, setup-plan, setup-uninstall

## database (1)

db-sqlite-show

## Allowlist notes (Gate-OS)

- **Read-only Study/Check set for MCP:** `core` (minus mutating: action-approve, unknown-add/edit,
  finding-record/edit, hypothesis-record/update, plan-update, brief-write, handoff-write,
  report-save/write, archive-extract, target-open/close/select, assets-*-generate), `native`
  read tools, `formats` readers, `browser` read tools, `javascript` analysis, `projects` read tools.
- **Disabled until needed:** `build-*` (mutating), `adb-*`/`frida-*` (device mutation),
  `rebuild-*`, `project-delete`, `engines-install`, `settings-set`, `ai-*`.
- Clean-room mode additionally disables every tool that reads inside a target (per `capabilities`).
