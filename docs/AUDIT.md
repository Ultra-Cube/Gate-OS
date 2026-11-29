# Gate-OS Audit

**Last updated:** 2026-11-29. **Branch:** `feat/iso-first-boot`.
**Original audit:** Phase 0, 2026-11-01. This revision folds in the review round recorded under [review/](review/EXECUTION-PLAN.md) and the first CI evidence for the live-build ISO.

This file states what is true. Plans live in [ROADMAP.md](ROADMAP.md). Every row below names an evidence path. A row without evidence would be removed.

## Executive finding

Gate-OS is a Python environment-manager prototype with a growing test suite, plus a live-build ISO that now builds in CI and boots unattended on BIOS and UEFI. It is pre-alpha. There is no signed release, no tested installation to disk, no real-hardware boot, and no ISO SBOM. Most Phase 6 security controls exist as code but are off by default, and one switch path bypasses them.

## Measured baseline

| Metric | Value | Date | Evidence |
|---|---|---|---|
| Local tests | 431 passed, 1 skipped | 2026-11-29 | local `pytest -q` run reported by the orchestrator |
| Local tests, earlier | 403 collected, 401 passed, 2 failed (a FastAPI route-introspection test and a POSIX exec-bit test on Windows) | 2026-11 review | [review/CODE-REVIEW.md](review/CODE-REVIEW.md) section 1.1 |
| Coverage, `gateos_manager` | 92% (2,016 statements, 166 missed), measured at 403 tests; not re-measured at 431 | 2026-11 review | [review/CODE-REVIEW.md](review/CODE-REVIEW.md) section 1 |
| Coverage, MCP packages | 0% (`gateos_mcp` 52 statements, `ultra_ai_mcp` 35), excluded from every coverage command | 2026-11 review | same |
| CI coverage gate | 70% | read 2026-11 | `.github/workflows/ci.yml` (`--cov-fail-under=70`), `.github/workflows/publish.yml` |
| ISO build | Passed in about 450 s from the `iso/` live-build tree | CI run 46300700094, commit `c8a78c9` | [run](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46300700094) |
| ISO size | 1,922,040,450 bytes, about 1.79 GiB, inside the 3.0 GiB budget | same run | same run, [ADR-0002](decisions/ADR-0002-i0-base-stack.md) |
| BIOS unattended boot | Passed in 89 s; six serial markers in order, ending `GATEOS-CI-OK` | same run | same run, `scripts/qemu-boot-test.sh` |
| UEFI unattended boot | Passed; same six markers | same run | same run |
| Install to disk via Calamares | Not verified | none | no Calamares tree in `iso/` |
| Real hardware | Not verified | none | none |
| Signed release, ISO SBOM | Not done | none | none |

## Claims versus evidence

