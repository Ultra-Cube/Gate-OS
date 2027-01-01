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

# S9 — Gate-OS v1 builder output (own artifacts, Deep mode)

- **Target:** `scripts/build-iso.sh`, `scripts/qemu-boot-test.sh`, `.github/workflows/build-iso.yml` (this repo, Class B — ours)
- **Class:** B — Gate-OS's own outputs. Deep mode allowed.
- **Date:** 2026-11-27
- **Confidence:** high for script/workflow analysis; **no built ISO exists locally** (`dist/iso/` empty) — runtime claims are from CI config + code reading, not a local boot.

## What the v1 builder does (evidence: source reading)

`build-iso.sh` (309 lines) — "repack" strategy, not live-build:

1. Downloads **Ubuntu 24.04.1 Desktop amd64 ISO** (~6 GB) to `/tmp/ubuntu-base-24.04.iso`; verifies SHA256 against upstream `SHA256SUMS`.
2. Loop-mounts it, copies tree to `iso-root`, finds `*.squashfs`, `unsquashfs` into `chroot`.
3. Chroot customization: copies `gateos_manager` + `pyproject.toml`, installs `python3-gi`, GTK4/libadwaita introspection, PyYAML/jsonschema, **podman**, then `pip3 install --break-system-packages` the manager; enables `gateos-api.service`; sets hostname `gate-os`.
4. Re-packs squashfs (`xz -Xbcj`, 1M blocks), updates `casper/filesystem.size`.
5. Branding: `sed` replaces `Ubuntu→Gate-OS <ver>` in `boot/grub/grub.cfg`; writes `.disk/info`.
6. `xorriso -as mkisofs` hybrid ISO: isolinux (BIOS) + `boot/grub/efi.img` (UEFI) + GPT hybrid.
7. Emits `.sha256`.

`qemu-boot-test.sh` (52 lines): QEMU `q35`, 2 GB RAM, **TCG (no KVM)**, `-nographic -serial stdio`, 90 s timeout; pass = exit 0/124 and no `kernel panic|fatal|no bootable device` in serial log. Optional `--uefi` uses OVMF fd.

`build-iso.yml`: ubuntu-24.04 runner, caches the 6 GB base ISO, installs cubic/live-build/xorriso/qemu/ovmf, runs builder → sha256 check → QEMU BIOS + UEFI smoke → uploads ISO + serial logs as artifacts.

Dry-run verified locally: script parses, detects missing host tools correctly (WSL lacks squashfs-tools etc.), exits clean.

## Gaps vs Phase I1–I9 gates (what fails / what's missing)

| # | Gap | Evidence | Impact |
| --- | --- | --- | --- |
| G1 | **No installer** — ISO is a live image only; "install" = manual `dd`/chroot edits | no Calamares/subiquity anywhere in script or `data/` | Blocks I2 entirely |
| G2 | **Boot assertion is shallow** — serial-log grep only; TCG boot of a 6 GB-derived image in 90 s may not even reach the desktop | qemu-boot-test.sh | I1 "boots in QEMU both modes" technically runs but proves little; needs screenshot/needles (openQA-style, see `qemu-and-openqa-testing` skill) |
| G3 | **Base = Ubuntu *desktop* ISO** — inherits full GNOME live session (~6 GB download, heavy squashfs); branding is a `sed` on grub.cfg | build-iso.sh L37, L257–266 | Size budget blown before Gate-OS adds anything; slow CI; sed branding fragile |
| G4 | **No environment switching** — v1 ships only `gateos-manager` + API service; none of the 7 environments exist on the image | chroot-install.sh contents | I3–I7 all unbuilt |
| G5 | **Live-session autostart unverified** — `systemctl enable gateos-api` inside chroot, but Ubuntu live sessions' systemd behavior for custom units is not asserted anywhere | build-iso.sh L184–186 | Manager may never start in live mode; needs a boot test that checks `systemctl status gateos-api` |
| G6 | **No Secure Boot / signing / SBOM** | workflow has checksum only | I9 gate |
| G7 | **pip --break-system-packages into system Python** — no venv, no pinned deps beyond pyproject | chroot-install.sh | Reproducibility/upgrade risk; consider `pip install --require-hashes` or OS packages |
| G8 | **"Live page" web simulator: not in this repo** | `find` for live/sim → nothing; likely lives in another project (Ultra Cube sites) | S9 partially blocked — needs pointer to that repo/branch for the earlier attempt |

## What to keep

- Checksum-verified base ISO + cached download in CI (good reproducibility start).
- QEMU smoke harness shape (bounded timeout, fatal-marker grep) — extend, don't replace.
- `.sha256` sidecar + artifact upload pattern matches release gates.

## Recommendations (feed into I0/I1 ADRs)

1. **Switch base strategy**: either (a) keep repack but use Ubuntu **netboot/mini** or Debian live image for size, or (b) adopt `live-build` (already in CI deps, unused by the script) for a purpose-built image — S4 findings favor live-build + standalone branding package.
2. Replace `sed` branding with a proper `casper`/`boot` branding package (S4: `gateos-branding` KPackage pattern).
3. Add a real boot assertion: QEMU screendump/needles or `expect` on serial for a "reached desktop" marker; add `systemctl is-active gateos-api` check via `-append` debug shell or SSH-less serial console.
4. Add Calamares config skeleton now (S4 module sequence) so I2 isn't a surprise.

## Addendum — "Live page" / UI artifacts search (2026-11-27)

Searched this repo (all branches, deleted files) and sibling repos (`~/ucube/project/{Ultra-AI,Ultra-Core,Ultra-MetaVerse,devzone-web}`). Findings:

- **In-repo UI artifact found:** `docs/design/` — "Gate-OS Concept Shell" (`index.html` + `mockup.css` + `tokens.css` + `tokens.json`, added in `7d06a15`). Static, non-interactive mockup: persistent 7-environment sidebar with status dots, "Back to main desktop", status panels (CPU %, rollback state, AI policy). Token set: warm-paper canvas `#f4f1ea`, ink `#17202a`, red-orange accent `#d9583f`, Fraunces/IBM Plex type, 4/8/14 px radii, 120/220 ms motion, logical properties (RTL-safe), reduced-motion support. **Assessment:** solid *visual-direction* seed but it is a concept page, not the interactive "Live" simulator the program refers to — no window manager, no apps, no menu.json consumption.
- **Not found locally:** any interactive web OS-simulator page. `devzone-web` is a Lovable projects-showcase site; Ultra-AI is the AI platform monorepo; no `live`/`sim` artifacts in Gate-OS history. The earlier unsatisfactory "Live" attempt likely lives outside this machine's cloned repos (deployed page, another repo, or lost work).
- **Action needed from maintainer:** pointer to the Live-page artifact (repo/URL/file) to complete the Class-B study; until then S9 covers the ISO builder only.
- **Positive note:** `docs/design/` tokens are directly reusable as Gate-OS design-token seed and are consistent with S2/S10 findings (restrained palette, clear type scale, motion budget). Recommend adopting `tokens.json` as the token source of truth for the Live page + shell mockups.

## Evidence pointers

- `scripts/build-iso.sh`, `scripts/qemu-boot-test.sh`, `.github/workflows/build-iso.yml`
- Dry-run output captured in session log (2026-11-27)
- Related: `docs/re/findings/s4-calamares-branding.md`, `docs/re/findings/s3-reference-isos.md` (pending)
