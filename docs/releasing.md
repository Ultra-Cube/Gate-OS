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

# Releasing Gate-OS

How a Gate-OS release gets from a tag to the website, the update feed and
the in-OS updater — with no manual copying. The audit that motivated this
pipeline is documented in the website repository's `docs/release-audit.md`;
the contract is `schemas/releases-manifest.schema.json`.

## Channels

| Channel | Source | GitHub release | Manifest slot |
|---|---|---|---|
| `stable` | tag `vX.Y.Z` (no suffix) | latest (`make_latest: true`) | `channels.stable` |
| `beta` | tag `vX.Y.Z-alpha.N`, `-beta.N`, `-rc.N` | prerelease | `channels.beta` |
| `nightly` | schedule (daily 02:00 UTC) → tag `nightly-YYYYMMDD` | prerelease | `channels.nightly` |

A channel with no release is `null` in the manifest — "No release yet" is a
valid state and the website must render a Planned state, not a fake download.

## Cutting a release

1. Update `CHANGELOG.md` (the `release-preflight.yml` workflow enforces an
   entry matching `pyproject.toml`) and bump `version` in `pyproject.toml`.
   Tag format: `vMAJOR.MINOR.PATCH` for stable, `vMAJOR.MINOR.PATCH-beta.N`
   (or `-rc.N`) for beta. `-alpha.N` tags are accepted and treated as beta.
2. Merge to `main`, then `git tag -a vX.Y.Z -m "Release vX.Y.Z" && git push origin vX.Y.Z`
   (or `scripts/release.sh`, which does tests + build + tag).
3. `build-iso.yml` runs preflight → ISO build → QEMU boot proof (BIOS+UEFI)
   → install proof → **release job gated on the protected `release`
   environment** (required reviewers = manual publish approval). It signs
   `SHA256SUMS` with the release Ed25519 key and publishes the ISO,
   `SHA256SUMS`, `SHA256SUMS.sig`, per-ISO `.sha256`, SPDX SBOM and package
   list.
4. `release-manifest.yml` fires on the `release: published` event, rebuilds
   `releases-manifest.json` for **all** channels from the GitHub Releases
   API, signs it, commits it to the `release-manifest` branch, attaches it
   (+`.sig`) to the release, attests provenance, and pings the website
   revalidation webhook.
5. The website serves the manifest at `/api/releases.json` (mirroring the
   `release-manifest` branch). `gateos check-update` reads the same file.

The pipeline is idempotent: re-running a workflow recomputes the manifest
from current GitHub Releases and overwrites the branch contents.

## Verification chain

```text
ISO  --sha256-->  SHA256SUMS  --Ed25519 sig-->  SHA256SUMS.sig
manifest (releases-manifest.json) --Ed25519 sig--> releases-manifest.json.sig
```

- `gateos apply-update` verifies: payload hash against its SHA256SUMS line,
  then the Ed25519 signature **over SHA256SUMS** (not over the multi-GB ISO).
- The website verification widget does the same in-browser with Web Crypto.
- Public key: [`docs/security/release-key.pub`](security/release-key.pub).
  Its SHA-256 fingerprint is `publicKeyFingerprint` in every manifest and
  must appear in every release note.

## Key custody and rotation

- Private key: PEM Ed25519, stored **only** as the `RELEASE_SIGNING_KEY`
  secret in the protected `release` GitHub Environment (Settings →
  Environments → release → required reviewers). Never in the repo, never
  in logs, never on a laptop longer than needed.
- Public key: committed at `docs/security/release-key.pub` and mirrored on
  the website.
- **Rotation:** generate a new Ed25519 pair; publish the new public key in
  a PR (update `release-key.pub`, CHANGELOG "Security" note); add the new
  private key as `RELEASE_SIGNING_KEY` in the `release` environment; cut a
  release — its manifest carries the new fingerprint. Keep the old public
  key published for one release cycle so in-flight downloads still verify;
  document the overlap window in the release notes. `gateos gen-keypair`
  exists for manifest keys; release keys are generated with
  `cryptography`/`openssl` and never touch the repo.

If `RELEASE_SIGNING_KEY` is not set, the ISO workflow does not fail. It prints a warning, skips the signature step, publishes without `SHA256SUMS.sig`, and writes "NOT signed" into the release notes. The updater rejects unsigned builds, so install an unsigned build only for manual testing.

## Yank / rollback

Mark the GitHub release as **pre-release** (or delete it) — the nightly
manifest rebuild then drops it from `stable` automatically. For a bad
nightly, delete the `nightly-*` release; the next schedule rebuild removes
it from the manifest. There is no force-push to `release-manifest` history
that matters: the branch is disposable, the signature is what counts.

## Mirrors and the 2 GiB limit

GitHub release assets must be < 2 GiB. The v2.0.0-alpha ISOs are ~1.82 GiB —
only ~190 MiB of headroom. When the ISO outgrows the limit (or sooner, for
resilience):

1. Upload the ISO to object storage (recommended: Cloudflare R2 — zero
   egress fees, S3-compatible; alternatives: Backblaze B2, SourceForge).
2. Set the repo **variable** `MIRROR_URLS_JSON`, e.g.
   `{"gate-os-2.1.0-amd64.iso": [{"provider":"mirror","url":"https://dl.example.com/gate-os-2.1.0-amd64.iso"}]}`
   or `{"*": [...]}` for all assets. `build-manifest-from-releases.py`
   merges these into every asset's `urls[]`; the site shows a mirror
   selector and the updater prefers `github` then `mirror`.
3. Optional Phase 2: torrent/magnet (`provider: "torrent"`) — the schema
   already accepts it.
4. The GitHub release keeps SHA256SUMS, signature, manifest and SBOM even
   if the ISO itself moves to the mirror-only strategy.

## Monitoring

`.github/workflows/link-check.yml` (scheduled) HEAD-checks every URL in the
published manifest, re-hashes the small assets, and opens an issue when a
link or mirror breaks.

## Secrets / variables required

| Name | Kind | Where |
|---|---|---|
| `RELEASE_SIGNING_KEY` | secret (PEM Ed25519 private key) | `release` environment |
| `SITE_REVALIDATE_URL` | variable | repository variables |
| `SITE_REVALIDATE_SECRET` | secret (HMAC key shared with the site) | `release` environment |
| `MIRROR_URLS_JSON` | variable | repository variables |
| `DISCUSSION_CATEGORY_ID` | variable | repository variables |

## In-system updater contract

`gateos update` (see [updates.md](updates.md)) trusts the manifest only if its
detached signature verifies against a key in the image. What CI must keep true:

- `releases-manifest.json.sig` is the Ed25519 signature over the exact bytes of
  `releases-manifest.json`, made with the release key.
- The manifest carries `expiresAt` (30 days after `generatedAt`). The nightly
  repair pass of `release-manifest.yml` refreshes it daily; if that pass stops
  for a month, clients reject the feed as expired and see no updates.
- Each channel entry may declare `minUpgradeFrom`, `maxUpgradeFrom`,
  `blockedFrom`, `channel` and `compat` (`arch`, `minPython`, `api`, `os`).
  `build-manifest-from-releases.py` writes `compat.arch` and `compat.api` for
  every release; set stricter values in `channels.json` for
  `gen-release-manifest.py` when a release needs them (for example
  `minUpgradeFrom` for a release that cannot upgrade from old versions).
- The ISO is installable only through its signed `SHA256SUMS`, so every
  release must keep publishing `SHA256SUMS` and `SHA256SUMS.sig`.
- Rotating the release key means shipping the new public key in the image
  (`/etc/gateos/keys/release.pub`) before releases are signed with it.