| Claim (where it appeared) | Reality today | Evidence |
|---|---|---|
| "Installable ISO" (old README) | A live ISO builds and boots in QEMU. No installer is present, so it is not installable. | CI run above; `iso/` has no Calamares config ([review/ISO-READINESS.md](review/ISO-READINESS.md) section 3) |
| "Ubuntu 24.04 LTS ISO builder: shipped" via `gateos_manager/packaging/` (old README) | The shipped build path is `iso/build.sh`. `gateos_manager/packaging/` has no production caller. | [review/CODE-REVIEW.md](review/CODE-REVIEW.md) section 2.1; [BUILDING.md](BUILDING.md) |
| "UEFI boot is expected to fail until I2" ([BUILDING.md](BUILDING.md), Known limitation) | Stale. The UEFI boot proof passed in the CI run above. Needs correction by the BUILDING.md owner. | CI run 46300700094 |
| 403 tests passing (old README badge) | 431 passed, 1 skipped on 2026-11-29. The badge was hard-coded and is removed. | local run; [review/DOCS-REVIEW.md](review/DOCS-REVIEW.md) section 3.3 |
| 94% coverage (Phase 0 audit) | 92% on `gateos_manager` at 403 tests. Coverage excludes `# pragma: no cover` security code and both MCP packages. | [review/CODE-REVIEW.md](review/CODE-REVIEW.md) sections 1 and 1.3 |
| Coverage badge (old README) | `coverage.svg` and `coverage.xml` do not exist. Badge removed. | [review/DOCS-REVIEW.md](review/DOCS-REVIEW.md) section 3.6 |
| 95% coverage gate (several docs) | CI enforces 70%. | `.github/workflows/ci.yml` |
| Production-ready security | Not claimed. See the security table below. | [review/CODE-REVIEW.md](review/CODE-REVIEW.md) section 3 |
| AppArmor/seccomp enforced | Flags are built only when `GATEOS_SECURITY_ENFORCE=1`. Default builds no security flags. No cgroup limits. Host profile loading not wired. The seccomp flag passes a bare name, not a file path. | `gateos_manager/security/isolation.py:20-35`, `gateos_manager/containers/manager.py:138` |
| Signed manifests protect switching | Enforced only when `GATEOS_REQUIRE_MANIFEST_SIGNATURES=1`, and not on `perform_switch()`. No key provisioning. | `gateos_manager/switch/orchestrator.py:70-74`, `:156-183` |
| Digest-pinned supply chain | Enforced only when `GATEOS_REQUIRE_DIGESTS=1`. All 8 images in the 4 example manifests use mutable tags (7 are `:latest`), so enabling it breaks every shipped environment. | `gateos_manager/manifest/loader.py:149-155`; `examples/environments/*.yaml` |
| OTA updates verified | SHA-256 and Ed25519 checks run only with `GATEOS_UPDATE_REQUIRE_VERIFY=1`. The Ed25519 path is never executed by a test. No rollback exists. | `gateos_manager/updater.py:160-224` |
| Plugin signatures | Presence of a `.sig` filename is accepted. The verifying key is read from the plugin itself. Hooks run in-process. | `gateos_manager/plugins/registry.py:70-94`, `:163-168` |
| WebSocket `/ws/status` is authenticated | Authentication runs before accept, but fails open when no token and no OIDC are configured, which is the default. `GET /environments` and `/metrics` have no auth. | `gateos_manager/api/websocket.py:128-135`, `gateos_manager/api/auth.py:40-49` |
| Seven environments | 4 manifests exist (design, dev, gaming, security). No Media manifest, no Everyday manifest, no Business manifest. 5 AppArmor profiles exist (design, dev, gaming, media, security). | `examples/environments/`, `profiles/apparmor/` |
| Mobile companion | WebSocket API exists. No `mobile/` client directory exists. | [review/DOCS-REVIEW.md](review/DOCS-REVIEW.md) section 6.3 |
| Service unit `gateos-manager.service` (old README) | Only `gateos-api.service` exists. The OTA drop-in in `updater.py` targets the missing name. | `data/systemd/gateos-api.service`; `gateos_manager/updater.py:232`, `:258`; [review/DOCS-REVIEW.md](review/DOCS-REVIEW.md) section 7.3 |
| Switch latency under 3 s | Only a dry-run measurement exists (tens of milliseconds). That is not real-hardware latency. | `tests/test_perf_switch_latency.py` |
| Test suite is clean | 44 Ruff errors in `gateos_manager`, 117 in `tests`. | [review/CODE-REVIEW.md](review/CODE-REVIEW.md) section 1 |
| Branches need integration | 11 of 12 remote branches are fully merged into `main`. Only `gh-pages` diverges. | [review/BRANCH-REVIEW.md](review/BRANCH-REVIEW.md) |

## Security findings

Verdicts from [review/CODE-REVIEW.md](review/CODE-REVIEW.md) section 3.

| Area | Verdict | Main gap |
|---|---|---|
| WebSocket auth | Partially fixed | Fails open by default; token accepted in the query string |
| JWT/OIDC | Partially fixed | Algorithm read from the token header; audience may be empty; accept path has no test |
| Manifest signature on switch | Partially fixed | Off by default; `perform_switch()` bypasses it |
| Container isolation flags | Partially fixed | Off by default; no cgroup limits; unvalidated `apparmor=` value |
| Image digest pinning | Partially fixed | Warn-only by default; shipped manifests violate it |
| OTA integrity | Partially fixed | Signature check needs the secure flag; Ed25519 path untested |
| Plugin verification | Still open | Non-cryptographic; self-supplied key; code injection sink at `plugins/registry.py:101-105` |
| Token handling | Partially fixed | Non-constant-time compare; rotation not persisted; no rate limit on rotation; rate-limit key chosen by caller; UI client sends the wrong header |
| Shell injection | Partially fixed | No `shell=True` anywhere; one Python code injection sink in the plugin check |
| Committed secrets | Clean | Nine-pattern scan found nothing |

Missing dependency declarations: `cryptography` is imported directly but only arrives through `python-jose[cryptography]`; PyGObject has no extra. See [review/CODE-REVIEW.md](review/CODE-REVIEW.md) section 4.

## Version discrepancy

Four version strings exist in the code, and git tags disagree with all of them.

