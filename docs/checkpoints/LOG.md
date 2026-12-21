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

# Checkpoint log

Append-only index of gate reviews. One row per checkpoint. The individual reports stay where they are; this table links them and records the status stated in each report, not a new judgement. Programme context is in [../ROADMAP.md](../ROADMAP.md).

| Checkpoint | Phase | Report | Last commit date | Status stated in the report |
|---|---|---|---|---|
| A | Part A, before Phase 0 | [CHECKPOINT-A](../ai-workspace/CHECKPOINT-A.md) | 2026-11-01 | Approved by maintainer; Phase 0 authorized |
| 0 | Phase 0, audit | [CHECKPOINT-0](CHECKPOINT-0.md) | 2026-11-01 | Pending maintainer approval |
| 1 | Phase 1, ISO alpha slice | [CHECKPOINT-1](CHECKPOINT-1.md) | 2026-11-01 | Pending evidence and maintainer approval |
| 2 | Phase 2, README rewrite | [CHECKPOINT-2](CHECKPOINT-2.md) | 2026-11-01 | Pending docs-build evidence and maintainer approval |
| 3 | Phase 3, integration spec | [CHECKPOINT-3](CHECKPOINT-3.md) | 2026-11-01 | Pending maintainer approval |
| 4 | Phase 4, concept UI | [CHECKPOINT-4](CHECKPOINT-4.md) | 2026-11-01 | Pending rendered screenshot evidence and maintainer approval |
| 5 | Phase 5, offline Ultra AI | [CHECKPOINT-5](CHECKPOINT-5.md) | 2026-11-01 | Pending maintainer approval |
| 6 | Phase 6, security hardening | [CHECKPOINT-6](CHECKPOINT-6.md) | 2026-11-01 | Pending maintainer approval; release gates remain open |
| I1 | ISO live boot, enforcing security defaults, install proof pending | [CHECKPOINT-I1](CHECKPOINT-I1.md) | 2026-11-30 | Pending maintainer approval; decisions listed in the report |
| I3 | Installable ISO: scripted install proof passes, Gate Menu packaged, isolation defaults | [CHECKPOINT-I3](CHECKPOINT-I3.md) | 2026-11-30 | Pending maintainer approval; decisions listed in the report |
| A0 | Attribution audit and identity lookup | [CHECKPOINT-A0](CHECKPOINT-A0.md) | 2026-12-05 | Verified accounts recorded; license wording discrepancy remains unresolved |
| PR19 | Attribution, Gate Menu regression, DDE safety gate, and footer continuation | [CHECKPOINT-PR19-CONTINUATION](CHECKPOINT-PR19-CONTINUATION.md) | 2026-12-06 | Local tests pass; remote CI, real-ISO evidence, license intent, and Phase H remain open |

## Evidence entries without a checkpoint report

| Date | Item | Evidence |
|---|---|---|
| 2026-11-29 | I1: ISO built from `iso/` in CI; BIOS and UEFI unattended boot proof passed | [CI run 46300700094](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46300700094), commit `c8a78c9` |
| 2026-11-30 | I1 repeat: ISO built and BIOS and UEFI boot proof passed again; scripted install proof not yet passing | [CI run 46437480171](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46437480171/jobs), commit `23943d7`; report [CHECKPOINT-I1](CHECKPOINT-I1.md) |
| 2026-11-30 | I2/I3: first ISO with the Gate Menu plasmoid; BIOS and UEFI live boot passed; scripted install proof (install, then boot from disk alone) passed on BIOS and UEFI | [CI run 46511309433](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46511309433/jobs), commit `9210068`; report [CHECKPOINT-I3](CHECKPOINT-I3.md) |
| 2026-11-30 | Repeat: all proofs passed again; Gate Menu probe section empty (harness stopped at `GATEOS-CI-OK`) | [CI run 46515608649](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46515608649/jobs), commit `7daa4d8` |
| 2026-11-29 | Review round: branches, code and security, docs, ISO readiness, Gate Menu plan | [review/EXECUTION-PLAN.md](../review/EXECUTION-PLAN.md) |

Dates in the table are the last git commit dates of the report files as recorded in [../review/DOCS-REVIEW.md](../review/DOCS-REVIEW.md), not approval dates. No report in this table has a recorded maintainer approval except checkpoint A.
