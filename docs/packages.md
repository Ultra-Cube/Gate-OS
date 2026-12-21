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

# Add-on packages

Gate-OS add-ons are packaged as reproducible zips and are intended to be
published to the GitHub Container Registry (GHCR) as OCI artifacts. GitHub
Packages has no registry for plain zip files, so GHCR with
[ORAS](https://oras.land) is used. The same zips are also attached to the
GitHub Release for the tag, if that release already exists.

!!! warning "Status"
    Nothing is published yet. Packages appear only after the `packages`
    workflow runs for a `v*` tag.

## What is packaged

Only directories under `addons/` that contain an `addon.xml` are add-ons.

| Add-on id | Version | Type |
| --- | --- | --- |
| `service.gateos.bridge` | 0.1.0 | Kodi service (bridge to the Gate-OS control API) |
| `skin.gateos` | 0.1.0 | Kodi skin |

Other directories were considered and left out. `examples/plugins/` and
`examples/environments/` are samples and signed environment manifests, not
installable add-ons. `plugins`-style code in `gateos_manager/` ships in the
Python package.

## Names

| Item | Name |
| --- | --- |
| Zip file | `<addon-id>-<version>.zip` |
| OCI repository | `ghcr.io/ultra-cube/gate-os/addons/<addon-id>` |
| OCI tags | `<version>`, plus `latest` for non-prerelease tags only |

A tag containing a hyphen (for example `v2.0.0-alpha2`) is a prerelease and
does not move `latest`. The OCI tag is the add-on version from `addon.xml`,
not the Git tag.

Each artifact has the media type
`application/vnd.gateos.kodi.addon.v1+zip` and the annotations
`org.opencontainers.image.source`, `.licenses`, `.version`, `.revision`,
`.title` and `.created`.

## Zip contents

* The single top-level directory is the add-on id, which is the layout Kodi
  requires.
* Entries are sorted, timestamps are fixed to 1980-01-01, and permissions are
  fixed, so identical sources give identical bytes.
* `__pycache__`, `*.pyc`, `.DS_Store` and `Thumbs.db` are excluded.
* The build also writes `SHA256SUMS` and `index.json` (id, version, file,
  size, sha256).

## Build locally

```bash
python scripts/packages/build_addons.py --out-dir dist/addons
cd dist/addons && sha256sum --check SHA256SUMS
```

`--check` validates `addon.xml` files without building. Validation requires
the attributes `id`, `version`, `name` and `provider-name`, an id that matches
the directory name, a well-formed version, and an `xbmc.addon.metadata`
extension.

## Pull a package

```bash
oras pull ghcr.io/ultra-cube/gate-os/addons/skin.gateos:0.1.0
oras pull ghcr.io/ultra-cube/gate-os/addons/service.gateos.bridge:latest
```

## Install in Kodi

1. Download the zip (from `oras pull` or the GitHub Release).
2. In Kodi, enable **Settings > System > Add-ons > Unknown sources**.
3. Open **Add-ons > Install from zip file** and select the zip.

## Workflow

`.github/workflows/packages.yml`:

* Pull requests that touch `addons/` or the packaging files only build and
  validate. They never push.
* A tag push `v*`, or a manual run started against a tag, builds, then
  publishes to GHCR (`packages: write` only in that job) and uploads the zips
  to the release of that tag if it exists. The workflow never creates a
  release. A manual run against a branch builds only.

## Manual steps for the repository owner

* New GHCR packages are private by default. To make each one public, open the
  package page on GitHub (**Packages** on the organization or repository),
  then **Package settings > Change visibility > Public**. This cannot be done
  from the workflow.
* Optionally link each package to the repository there so it inherits access.
  The `org.opencontainers.image.source` annotation normally does this on the
  first push.

## Not verified

* The workflow has not run yet. The ORAS push, GHCR login and release upload
  steps are untested.
* The zips have not been installed in a Kodi runtime. Only the `addon.xml`
  structure and the zip layout are checked, by unit tests.
