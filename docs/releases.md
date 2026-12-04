# Releases

Published Gate-OS releases and their health.

- Release process, channels, rollback, key rotation, mirrors:
  [releasing.md](releasing.md)
- Release signing keys: [security/release-key.pub](security/release-key.pub)
- Machine-readable feed: `releases-manifest.json` on the `release-manifest`
  branch, attached to every release, and mirrored at
  `https://gate-os.ucubetech.com/api/releases.json`.
- Link/mirror monitoring: `.github/workflows/link-check.yml` opens an issue
  when a published URL breaks.
