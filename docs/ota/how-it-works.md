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

# OTA Updates — How It Works

> **Status:** early implementation, not yet verified end to end. No Gate-OS release, `.deb` or ISO is published, so `check-update` has nothing to find today. Source of truth: `gateos_manager/updater.py`. The module's own docstring still calls parts of it a stub.

Gate-OS can check the GitHub Releases API for a newer version and stage a package download.

---

## CLI

```bash
gateos check-update            # query the release feed
gateos apply-update            # dry-run (default): HEAD request to the download URL
gateos apply-update --yes      # download and stage the package
```

`apply-update --yes` writes `gateos-<version>.deb` and a matching `.ready` marker into `GATEOS_UPDATE_DIR` (default `/var/cache/gateos/updates`). If the release provides a SHA-256 URL, the checksum is verified and a mismatch deletes the download. The Ed25519 signature is checked only in secure update mode (`GATEOS_UPDATE_REQUIRE_VERIFY`), which needs a public key at `GATEOS_UPDATE_PUBLIC_KEY` (default `/etc/gateos/keys/signing.pub`).

The CLI has no `--include-prerelease` option and no `schedule-apply` command.

---

## Applying a staged update

`schedule_apply()` in `updater.py` is a Python function. It is not exposed on the CLI. See [Schedule Apply](schedule-apply.md).

---

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `GATEOS_UPDATE_FEED` | GitHub Releases API (`Ultra-Cube/Gate-OS`, latest) | Release feed URL |
| `GATEOS_UPDATE_DIR` | `/var/cache/gateos/updates` | Staging directory |
| `GATEOS_UPDATE_DISABLE` | unset | Set to `1` to disable update checks |
| `GATEOS_UPDATE_PUBLIC_KEY` | `/etc/gateos/keys/signing.pub` | Ed25519 public key for signature checks |
| `GATEOS_UPDATE_REQUIRE_VERIFY` | follows security posture | Require checksum and signature before staging |

Rollback after a failed update is not implemented.
