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

# Quickstart

Run the Gate-OS manager from a source checkout. Gate-OS is pre-alpha: there is no published release, ISO or package. Commands below were written against the CLI source in `gateos_manager/cli.py` and have not all been re-run end to end.

---

## Prerequisites

- Python 3.11+
- Linux (Ubuntu 22.04+ or Fedora 38+ recommended)
- `podman` or `docker` (optional — required only for container environments)
- `systemd` (optional — required for service switching; dry-run mode works without it)

---

## Install

<!-- MkDocs Material content tabs indent their code blocks. -->
<!-- markdownlint-disable MD046 -->

=== "pip (development)"

    ```bash
    git clone https://github.com/Ultra-Cube/Gate-OS.git
    cd Gate-OS
    make setup        # creates venv + installs dev deps
    source .venv/bin/activate
    ```

---

## 1. Validate a manifest

```bash
# Validate the example gaming environment manifest
gateos validate examples/environments/gaming.yaml
```

If validation fails, the error message names the schema path and reason.

---

## 2. Start the Control API

```bash
export GATEOS_API_TOKEN="$(openssl rand -hex 32)"
gateos api            # binds 127.0.0.1:8088 by default (--host, --port)
```

Open `http://127.0.0.1:8088/docs` for the interactive Swagger UI.

The `gateos` CLI has no `list` or `switch` command. Switching goes through the API:

```bash
curl -s http://127.0.0.1:8088/environments \
     -H "Authorization: Bearer $GATEOS_API_TOKEN"

curl -s -X POST http://127.0.0.1:8088/switch/dev \
     -H "Authorization: Bearer $GATEOS_API_TOKEN"
```

Switching to a real environment on real hardware is not yet verified.

---

## 3. Check for updates

```bash
gateos check-update          # queries the GitHub Releases API
gateos apply-update          # dry-run by default
gateos apply-update --yes    # downloads into GATEOS_UPDATE_DIR
```

No Gate-OS release is published yet, so `check-update` has nothing to report.

---

## Next Steps

- [Configuration reference](configuration.md) — all environment variables
- [Architecture overview](../architecture/overview.md) — how the switch engine works
- [Manifest schema](../architecture/environments.md) — define your own environments
- [Control API reference](../api/control-api.md) — REST endpoints
