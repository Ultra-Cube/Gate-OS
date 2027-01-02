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

# Copyright headers

Source and documentation files carry a short banner comment that names the
developer and the repository. The banner states no license. The license is
whatever the `LICENSE` file says.

The banner text is `tools/headers/copy.txt` (UTF-8, LF). It contains the marker
`[UCUBETECH-COPYRIGHT]`, which the tool uses to detect files that already have it.
`tools/headers/apply_headers.py` wraps the text in the right comment syntax for
each file type.

## Running the tool

Run it from the repository root. It reads the file list from `git ls-files`.

```powershell
python tools/headers/apply_headers.py              # dry run (default): report only
python tools/headers/apply_headers.py --dry-run --list   # also list each file
python tools/headers/apply_headers.py --check      # exit 1 if a file lacks the banner
python tools/headers/apply_headers.py --apply      # write the banner
```

`--dry-run`, `--check` and `--apply` are mutually exclusive. Only `--apply`
writes. Exit codes: `0` success, `1` a file had an error or `--check` found a
file without the banner, `2` the template or root is unusable.

The tool is idempotent. A second `--apply` changes nothing. A file that cannot
be read, decoded, validated or written is reported and skipped; the original
bytes stay untouched. Writes go to a temporary file in the same directory and
replace the original atomically. File mode, line endings (LF or CRLF) and a
UTF-8 BOM are preserved.

## CI and pre-commit check

The `header-banner` job in `.github/workflows/ci.yml` runs
`python tools/headers/apply_headers.py --check` on every push and pull request
to `main`. It fails when an eligible tracked file lacks the banner. The
`copyright-header-check` hook in `.pre-commit-config.yaml` runs the same
command locally. To fix a failure, run the tool with `--apply` and commit the
result.

## Where the banner goes

| File type | Wrapper | Placement |
| --- | --- | --- |
| `.py` | `#` per line | After the shebang and the encoding cookie, before the docstring |
| `.sh`, `.bash`, `.zsh`, `.fish`, scripts with a shell or Python shebang | `#` per line | After the shebang |
| `.yml`, `.yaml`, `.toml`, `.ini`, `.cfg`, `.conf`, `.service`, `.slice`, `.rules` (udev), `Makefile`, `Dockerfile` | `#` per line | Top of file; after a Dockerfile `# syntax=` or `# escape=` directive |
| `.js`, `.mjs`, `.css`, `.c`, `.h`, `.sql` and similar | `/* ... */` | Top of file; after a shebang or `@charset` |
| `.qml`, `.go`, `.rs`, polkit `.rules` | `//` per line | Top of file |
| `.md`, `.html`, `.xml`, `.svg` | `<!-- ... -->` | After front matter, XML declaration and doctype |

The template must not contain `*/`, `-->`, `--` or `]]`. The tool refuses to run
if it does.

Files under `.github/` named `SKILL.md`, `copilot-instructions.md`,
`*.agent.md`, `*.instructions.md` or `*.prompt.md` get a one-line variant, to
save model context.

## Checks before writing

After building the new text the tool checks that the file still means the same
thing, and skips the file if not:

- Python: the AST must be identical (a file that does not parse is skipped).
- YAML and TOML: the parsed content must be identical.
- XML and SVG: the root element must be unchanged.

## What is skipped

| Reason | Files |
| --- | --- |
| `json-no-comments` | `*.json`, `*.jsonc` |
| `signature-file`, `signed-manifest`, `signed-artifact` | `*.sig`, `*.asc`, `examples/environments/*.yaml`, any file with a sibling `.sig` or `.asc` |
| `sha256-pinned` | A file whose SHA-256 appears in any other text file in the repository (manifests, tests) |
| `excluded-path(pinned/evidence/keys)` | `assets/icons/` (pinned in `ICONS.manifest.json`), `docs/re/evidence/`, `keys/` |
| `excluded-dir(generated/vendored/state)` | `.git`, `site`, `node_modules`, `dist`, `build`, `vendor`, `third_party`, `external`, `patches`, virtual environments, caches |
| `excluded-name(license/lockfile/checksum)` | `LICENSE*`, `COPYING*`, `NOTICE*`, `SHA256SUMS*`, lockfiles, `.gitignore`, `.gitattributes` |
| `encoding-sensitive-reader` | Schemas and example files that code reads without an explicit encoding |
| `foreign-copyright-or-spdx` | Files that start with someone else's copyright or SPDX line |
| `unsupported-type` | Images, extensionless data files and other types with no wrapper |
| `binary`, `not-utf8`, `empty`, `too-large` | Files that are not text |

Files that already carry an SPDX or license line from this project keep it. The
banner goes next to it.

The `encoding-sensitive-reader` list holds files that tests or code open with
`Path.read_text()` and no encoding. On Windows that decodes as cp1252 and fails
on the banner's box characters. Remove a glob from `ENCODING_SENSITIVE_GLOBS` in
the script once the reader passes `encoding='utf-8'`.

## Adding a file type

1. Add the extension to the matching set in `apply_headers.py` (`HASH_EXT`,
   `BLOCK_EXT`, `SLASH_EXT` or `XML_EXT`).
2. If the type has a "must stay first" line, extend `insertion_point`.
3. Add a case to `tests/test_apply_headers.py`, then run
   `python -m pytest -q tests/test_apply_headers.py`.

To exclude a path, add it to `SKIP_DIRS`, `SKIP_PREFIXES`, `SKIP_GLOBS` or
`SKIP_NAMES`, and add a parametrized case to `test_skipped_files_are_never_modified`.