| Source | Value |
|---|---|
| `pyproject.toml` line 6 | `0.0.6` |
| `gateos_manager/__init__.py:3` | `1.0.0-beta` |
| `gateos_manager/api/server.py:44` | `0.0.3` |
| `gateos_manager.egg-info/PKG-INFO:3` | `0.0.0` (stale build metadata, not tracked source) |
| git tags | `v0.0.3`, `v0.0.4`, `v1.0.0-beta`, `v1.1.0`, `v1.2.0`, `v1.3.0` |

Source: [review/DOCS-REVIEW.md](review/DOCS-REVIEW.md) section 3.1. This stream may not edit code. Required edits, to be made by the code owner:

1. Decide the version. Tags already reach `v1.3.0`, so a `0.0.x` value moves backwards under SemVer. Recommended: keep `pyproject.toml` as the single source and set it to the next real release (`2.0.0a1` per the roadmap's `v2.0.0-alpha.1` candidate) when Checkpoint 1 passes. Until then pick one value and use it everywhere.
2. `gateos_manager/__init__.py:3`: replace the literal with a lookup, for example `from importlib.metadata import version, PackageNotFoundError` and `__version__ = version("gateos-manager")` inside `try`, falling back to a constant on `PackageNotFoundError`.
3. `gateos_manager/api/server.py:44`: change `version="0.0.3"` to `version=__version__` imported from `gateos_manager`.
4. `pyproject.toml` line 6: set to the decided value.
5. Regenerate `gateos_manager.egg-info` (`pip install -e .`) or ensure it stays untracked.
6. Rename the unit reference at `gateos_manager/updater.py:232` and `:258` from `gateos-manager.service` to `gateos-api.service`, and fix the two assertions in `tests/test_updater_extended.py:195` and `:230`.
7. Add an `I`-prefixed or tag-based release note only after a tag exists; do not state a version in documents (they link to [CHANGELOG.md](../CHANGELOG.md)).

## Documentation debt outside this stream's files

Found in [review/DOCS-REVIEW.md](review/DOCS-REVIEW.md) and not changed here because other streams or owners hold these files.

| File | Problem |
|---|---|
| `docs/BUILDING.md` | Says the UEFI job is expected to fail; the CI run shows it passed. |
| `docs/index.md` | Badges and status table state 198 tests and v1.0.0-beta. |
| `docs/README.md` | Draft from 2025-08-23, duplicates `docs/index.md`. |
| `docs/contributing.md`, `docs/release-checklist.md`, `docs/plan/requirements.md`, `docs/product/features.md`, `docs/business/vision-mission.md`, `docs/architecture/supply-chain.md`, `docs/architecture/overview.md` | State 95% coverage or older test counts. |
| `docs/ui-ux/gate-menu.md`, ADR-0002, `docs/re/findings/s1*.md`, `s2*.md` | Reuse `M11`/`M13` identifiers that mean different things elsewhere. |
| `docs/re/decisions/0001-builder-backend.md` | Collides with ADR-0001 numbering. |
| `docs/roadmap/0.0.5-plan.md`, `docs/release/v1.0.0-beta.md`, `docs/mobile/companion-api.md`, `project-template/` | Stale or generic; candidates for archive. |
| `docs/installation/guide.md` | Replaced by a pointer to [INSTALL.md](INSTALL.md) in this revision. |

## License and dependency evidence

Runtime dependencies are PyYAML, jsonschema and python-jose. FastAPI, Uvicorn, Pydantic and watchdog are extras. The repository license is GPL-3.0-or-later. The third-party register is [LICENSES-AND-THIRD-PARTY.md](LICENSES-AND-THIRD-PARTY.md). Container images, ISO packages, fonts, icons, proprietary clients and Android/GApps components still need classification before any distribution.

## Prioritized backlog

1. Close the authentication gaps: fixed algorithm allowlist, tested accept path, constant-time compare, auth on read endpoints, rate limit keyed by peer address.
2. Make `perform_switch()` use the same checks as `switch_environment()`, or remove it from the public API.
3. Decide secure-by-default: digest pins, manifest signatures, isolation flags. Pin the example manifests first so the default can be turned on.
4. Fix plugin trust: key from a Gate-OS trust store, argv instead of an interpolated `-c` string.
5. Add Calamares to `iso/` and an install-and-reboot CI test (I2).
6. Put the Gate Menu minimum subset on the ISO (I3).
7. Produce `SHA256SUMS`, an ISO SBOM and a signature; log one real-hardware boot (I9).
8. Include `gateos_mcp` and `ultra_ai_mcp` in coverage and publish coverage as a CI artifact.

## Conclusion

Suitable for continued engineering. Not suitable for any release claim. The next evidence the project needs is an unattended Calamares install-and-reboot in CI.
