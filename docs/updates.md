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

# In-system updates

Gate-OS checks for new releases itself, tells you, and updates only the way
you have chosen. Everything it downloads is checked against signatures made
with the Gate-OS release key. Release process and key handling:
[releasing.md](releasing.md). Published releases: [releases.md](releases.md).

## Quick start

```bash
gateos update check        # fetch + verify the signed manifest, report
gateos update status       # mode, last check, staged update (no network)
gateos update download     # stage the update (verified)
gateos update apply --yes  # apply the staged update
gateos update rollback --yes
gateos update mode         # show; `gateos update mode auto` to change
```

`check` prints the manifest URL it used and the GitHub release page for the
version it found, for example
`https://raw.githubusercontent.com/Ultra-Cube/Gate-OS/release-manifest/releases-manifest.json`
and `https://github.com/Ultra-Cube/Gate-OS/releases/tag/v2.0.0`.

The older `gateos check-update` and `gateos apply-update` commands still
work. They do not verify the manifest signature; use `gateos update` for the
verified path.

## Modes

Set with `gateos update mode <mode>`, `PUT /update/mode`, or
`GATEOS_UPDATE_MODE`. The default is `notify`.

| Mode | Periodic check | Downloads | Applies |
|---|---|---|---|
| `manual` | no (you run `check`) | only when you ask | only when you ask |
| `notify` (default) | yes, every ~6 h | never on its own | only when you ask |
| `auto` | yes | yes: downloads, verifies, stages | at the next boot, only if still compatible and verified |

Per release you can answer a notification with `gateos update choose
<version> accept|later|skip` (`POST /update/choice`):

* `skip` hides that version and keeps `auto` from staging it.
* `later` snoozes it for 24 hours.
* `accept` records that you want it. It does not apply anything by itself.

An explicit `download` or `apply` you run is never blocked by `skip`/`later`,
but `apply` still refuses an incompatible or unverifiable update.

The notification is a badge: `GET /update/status` returns `"badge": true` and
`notification` (version, channel, security-fix flag, release notes URL), and
the same data is written to `/var/lib/gateos/update/notification.json`.
Showing that badge in the Gate Menu is not implemented yet.

## Channels

`stable` (default), `beta`, `nightly`. Set with `gateos update mode --channel
beta`, `GATEOS_UPDATE_CHANNEL`, or `--channel` on `check` / `download`. A
channel without a release reports `no-release`.

## Version rules

Versions are compared as SemVer, pre-releases included:
`2.0.0-alpha.2 < 2.0.0-beta.1 < 2.0.0-rc.1 < 2.0.0`. The installed version
(Python spelling `2.0.0a2`) is read as `2.0.0-alpha.2`.

A newer release is *compatible* when every declared requirement holds.
Otherwise `check` reports `incompatible` with the reason and nothing is
offered for download or apply.

| Manifest field | Meaning |
|---|---|
| `minUpgradeFrom` | lowest version that may upgrade directly |
| `maxUpgradeFrom` | highest version that may upgrade directly |
| `blockedFrom` | exact versions that must not upgrade directly |
| `channel` | channel the release was built for |
| `compat.arch` | CPU architectures (`amd64`, `arm64`) |
| `compat.minPython` | minimum Python of the installed manager |
| `compat.api` | control-API version the release needs (installed: 1) |
| `compat.os` | accepted `ID-VERSION_ID` from `/etc/os-release` |

A requirement the machine cannot answer (for example an unreadable
`os-release`) counts as not met. All fields are optional; see
`schemas/releases-manifest.schema.json`.

## Security chain

```text
raw GitHub URL --https--> releases-manifest.json + .sig
   Ed25519 verify against /etc/gateos/keys/signing.pub or release.pub
   reject: unsigned, unknown key, bad signature, expired
        |
        v  manifest lists asset sha256 values
SHA256SUMS (+ .sig)  --verify, same keys-->  ISO sha256
        |
        v
ISO downloaded to a .partial directory, sha256 + size checked,
then renamed into /var/cache/gateos/updates/staging/<version>/
        |
        v  `apply` repeats every check on the files on disk
apply backend (GATEOS_UPDATE_APPLY_HOOK)
```

