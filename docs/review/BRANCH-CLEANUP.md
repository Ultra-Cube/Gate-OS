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

# Branch cleanup record

Every remote branch is compared with `origin/main` before deletion. A branch with zero commits that are not in `main` loses nothing when deleted. Restore any branch from its tip SHA:

```bash
git push origin <sha>:refs/heads/<name>
```

## Cleanup — 2026-12-20

`delete_branch_on_merge` is now on, so GitHub deletes a PR branch when the PR merges. Branch protection on `main` requires a PR and the checks `lint-and-validate`, `Build documentation` and `api-tests`, and blocks force-push and deletion.

| Branch | Tip SHA | Commits not in main | How it went |
|---|---|---|---|
| `feat/gate-shell-v2-menus` | `27a54f6` | 0 | Merged in PR #19; deleted by hand |
| `feat/release-manifest-pipeline` | `a7e2d1b` | 0 | Never used; deleted by hand |
| `dependabot/github_actions/actions/attest-build-provenance-4` | `9f3923f` | 0 | PR #20 merged; deleted on merge |
| `dependabot/pip/cryptography-gte-42-and-lt-52` | `bdadf24` | 0 | PR #21 merged; deleted on merge |
| `fix/nightly-optional-signing` | `3ae896b` | 0 | PR #23 merged; deleted on merge |
| `feat/packages` | `7b2f4d5` | 0 | PR #28 merged; deleted on merge |
| `fix/docs-strict-dates` | `b8bca43` | 0 | PR #29 merged; deleted on merge |

Kept on purpose:

| Branch | Why |
|---|---|
| `main` | The code branch |
| `release-manifest` | Data branch: signed `releases-manifest.json` read by `gateos update check` |
| `gh-pages` | Data branch: the published documentation site |

## Earlier cleanup — 2026-11-30

Every remote branch was checked against `origin/main` before the cleanup. A branch with zero unique commits loses nothing when deleted. To restore any branch from this table:

```bash
git push origin <sha>:refs/heads/<name>
```

| Branch | Tip SHA | Commits not in main | Tip subject |
|---|---|---|---|
| `chore/ai-workspace` | `cbbda35e3b1474bf4c732454ab6ce185dab252b2` | 0 | docs(ai): record Checkpoint A evidence |
| `dependabot/github_actions/actions/cache-6` | `ed66d60d43b0cb148214610be72b20e62e45cb8c` | 1 | build(deps): bump actions/cache from 4 to 6 |
| `dependabot/github_actions/actions/checkout-7` | `e46ebcf1190ff120fdc59bff028566887bc7f7f3` | 1 | build(deps): bump actions/checkout from 4 to 7 |
| `dependabot/github_actions/actions/setup-node-7` | `f43d88366e22d984f288bb8b44ff0620278b7e8d` | 1 | build(deps): bump actions/setup-node from 4 to 7 |
| `dependabot/github_actions/actions/setup-python-7` | `3fe437351f53058fc8a3e83c5bee1f5dfc8b1d75` | 1 | build(deps): bump actions/setup-python from 5 to 7 |
| `dependabot/github_actions/actions/upload-artifact-7` | `2d34f612244aa9e695ad19ad9fc7f5a7e95cbe3d` | 1 | build(deps): bump actions/upload-artifact from 4 to 7 |
| `docs/multi-agent-review` | `3b16c2e4554ea474142e9bd7f863e70b801cdad4` | 1 | docs(review): multi-agent review of branches, docs, ISO readiness, code and Gate Menu |
| `docs/phase2-project-identity` | `358892563ebc619b6596a5734d8cf73577a8abcf` | 0 | docs(identity): publish truthful Steel Gate project baseline |
| `docs/phase3-integration-spec` | `225d4b63c0a72b6b7448ee95d7e13eae4f34117a` | 0 | docs(architecture): define Steel Gate integration contract |
| `docs/phase4-concept-ui` | `7d06a15ea9c86141fe037e896bf18d63fd019dcc` | 0 | docs(ui): add Gate-OS concept shell and design tokens |
| `feat/iso-first-boot` | `c2fd4fe8b0c5e45d1e60ddfda260999c9a6bb7a5` | 25 | docs: Gate Menu loads without QML errors; image SBOM produced |
| `feat/phase0-audit` | `3334d9a9e47ddfcee23b0a2d440d7e33239a432d` | 0 | docs(audit): establish Steel Gate Phase 0 ground truth |
| `feat/phase1-installable-iso` | `007a503b34610f5a769e48e4b47d829581597983` | 0 | feat(iso): harden Ubuntu build path and add QEMU smoke tests |
| `feat/phase5-ultra-ai-prototype` | `8e729843ce85d65e72d0df5a55bbfd3beb6e7778` | 0 | feat(ai): add offline native UI policy prototype |
| `feat/phase6-security-hardening` | `48563410cc6dcb2e01b118ac11062b2cd504f32b` | 0 | ci(iso): run build and QEMU evidence on hardening branch |
| `feature/0.0.5-roadmap` | `7e46ed071cd84f0154d9bb78e1d4a474b961f2e8` | 0 | docs(roadmap): add 0.0.5 release plan placeholder |
| `feature/api-shutdown-endpoint` | `2a7cbf5f9ab51beea8287e99404bedda8c213199` | 0 | feat(api): add /shutdown endpoint with telemetry flush |
| `gh-pages` | `6eec19dfca1b0a849ba4faef36c488401f6eeec8` | 1 | Deployed 6b00470 with MkDocs version: 1.6.1 |
| `main` | `18275e102bb113d1c3d705f37bddb412e260ddf9` | 0 | feat(iso): I1 live-build tree ΓÇö Plasma live ISO with gateos-manager |

## Decisions

- **Kept:** `main`, and `gh-pages` (the published MkDocs site; it is built output with its own history, never merged).
- **Deleted, fully merged** (0 unique commits): `chore/ai-workspace`, `docs/phase2-project-identity`, `docs/phase3-integration-spec`, `docs/phase4-concept-ui`, `feat/phase0-audit`, `feat/phase1-installable-iso`, `feat/phase5-ultra-ai-prototype`, `feat/phase6-security-hardening`, `feature/0.0.5-roadmap`, `feature/api-shutdown-endpoint`.
- **Superseded and deleted:** the five `dependabot/github_actions/*` branches. Their version bumps (checkout v7, setup-python v7, setup-node v7, upload-artifact v7, cache v6) were applied directly to all workflows in `feat/iso-first-boot`.
- **Merged, then deleted:** `feat/iso-first-boot` and `docs/multi-agent-review`. The single commit on the latter (`3b16c2e`) is the base of the former.