* The image trusts two public keys: `signing.pub` (manifest signing key,
  `keys/signing.pub`) and `release.pub` (release key,
  `docs/security/release-key.pub`). The published manifest is signed with the
  release key, so the image ships both.
* If the manifest carries `publicKeyFingerprint`, it must match the key that
  verified it. `expiresAt` (CI sets it 30 days after generation) is checked
  at download time; staged files are re-verified at apply time without the
  expiry so an offline install still works.
* Only `https` URLs are fetched. Asset names are allow-listed. Downloads stop
  at the size the signed manifest declares.
* Signature verification cannot be turned off for `gateos update`. A
  `GATEOS_SECURITY_ENFORCE=0` posture does not relax it.
* Apply is all-or-nothing: the backend is called with a journal entry in
  place. If it fails, the backend is asked to roll back, the previous version
  stays current, and the staged files are kept. A crash mid-apply leaves the
  journal, which blocks another apply until `gateos update rollback` runs.

## Apply backend

`gateos update apply` and `rollback` call an executable at
`GATEOS_UPDATE_APPLY_HOOK` (default `/usr/lib/gateos/update-apply`):

```text
update-apply apply --version <v> --payload <iso> --previous <installed>
update-apply rollback --to <version>
```

Exit 0 means success. The backend must be atomic: after a failed `apply` the
system still boots the previous version. **This repository does not ship a
backend.** Without one, `apply` stops before changing anything and says so.

## Timer and units

| Unit | Purpose |
|---|---|
| `gateos-update-check.timer` | boot + 10 min, then every 6 h, randomised, persistent |
| `gateos-update-check.service` | runs `gateos update tick` as `gateosd`; always exits 0 (offline is not a failure) |
| `gateos-update-apply.service` | at boot, runs `gateos update apply --at-boot`; does nothing unless mode is `auto` with a staged update and no inhibitor |

Any file in `/run/gateos/inhibit.d/` blocks the boot-time apply (the safe-point
veto, for example while an installer or a game session holds the machine).

## Files and environment

| Item | Default |
|---|---|
| Config | `/var/lib/gateos/update/config.json` |
| State | `/var/lib/gateos/update/state.json` |
| Staging | `/var/cache/gateos/updates/staging/<version>/` |
| `GATEOS_UPDATE_MANIFEST` | manifest URL (https) |
| `GATEOS_UPDATE_STATE_DIR`, `GATEOS_UPDATE_DIR` | state and cache locations |
| `GATEOS_UPDATE_PUBLIC_KEY`, `GATEOS_UPDATE_RELEASE_KEY` | trusted keys |
| `GATEOS_UPDATE_DISABLE=1` | turn every check into a no-op |

## API

All routes need the control-API token. `apply` and `rollback` need
`{"confirm": true}`.

| Route | Purpose |
|---|---|
| `GET /update/status` | mode, last check, badge, staged update (no network) |
| `POST /update/check[?channel=]` | fetch and verify now |
| `POST /update/download` | stage the update |
| `POST /update/apply` | apply the staged update |
| `POST /update/rollback` | return to the previous version |
| `GET` / `PUT /update/mode` | read or set `mode` and `channel` |
| `POST /update/choice` | `accept`, `later` or `skip` for a version |

Refusals return HTTP 409 with the reason.

## What is not verified

* **Real OTA on hardware.** Nothing here has updated a real or virtual Gate-OS
  installation. Tests use a fake network, real Ed25519 signatures and a
  scripted apply backend. How an ISO becomes a bootable new system, and how a
  rollback restores the old one, depends on a backend that does not exist yet.
* The timer and apply units are covered by file checks, not by a boot test.
* The release workflow has not yet produced a manifest with `expiresAt` or
  `compat`; the published beta manifest has neither, and no
  `publicKeyFingerprint`. Those checks are tested only with generated data.
* Offline detection treats any connection failure as offline; a captive
  portal that answers with HTML shows up as a rejected (unsigned) manifest.
* Shell integration (the badge in the Gate Menu) is not built; the API and
  `notification.json` are ready for it.
* Key rotation: the image carries the keys it was built with. A release signed
  with a new key is rejected until an update that adds the key is installed
  by other means.
