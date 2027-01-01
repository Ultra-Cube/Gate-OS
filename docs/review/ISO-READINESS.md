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

# Gate-OS ISO Readiness Assessment (I1)

- **Reviewer role:** ISO-PIPELINE reviewer
- **Date of review:** static review at commit `18275e1` (`feat(iso): I1 live-build tree`)
- **Scope:** `iso/**`, `scripts/build-iso.sh`, `scripts/qemu-boot-test.sh`, `Makefile`, `.github/workflows/**`
- **Method:** static reading of the repository plus reading of the exact upstream `live-build` sources that
  Ubuntu 24.04 ships. No build was executed: this machine has no working Linux builder (Docker Desktop
  does not start, `wsl.exe` hangs), so every runtime claim below is derived from the upstream script text
  and is marked as such.
- **Constraint honoured:** no existing file was modified; this document is the only file created.

## 1. Verdict

**The tree cannot build a Gate-OS ISO today, and `lb build` will not even use the committed
configuration.** `iso/auto/config` is committed with mode `100644`; both `lb_build` and `lb_chroot`
gate the auto-config on `[ -x auto/config ]`, so the whole Gate-OS `lb config` call is skipped. On top
of that, nothing in CI or in `make` ever calls `iso/build.sh`: `.github/workflows/build-iso.yml` still
runs the v1 repack script `scripts/build-iso.sh`. The suspected gap is **confirmed**.

The committed `iso/` tree is, however, a serious piece of work: the author clearly reverse-engineered
Ubuntu's `live-build` fork and pre-emptively worked around three of its real defects (`rsvg` vs
`rsvg-convert`, the `gfxboot-theme-ubuntu` extraction, the flat `/usr/lib/syslinux` paths). Most of the
remaining blockers are small, surgical, and verifiable in CI.

## 2. Fact base: which live-build is actually on the runner

Everything downstream depends on this, and it is not the Debian tool most guides describe.

| Fact | Value | Evidence |
| --- | --- | --- |
| Package version in noble | `live-build 3.0~a57-1ubuntu49` | `packages.ubuntu.com/noble/live-build` |
| Hook location | `config/hooks/*.chroot`, `config/hooks/*.binary` | `lb_chroot_hooks`, `lb_binary_hooks` |
| Auto-config gate | `[ -x auto/config ] && [ ! -e .build/config ]` | `lb_build`, `lb_chroot` |
| Binary hook cwd | build root (no `cd binary`) for local hooks | `lb_binary_hooks` |
| ISO mastering tool | `genisoimage` + `isohybrid`, run **inside the chroot** | `lb_binary_iso` |
| EFI support | none; no `lb_binary_grub-efi` script exists | `scripts/build/` listing |
| Kernel staging dir | `binary/casper/` when `LB_INITRAMFS=casper` | `lb_binary_linux-image` |
| `--mode ubuntu` default initramfs | `casper` (not `live-boot`) | `functions/defaults.sh` |
| `--mode ubuntu` default flavour | `generic` → `linux-image-generic` | `functions/defaults.sh` |
| squashfs compression | `-comp xz` is skipped for `ubuntu`/`kubuntu` mode | `lb_binary_rootfs` |
| `filesystem.size` | written for ubuntu mode (casper needs it) | `lb_binary_rootfs` |

Sources read (branch `applied/ubuntu/noble`):
<https://git.launchpad.net/ubuntu/+source/live-build/tree/scripts/build?h=applied/ubuntu/noble>

Two consequences worth stating up front:

1. The hook layout in `iso/config/hooks/` is **correct** for this live-build (Debian's modern
   `config/hooks/normal/` layout would be wrong here). The comment in `iso/build.sh` that refers to
   `config/hooks/normal/0100-gateos-manager.chroot` is stale and should be corrected to avoid a future
   "fix" that breaks the build.
2. `--binary-images iso-hybrid` on this tool produces a **BIOS-only** ISO. The UEFI half of the ADR-0002
   boot chain does not exist yet and cannot be obtained from a live-build option.

## 3. Readiness table

States: `PRESENT-OK` (works as committed), `PRESENT-BROKEN` (exists, will not do its job),
`MISSING` (not in the tree).

| Component | Path | State | One-line reason |
| --- | --- | --- | --- |
| live-build entry script | `iso/build.sh` | PRESENT-BROKEN | never runs `lb config`; relies on a non-exec `auto/config` |
| live-build config | `iso/auto/config` | PRESENT-BROKEN | mode `100644`, so live-build silently ignores it |
| Distribution/mirror settings | `iso/auto/config` | PRESENT-OK | `--mode ubuntu --distribution noble` is right; mirrors unpinned |
| Archive areas | `iso/auto/config` | PRESENT-OK | `main restricted universe multiverse` |
| Binary image type | `iso/auto/config` | PRESENT-OK | `iso-hybrid` is the correct choice for BIOS + isohybrid USB |
| Installer switch (`--debian-installer false`) | `iso/auto/config` | PRESENT-OK | correct for a Calamares plan |
| BIOS bootloader | `iso/config/bootloaders/isolinux/` | PRESENT-BROKEN | `timeout 0` never auto-boots; `menu.cfg` has a stray `0x07` byte |
| UEFI bootloader | — | MISSING | no ESP tree, no `grub.cfg`, no `efi.img`, no xorriso mastering |
| Kernel / initramfs | implicit via live-build | PRESENT-OK | `linux-image-generic` + `casper` are pulled automatically |
| casper medium UUID | — | MISSING | no `.disk/casper-uuid-*` and no `ignore_uuid` in the append line |
| Live user / hostname | `iso/auto/config` | PRESENT-BROKEN | `username=`/`hostname=` are live-config syntax; casper reads `/etc/casper.conf` |
| Autologin | — | MISSING | no `/etc/sddm.conf.d/*.conf` |
| Locale / keyboard | — | MISSING | no `locales`, `language-pack-en`, `console-setup`, `keyboard-configuration` |
| Plasma package set | `config/package-lists/desktop.list.chroot` | PRESENT-BROKEN | usable, but ships `live-boot` (clashes with casper), `ovmf`, no `xwayland`/`xserver-xorg` |
| Gate-OS runtime list | `config/package-lists/gateos.list.chroot` | PRESENT-OK | sane; duplicated by the hook's own `apt-get install` |
| Manager install hook | `config/hooks/0100-gateos-manager.chroot` | PRESENT-BROKEN | online `pip install` from PyPI; purges apt lists mid-build; `gateos` user never created |
| systemd unit delivery | `includes.chroot/usr/share/gateos-units/` | PRESENT-BROKEN | unit lands in a directory systemd never reads unless the hook runs |
| isolinux finalize hook | `config/hooks/0100-isolinux-finalize.binary` | PRESENT-BROKEN | assumes cwd is `binary/`; silently no-ops from the build root |
| syslinux/rsvg compat hook | `config/hooks/0101-syslinux-compat.chroot` | PRESENT-OK | correct and necessary; targets verified against noble packaging |
| isolinux pointer files | `bootloaders/isolinux/{isolinux.bin,vesamenu.c32}` | PRESENT-OK | targets resolve **because** hook 0101 creates the compat symlinks |
| Calamares installer | — | MISSING | no package, no `/etc/calamares/**`, no branding, no launcher, no post-install |
| Environment registry seed | — | MISSING | no `/var/lib/gateos/environments/` or manifest seeding in the image |
| squashfs size control | — | MISSING | ubuntu mode defaults to gzip; ADR-0002's 3.0 GiB budget is unguarded |
| v1 repack builder | `scripts/build-iso.sh` | PRESENT-BROKEN | contradicts ADR-0002; also has real bugs (see §7) |
| QEMU boot test | `scripts/qemu-boot-test.sh` | PRESENT-BROKEN | cannot observe a boot; `-nographic -serial stdio` is an invalid pair |
| ISO workflow | `.github/workflows/build-iso.yml` | PRESENT-BROKEN | builds the wrong artifact with the wrong dependencies |
| Make targets | `Makefile` (`iso`, `qemu-boot`) | PRESENT-BROKEN | `make iso` calls the retired v1 script |
| Determinism / snapshots | — | MISSING | no snapshot pin, no package manifest capture |
| ISO SBOM | — | MISSING | `ci.yml` SBOM covers the Python repo, not the image |
| SHA256SUMS + signature | partial | PRESENT-BROKEN | per-file `.sha256` only; no aggregate `SHA256SUMS`, no GPG/cosign |

## 4. Detailed findings

Severity: **S1** blocks the build, **S2** build succeeds but the ISO does not boot or install,
**S3** quality, size, determinism or maintenance.

### 4.1 `iso/auto/config`

What it does: a single `lb config noauto …` call that fixes mode, suite, architecture, archive areas,
image type, ISO metadata, boot append strings, memtest, checksums and theme.

- **F-01 (S1) `auto/config` is not executable.** `git ls-files -s iso` reports `100644` for
  `iso/auto/config`. `lb_build` only populates the config tree when `[ -x auto/config ]`. With the bit
  unset, `lb build` proceeds with `Read_conffiles config/all config/common …` against files that were
  never generated, falls back to `Set_defaults` (Debian mode, Debian mirrors, `live-boot` initramfs) and
  will fail in `lb bootstrap` or produce a non-Gate-OS image. `iso/build.sh` copies the tree with `cp -a`,
  so the missing bit is preserved into the build dir. Fix: `git update-index --chmod=+x iso/auto/config`
  **and** defensively `chmod +x "$BUILD_DIR/auto/config"` in `iso/build.sh`, **and** call `lb config`
  explicitly before `lb build` so a silent skip can never recur.
- **F-02 (S3) `lb config noauto` drops `"${@}"`.** The convention is `lb config noauto "${@}"`; without
  it, any option passed to `lb config` from the wrapper is discarded.
- **F-03 (S2) the live append string is written in live-config dialect.**
  `--bootappend-live "boot=live components quiet splash username=gateos hostname=gate-os"` assumes
  `live-boot`/`live-config`. In `--mode ubuntu` the initramfs is **casper**, which needs `boot=casper`
  and takes the live account from `/etc/casper.conf` (`USERNAME`, `USERFULLNAME`, `HOST`), not from
  `username=`/`hostname=` on the command line. The value is in practice dead config, because the custom
  isolinux theme ships no `live.cfg.in`, so `lb_binary_syslinux` never substitutes
  `@LB_BOOTAPPEND_LIVE@` anywhere; hook `0100-isolinux-finalize.binary` hardcodes its own append line
  instead. Keep one source of truth: make the hook consume `LB_BOOTAPPEND_LIVE` from `config/binary`.
- **F-04 (S2) no `ignore_uuid` and no `.disk/casper-uuid-*`.** casper matches `/conf/uuid.conf` from the
  initrd against `/cdrom/.disk/casper-uuid-<version>`; live-build 3.0 does not create that file.
  Expected failure: `(initramfs) Unable to find a medium containing a live file system`. Fix: add
  `ignore_uuid` to the append line (cheapest) or copy the UUID out of the initrd into `binary/.disk/`.
- **F-05 (S3) `--memtest memtest86+` is viable but the menu has no memtest entry.** Ubuntu's
  `lb_binary_memtest` was patched for the 7.x layout (`[ -e chroot/boot/memtest86+x64.bin ]`), and noble
  ships exactly that file, so the stage should pass and write `binary/casper/memtest`. Nothing in
  `menu.cfg`/`gateos.cfg` ever offers it, so ADR-0002's "memory-test" third entry is not delivered. If
  the file name ever changes, the stage dies on `cp "chroot/boot/.bin"`; `--memtest none` is the safe
  option until the entry exists.
- **F-06 (S3) mirrors and suites are unpinned.** No `--mirror-bootstrap`, `--mirror-chroot`,
  `--mirror-chroot-security`, `--mirror-binary*`. Defaults resolve to `archive.ubuntu.com`, which is
  correct but non-reproducible, and `--security true` adds a moving `noble-security` pocket. See §9.
- **F-07 (S3) missing options worth setting now:** `--linux-flavours generic` (makes the ADR-0002 kernel
  choice explicit instead of relying on a default), `--apt-indices false` (drops ~40-60 MB of apt lists
  from the squashfs, and removes the need for the hook to delete them — see F-14),
  `--bootappend-failsafe`, `--cache-packages false` (saves ~3-4 GiB of `.deb` cache on the runner).

### 4.2 `iso/build.sh`

What it does: refuses to run as non-root, stages `iso/{auto,config}` into `/tmp/gateos-lb-build`,
injects `gateos_manager` + `pyproject.toml` + `README.md` into
`config/includes.chroot/opt/gateos-src/`, materialises the two isolinux pointer files into real
symlinks, installs `live-build` if absent, runs `lb build`, then moves the ISO to `dist/iso` with a
`.sha256` beside it.

- **F-08 (S1) it never runs `lb config`.** It relies entirely on the auto-config path broken by F-01.
- **F-09 (S3) it installs the wrong helper set.** `apt-get install live-build live-config live-boot`
  installs the two *target* packages on the *host* (useless there) and omits what the build actually
  needs on the host: `debootstrap`, `genisoimage` or `xorriso`, `squashfs-tools`, `syslinux-utils`,
  `isolinux`, `mtools`, `dosfstools`, `cpio`, `rsync`. Note that `lb_binary_iso` and `lb_binary_rootfs`
  install `genisoimage`/`squashfs-tools` *inside the chroot*, so the host list matters less than the
  chroot list — but `debootstrap` and `cpio` are host-side hard requirements.
- **F-10 (S3) the output name is `binary.hybrid.iso`.** `ls -t "${BUILD_DIR}"/*.iso` picks up
  live-build's generic name and the script moves it verbatim, so the artifact is not
  `gate-os-<version>-amd64.iso` and carries no version. The `.sha256` is written with a full path, which
  breaks `sha256sum -c` from another directory; use `(cd "$OUTPUT_DIR" && sha256sum "$name" > SHA256SUMS)`.
- **F-11 (S3) no size gate, no package manifest, no SBOM, no signature.** live-build already writes
  `chroot.packages.live` in the build dir — that file is the natural image manifest and should be copied
  next to the ISO (see §9).
- **F-12 (S2) `MKSQUASHFS_OPTIONS` is never set.** `lb_binary_rootfs` adds `-comp xz` only for non-ubuntu
  modes, so this build will produce a **gzip** squashfs. For a Plasma + LibreOffice + Firefox +
  Thunderbird + VLC chroot the delta between gzip and `xz -Xbcj x86` is roughly 0.5-0.9 GiB and is the
  difference between meeting and missing the 3.0 GiB budget in ADR-0002. Fix:
  `export MKSQUASHFS_OPTIONS="-comp xz -Xbcj x86 -b 1M -no-recovery"` before `lb build` (the variable is
  read from the environment by `lb_binary_rootfs`).

### 4.3 Package lists

- **F-13 (S2) `live-boot` must go.** `config/package-lists/desktop.list.chroot` installs `live-boot`
  while live-build installs `casper` (`lb_chroot_live-packages` + `LB_INITRAMFS=casper`). Two live-boot
  implementations then register initramfs scripts in the same initrd; the boot path becomes
  order-dependent and the image carries a second, unused boot framework.
- **F-14 (S1/S2) genuinely missing packages.** With `--apt-recommends false` on a minimal debootstrap
  base, nothing pulls these in:
  - session: `xwayland`, `xserver-xorg`, `xserver-xorg-video-all`, `plasma-workspace-wayland` is present
    but the X11 fallback promised by ADR-0002 needs the Xorg server itself;
  - locale/keyboard: `locales`, `language-pack-en`, `console-setup`, `keyboard-configuration`, `tzdata`;
  - installer prerequisites (needed inside the squashfs, not on the host): `calamares`,
    `squashfs-tools`, `rsync`, `parted`, `gdisk`, `dosfstools`, `e2fsprogs`, `btrfs-progs`,
    `exfatprogs`, `ntfs-3g`, `cryptsetup`, `lvm2`, `os-prober`;
  - bootloader for the *installed* system: `grub-efi-amd64-signed`, `shim-signed`, `grub-pc`,
    `grub2-common` (the list has only `grub-pc-bin` and `grub-efi-amd64-bin`, which are build-time
    payload packages, not installable bootloaders);
  - build-stage packages that would otherwise be apt-installed mid-build and could fail if the hook has
    just purged the apt lists: `genisoimage`, `memtest86+`.
- **F-15 (S3) packages that should not be in a Plasma ISO.** `ovmf` (host/QEMU firmware, pointless in the
  image), `usb-creator-gtk` (pulls the GTK stack; `usb-creator-kde` exists), `pulseaudio` +
  `pulseaudio-utils` (noble's Plasma stack is PipeWire: use `pipewire`, `pipewire-pulse`,
  `wireplumber`), three overlapping media players (`vlc`, `haruna`, `elisa`), `libreoffice` as a
  metapackage rather than the needed components. `syslinux`, `syslinux-common`, `syslinux-utils`,
  `isolinux`, `librsvg2-bin` are deliberate and correct: pre-installing them stops live-build from
  apt-installing and then purging them per stage. Document that intent in the list header.
- **F-16 (S3) `gateos.list.chroot` duplicates the hook's apt line.** Nine of its packages are installed
  again by `0100-gateos-manager.chroot`. Keep the declarative list; delete the `apt-get install` from
  the hook.

### 4.4 Hooks

#### `config/hooks/0100-gateos-manager.chroot`

What it does: asserts `/opt/gateos-src/pyproject.toml` exists, `apt-get update` + installs the Python/GI
stack, creates `/opt/gateos-venv`, `pip install "/opt/gateos-src[api]"`, installs
`gateos-api.service` into `/etc/systemd/system/` and enables it, installs the `.desktop` file, sets
`/etc/hostname`, then `apt-get clean` and `rm -rf /var/lib/apt/lists/*`.

Ordering is correct: `lb_chroot` runs `lb chroot_includes` **before** `lb chroot_hooks`, so
`/usr/share/gateos-units/*` and `/opt/gateos-src` really do exist when the hook runs. `systemctl enable`
works offline in a chroot. The unit directory concern in the brief is therefore conditional: the hook
*does* copy the unit to `/etc/systemd/system/gateos-api.service`, which systemd reads. The real problem
is that if the hook is ever skipped or fails, the only copy left is
`/usr/share/gateos-units/gateos-api.service`, a path systemd never scans.

- **F-17 (S2) the `gateos` user does not exist.** The unit declares `User=gateos`/`Group=gateos`. On the
  live medium casper creates the live account (name from `/etc/casper.conf`), and on an installed system
  Calamares creates whatever the user typed. Nothing creates a system account named `gateos`. Expected
  symptom: `gateos-api.service: Failed to determine user credentials: No such process` and
  `Failed at step USER spawning …: No such process`. Fix: ship
  `includes.chroot/usr/lib/sysusers.d/gateos.conf` with `u gateos - "Gate-OS service" /var/lib/gateos`,
  or add `DynamicUser=yes` and drop `StateDirectory` ownership assumptions.
- **F-18 (S2/S3) the Python install path is online and unpinned.** `pip install "/opt/gateos-src[api]"`
  downloads `hatchling`, `fastapi`, `uvicorn`, `pydantic`, `PyYAML`, `jsonschema`,
  `python-jose[cryptography]` and their transitive deps from PyPI *at image build time*, with no hashes
  and no constraints file. It works in CI (the chroot has network through `lb_chroot_resolv`) but it is
  the single largest determinism hole in the image and it will silently change the shipped API stack from
  build to build. Fix: on the host, `pip download -r requirements.lock -d iso/vendor/wheelhouse` with
  `--require-hashes`, stage it into `includes.chroot/opt/gateos-wheelhouse`, then
  `pip install --no-index --find-links /opt/gateos-wheelhouse "/opt/gateos-src[api]"`. A `.deb` built by
  `dh-python` is the cleaner long-term answer and removes the venv entirely.
- **F-19 (S3) `rm -rf /var/lib/apt/lists/*` mid-build is risky.** After the chroot stage, the binary
  stage still calls `Check_package`/`Install_package` inside the chroot for `squashfs-tools`,
  `memtest86+` and `genisoimage`, and `Install_package` does **not** run `apt-get update`
  (`functions/packages.sh`). Whether this breaks depends on whether `lb chroot_archives binary install`
  refreshes the lists before `lb binary_rootfs` — verify on the first real run; the symptom would be
  `E: Unable to locate package genisoimage` during the binary stage. Either way the cleanup is pointless,
  because the binary stage re-populates the lists *before* mksquashfs runs, so they end up in the image
  anyway. Use `--apt-indices false` and delete these two lines.
- **F-20 (S3) `printf 'gate-os\n' > /etc/hostname` fights live-build.** `lb_chroot_hostname` manages that
  file and restores it in the deconfigure pass; set the hostname through `/etc/casper.conf` (`HOST=`)
  instead.
- **F-21 (S3) `update-desktop-database` is called on a directory argument** with errors suppressed; it is
  harmless but masks a missing `desktop-file-utils`.

#### `config/hooks/0100-isolinux-finalize.binary`

What it does: copies `*.c32` modules out of the chroot into `isolinux/`, then writes `isolinux/gateos.cfg`
with two labels (`live`, `live-failsafe`) pointing at the real `casper/vmlinuz-<ver>` and
`casper/initrd.img-<ver>`.

- **F-22 (S1) the working directory is wrong.** For *local* hooks, `lb_binary_hooks` executes
  `./"${HOOK}"` from the **build root**; only live-build's own distribution hooks get `cd binary`. The
  hook tests `[ -d "isolinux" ]`, `[ -d "casper" ]` and `../chroot/usr/lib/syslinux/modules/bios`, all of
  which are false from the build root. Both `if` blocks are skipped, the hook exits 0, and no
  `gateos.cfg` is ever written. Because `menu.cfg` does `include gateos.cfg`, the resulting boot menu has
  **zero entries**: isolinux loads `vesamenu.c32`, shows an empty menu and, with `timeout 0`, waits
  forever. Fix: prefix the paths (`binary/isolinux`, `binary/casper`, `chroot/usr/lib/syslinux/...`),
  add `set -eu`, and make the hook `exit 1` when `binary/casper/vmlinuz-*` is absent so the failure is
  loud instead of silent.
- **F-23 (S3) the `.c32` copy list is narrower than vesamenu needs.** `vesamenu.c32` on syslinux 6.x
  needs `ldlinux.c32`, `libcom32.c32`, `libutil.c32` and, for the background, `libpng.c32` plus
  `vesa*.c32` helpers. The glob `lib*.c32 ldlinux.c32 menu.c32` plus the dereferenced `vesamenu.c32`
  from the theme is probably sufficient, but the `|| true` at the end of the `cp` hides a shortfall; the
  classic symptom is `Failed to load COM32 file vesamenu.c32` on a black screen.
- **F-24 (S2) the append line hardcodes `components` and omits `ignore_uuid`.** `components` is a
  live-config keyword that casper ignores; `ignore_uuid` (F-04) is the one that matters. Also add
  `console=tty0 console=ttyS0,115200` on a dedicated `live-serial` label so CI can read kernel output.

#### `config/hooks/0101-syslinux-compat.chroot`

What it does: writes a `/usr/bin/rsvg` shim that forwards to `rsvg-convert`, creates
`/usr/lib/syslinux/isolinux.bin -> /usr/lib/ISOLINUX/isolinux.bin` and
`/usr/lib/syslinux/vesamenu.c32 -> modules/bios/vesamenu.c32`, and fabricates a minimal
`/usr/share/gfxboot-theme-ubuntu/bootlogo.tar.gz`.

This hook is **correct and necessary**, and it is the strongest file in the tree. Verified against the
upstream script text:

- `lb_binary_syslinux` does `Check_package chroot/usr/bin/rsvg librsvg2-bin` and later runs
  `Chroot chroot "rsvg --format png …"`; noble's `librsvg2-bin` only ships `rsvg-convert`, so without the
  shim the binary stage dies on `rsvg: not found`. The wrapper's argument reshuffling matches the call
  signature used by live-build (`--format png --height H --width W IN OUT`).
- The theme is copied with `cp -a` into `chroot/root` and then dereferenced **inside the chroot** with
  `cp -aL`, which is exactly why chroot-side compat symlinks are the right fix.
- For `LB_MODE=ubuntu`, `lb_binary_syslinux` unconditionally runs
  `tar xfz /usr/share/gfxboot-theme-ubuntu/bootlogo.tar.gz` and, at the very end, unconditionally runs
  `cpio -i < ${_TARGET}/bootlogo`. `gfxboot-theme-ubuntu` is not in noble, so without the fake archive the
  build fails twice. Supplying an archive whose single member is named `bootlogo` satisfies both.
- **F-25 (S3)** the hook depends on `cpio` and `tar` being present in the chroot. `cpio` arrives via
  `initramfs-tools`, which arrives via `casper` — a transitive dependency chain worth making explicit by
  adding `cpio` to a package list.

### 4.5 `includes.chroot` and the systemd unit

- **F-26 (S3) `/usr/share/gateos-units/` is a non-standard staging directory** that ships in the final
  image as dead weight, and it is the only copy of the unit if the hook ever fails (F-17 context). Prefer
  `includes.chroot/lib/systemd/system/gateos-api.service` plus
  `includes.chroot/etc/systemd/system/multi-user.target.wants/gateos-api.service` (a relative symlink),
  which enables the service declaratively with no hook at all, and
  `includes.chroot/usr/share/applications/gate-os-manager.desktop` for the launcher.
- **F-27 (S2) the unit's `ExecStartPre` writes into `/var/lib/gateos` under `ProtectSystem=strict`.**
  `StateDirectory=gateos` does create and make `/var/lib/gateos` writable, so the token generation can
  work, but `ExecStartPre=/bin/bash -c 'test -f … || gateos gen-token … > …'` runs as `User=gateos`,
  needs `/bin/bash` (fine) and will also be blocked by `CapabilityBoundingSet=` only if it needed
  privileges (it does not). The ordering risk is `RuntimeDirectory`/`StateDirectory` vs
  `ProtectHome=read-only`: no finding beyond F-17, but this unit has never been exercised on a real
  system, so treat the first boot as the test.
- **F-28 (S3) `Exec=/opt/gateos-venv/bin/gateos-ui` in the `.desktop` file hardcodes the venv.** If F-18
  moves to a `.deb`, both the unit and the desktop entry change path; keep the path in one place
  (`/usr/bin/gateos-ui` via a packaging symlink).
- **F-29 (S3) duplicate sources of truth.** `data/systemd/gateos-api.service` and
  `data/gate-os-manager.desktop` already exist in the repo and are used by the v1 script, while
  `iso/config/includes.chroot/usr/share/gateos-units/` holds a second copy. They will drift.

### 4.6 The isolinux theme and the pointer-file trick

`iso/build.sh` converts `isolinux.bin` and `vesamenu.c32` (each a one-line text file containing an
absolute path) into real symlinks before `lb build`. Target verification against noble packaging:

| Pointer file | Content | Resolves because | Verdict |
| --- | --- | --- | --- |
| `isolinux.bin` | `/usr/lib/syslinux/isolinux.bin` | hook 0101 links it to `/usr/lib/ISOLINUX/isolinux.bin` (`isolinux` pkg) | OK |
| `vesamenu.c32` | `/usr/lib/syslinux/vesamenu.c32` | hook 0101 links it to `modules/bios/vesamenu.c32` (`syslinux-common`) | OK |

So the paths are **not wrong**, but they are only valid *inside the chroot after hook 0101 has run*. Two
cautions:

- **F-30 (S3) the trick only works through `iso/build.sh`.** A bare `lb build` in `iso/` (the obvious
  thing a developer or a naive CI step does) leaves them as 30-byte text files; `cp -aL` then copies the
  text verbatim and isolinux fails with `Boot error` / `Invalid or corrupt kernel image`. Guard it: have
  `auto/config` or a `000-preflight` check fail if the files are not symlinks.
- **F-31 (S3) `iso/.gitattributes` does not do what it says.** It contains `iso/** text eol=lf` but lives
  *inside* `iso/`, so the pattern is evaluated relative to that directory and matches only `iso/iso/**`.
  `git ls-files --eol iso` confirms `attr/` is empty for every file. The blobs happen to be LF today
  (`i/lf`), so Linux CI is safe for now, but a future Windows commit can introduce CRLF and produce
  `/bin/sh^M: bad interpreter`. Fix: move the rule to a root `.gitattributes` as `iso/** text eol=lf`, or
  change the in-directory file to `* text eol=lf`.
- **F-32 (S2) `isolinux.cfg` has `timeout 0`,** which means "wait forever". Nothing auto-boots, so no
  unattended QEMU test can ever observe a kernel. Use `timeout 50` (5 s) and `default live`.
- **F-33 (S3) `menu.cfg` contains a stray `0x07` (BEL) byte** at the end of `menu title Boot menu`
  (offset 50 of 99). That is also why git classifies the file as binary (`i/-text`). It should be
  removed. The file also uses `menu end` without a `menu begin`, which upstream only does inside
  submenu blocks — verify against vesamenu or drop the line.
- **F-34 (S2) no UEFI anything.** There is no `config/includes.binary/EFI/`, no `grub.cfg`, no `efi.img`,
  and `lb_binary_iso` emits a single El Torito BIOS entry. The `--uefi` arm of the QEMU test cannot pass
  today; it will stop at the OVMF shell with `BdsDxe: failed to load Boot0001`.

## 5. Missing pieces for an installable (not just live) ISO

Every path below is relative to `iso/config/` unless stated otherwise. None of these exist today.

1. `package-lists/installer.list.chroot` — `calamares` (noble universe ships
   `calamares 3.3.5-0ubuntu4`), plus `calamares-settings-ubuntu-common` as a **reference only**, plus
   the filesystem/bootloader tools listed in F-14. Do not depend on another distro's settings package in
   the final image.
2. `includes.chroot/etc/calamares/settings.conf` — the module sequence. ADR-0002 §3 maps onto Calamares
   3.3 modules as: `show: welcome, locale, keyboard, partition, users, summary` /
   `exec: partition, mount, unpackfs, machineid, fstab, locale, keyboard, localecfg, luksbootkeyfile,
   luksopenswaphookcfg, initcpiocfg, dracut|initramfs, grubcfg, bootloader, packages, removeuser,
   shellprocess@gateos-post-install, services-systemd, umount` / `show: finished`. Set
   `branding: gateos`, `prompt-install: true`, `dont-chroot: false`, `oem-setup: false`.
3. `includes.chroot/etc/calamares/modules/unpackfs.conf` — source
   `/cdrom/casper/filesystem.squashfs`, destination `/`. This is the file that makes the install
   actually copy the system; it is medium-layout specific and the most common thing to get wrong.
4. `includes.chroot/etc/calamares/modules/partition.conf` — `efiSystemPartition: /EFI/boot`,
   `userSwapChoices: [none, small, suspend]`, `defaultFileSystemType: ext4`,
   `enableLuksAutomatedPartitioning: true`.
5. `includes.chroot/etc/calamares/modules/users.conf` — `defaultGroups` including `sudo`, `adm`,
   `cdrom`, `dip`, `plugdev`, `lpadmin`; `setRootPassword: false`; `doAutologin: false`;
   `userShell: /bin/bash`.
6. `includes.chroot/etc/calamares/modules/bootloader.conf` — `efiBootLoader: grub`,
   `grubInstall: grub-install`, `grubMkconfig: grub-mkconfig`, `grubCfg: /boot/grub/grub.cfg`,
   `efiBootloaderId: gateos`.
7. `includes.chroot/etc/calamares/modules/{locale,keyboard,machineid,fstab,packages,
   services-systemd,removeuser,welcome,finished,summary}.conf` — one small file each; `removeuser.conf`
   must delete the live user (`username: gateos`), and `packages.conf` should use the `apt` backend with
   `try_remove: [calamares, calamares-settings-gateos, casper, live-boot]` so the installed system is not
   left carrying the installer.
8. `includes.chroot/etc/calamares/branding/gateos/branding.desc` plus `logo.png`, `sidebar.png`,
   `welcome.png`, `stylesheet.qss` — ADR-0002 and S4 require a standalone branding package; drive the
   colours from `docs/design/tokens.json` so the installer matches the shell.
9. `includes.chroot/usr/share/applications/gateos-install.desktop` — `Exec=pkexec calamares -d`,
   `Icon=calamares`, `Categories=System;`, `NoDisplay=false`. Calamares ships its own polkit policy
   (`com.github.calamares.calamares.policy`), so no extra rule is needed.
10. `includes.chroot/usr/share/plasma/plasmoids`/panel layout or
    `includes.chroot/etc/xdg/autostart/gateos-install-prompt.desktop` — a desktop icon the live user can
    actually see. A live ISO with an installer nobody can launch fails the I1 gate just as hard.
11. `includes.chroot/usr/libexec/gateos/gateos-post-install` + the matching
    `includes.chroot/etc/calamares/modules/shellprocess@gateos-post-install.conf` — runs in the target
    root: enable `gateos-api.service`, seed the environment registry, create the `gateos` system user
    (F-17), remove casper leftovers, `update-initramfs -u`.
12. `includes.chroot/etc/casper.conf` — `export USERNAME="gateos"`,
    `export USERFULLNAME="Gate-OS Live"`, `export HOST="gate-os"`, `export BUILD_SYSTEM="Ubuntu"`.
    Without this the live account is `ubuntu` and F-03 stands.
13. `includes.chroot/etc/sddm.conf.d/10-gateos-autologin.conf` — `[Autologin]` with `User=gateos`,
    `Session=plasmawayland`, `Relogin=false`. Do not rely on casper's autologin hook recognising SDDM.
14. `includes.chroot/etc/skel/.config/` seeds (`kwinrc`, `plasma-org.kde.plasma.desktop-appletsrc`,
    `kdeglobals`) — the live session's look-and-feel, and the only way the I3 screenshot gate becomes
    reproducible.
15. `includes.chroot/var/lib/gateos/environments/*.yaml` + `registry.json` — the environment registry
    seeding required by ADR-0001 §5, populated from `examples/environments/*.yaml` and validated by
    `scripts/validate-manifests.sh` **before** staging.
16. `includes.binary/.disk/info`, `includes.binary/.disk/release_notes_url`,
    `includes.binary/.disk/casper-uuid-<flavour>` — `lb_binary_disk` writes `.disk/info` in ubuntu mode,
    but the casper UUID file (F-04) and a Gate-OS-worded `info` string are ours to provide.
17. `includes.binary/EFI/boot/{bootx64.efi,grubx64.efi}` + `includes.binary/boot/grub/grub.cfg` +
    a FAT `efi.img` assembled by a new `hooks/0200-efi.binary`, consumed by an xorriso mastering step
    (F-34). Use `shim-signed` as `bootx64.efi` and `grub-efi-amd64-signed` as `grubx64.efi` if Secure
    Boot is a goal; otherwise `grub-efi-amd64-bin`'s `grubx64.efi` alone.

## 6. `Makefile` targets

| Target | What it does | ADR-0002 alignment | Required change |
| --- | --- | --- | --- |
| `iso` | `bash scripts/build-iso.sh --output dist/iso` | contradicts it (v1 repack) | point at `sudo bash iso/build.sh`; keep `iso-v1` as an explicitly deprecated alias |
| `qemu-boot` | `bash scripts/qemu-boot-test.sh "$(ISO)" $(MODE)` | right idea, weak test | keep the interface; rewrite the script (§7) |
| `docs` | `mkdocs build --strict --site-dir site` | n/a | none |
| `check` | `lint validate test` | n/a | add an `iso-lint` target: `shellcheck iso/build.sh iso/config/hooks/*` and an `lb config --dry-run` style preflight |

`ISO ?= $(firstword $(wildcard dist/iso/*.iso))` is a nice touch and keeps working after F-10 is fixed.

## 7. `scripts/build-iso.sh` and `scripts/qemu-boot-test.sh`

### 7.1 `scripts/build-iso.sh` (v1 repack)

What it does: downloads `ubuntu-24.04.1-desktop-amd64.iso` (~6 GiB), verifies it against the official
`SHA256SUMS`, loop-mounts it, copies the tree, `unsquashfs`, chroots in and `pip3 install
--break-system-packages /opt/gateos-src/`, `mksquashfs -comp xz`, rewrites GRUB strings with `sed`,
then re-masters with `xorriso` and writes a `.sha256`.

ADR-0002 §Decision 1 retires this approach, and S9 already documented gaps G1-G8. Beyond the
architectural mismatch, it has concrete defects that matter if anyone keeps using it as a fallback:

- **F-35 (S1) `download_base_iso` only honours `--skip-download` when the file exists**, and
  `verify_base_iso` runs *after* `download_base_iso`, so a cached-but-corrupt ISO is re-downloaded
  rather than verified first — and the workflow's `actions/cache` step restores exactly that file.
- **F-36 (S2) the chroot keeps GNOME.** It inherits Ubuntu's desktop squashfs, which is the opposite of
  ADR-0002 §2; `sed s/Ubuntu/Gate-OS/g` on `grub.cfg` is branding theatre.
- **F-37 (S2) `-e boot/grub/efi.img` assumes Ubuntu's 24.04 layout**, which uses
  `EFI/boot/bootx64.efi` inside an `efi.img` that the desktop ISO no longer places at that path in all
  point releases; `-eltorito-catalog isolinux/boot.cat` likewise assumes an `isolinux/` directory that
  the 24.04 desktop ISO does not ship (it is GRUB-only for BIOS). This re-master very likely produces a
  non-bootable hybrid image.
- **F-38 (S3) `pip3 install --break-system-packages`** into the system Python is exactly what the venv in
  the new hook avoids; and `filesystem.size` is written with `printf $(du …)` (unquoted, format-string
  injection on a leading `-`).
- **F-39 (S3) no cleanup trap**: a failure between `mount` and `umount` leaves a loop mount and bind
  mounts behind, which on a self-hosted runner leaks; on GitHub runners it merely fails the next step.

Recommendation: do not fix it. Move it to `scripts/legacy/build-iso-v1.sh`, add a banner that it is
superseded by ADR-0002, and remove it from `make iso` and from CI.

### 7.2 `scripts/qemu-boot-test.sh` — quality assessment

It is a shallow grep, not a boot proof. Specifics:

- **F-40 (S1) `-nographic` and `-serial stdio` together.** `-nographic` already multiplexes the monitor
  and the first serial port onto stdio; adding an explicit `-serial stdio` makes QEMU exit with
  `cannot use stdio by multiple character devices`. The script then sees a non-zero, non-124 status and
  fails — which is the *correct* outcome for the wrong reason, and it means this test has probably never
  passed against a real ISO. Use `-display none -serial file:"$LOG_PATH" -monitor none -no-reboot`.
- **F-41 (S1) nothing selects a serial console.** Without `console=ttyS0,115200` on the kernel command
  line, the serial log contains SeaBIOS and isolinux output only; the kernel and systemd write to
  `tty0`. No serial assertion about the live session is possible. Needs a dedicated boot entry (F-24) or
  `-kernel`/`-initrd` direct boot.
- **F-42 (S2) exit 124 is treated as success.** Combined with `timeout 0` in `isolinux.cfg` (F-32), the
  test passes on an ISO that boots nothing at all. A boot test must assert a positive marker.
- **F-43 (S2) 90 s with `-accel tcg` is far too short.** GitHub hosted runners have no KVM, so a Plasma
  casper boot runs fully emulated: expect 8-20 minutes to reach a session. `-m 2048` is also tight for a
  casper overlay plus Plasma; use `-m 4096 -smp 4`.
- **F-44 (S2) the UEFI invocation is wrong.** `-bios /usr/share/OVMF/OVMF_CODE_4M.fd` passes a split
  firmware *code* image with no variable store. Use either `-bios /usr/share/ovmf/OVMF.fd`, or the
  correct split form: two `-drive if=pflash,format=raw` entries, the second a writable **copy** of
  `OVMF_VARS_4M.fd`.
- **F-45 (S3) no screenshot and no QMP.** ADR-0002 §Consequences asks for screenshot needles. Add
  `-qmp unix:$DIR/qmp.sock,server,nowait` and issue `screendump` at fixed intervals, then compare against
  a needle with ImageMagick `compare -metric AE` or a small Python SSIM check.
- **F-46 (S3) the fatal-marker grep is both over- and under-broad.** `-i "fatal"` matches benign
  firmware chatter; nothing matches the real failure strings
  `Unable to find a medium containing a live file system`, `Kernel panic - not syncing: VFS`,
  `Failed to load COM32 file`, `BdsDxe: failed to load Boot0001`.

Target design for the rewrite: boot the `live-serial` entry, stream serial to a file, assert the ordered
appearance of `casper` mounting the squashfs, `systemd[1]: Reached target graphical.target`, a
Gate-OS-specific marker printed to `/dev/console` by a tiny `gateos-ci-marker.service`, and
`gateos-api.service: Succeeded|Started`, each with its own deadline; take a screendump at the end;
fail on any of the four failure strings above; return distinct exit codes per stage so the CI log names
the failing stage.

## 8. GitHub Actions review

### 8.1 `build-iso.yml`

| Aspect | Current | Assessment |
| --- | --- | --- |
| Triggers | push `main`, push `feat/phase6-security-hardening`, tags `v*.*.*`, dispatch | the stale feature branch should go; a 3 GiB artifact on every `main` push is wasteful |
| Runner | `ubuntu-24.04` | correct, and required (noble host for a noble chroot) |
| Timeout | 90 min | too low once live-build + two TCG boots are real; use 180 |
| Deps | `squashfs-tools xorriso grub-efi-amd64-bin grub-pc-bin mtools debootstrap isolinux syslinux-utils wget qemu-system-x86 ovmf` | missing `live-build`, `genisoimage`, `cpio`, `syslinux-common`, `dosfstools`, `rsync`; `wget` only serves the v1 script |
| Cache | `actions/cache` on a 6 GiB `/tmp/ubuntu-base-24.04.iso` | near the 10 GB per-repo cache ceiling and pointless under live-build; delete |
| Build step | `sudo -E bash scripts/build-iso.sh` | **the gap**: `iso/build.sh` is never invoked |
| Root | `sudo -E` | correct; `lb build` needs real root (debootstrap, mknod, mount) |
| Checksum | `sha256sum -c dist/iso/*.iso.sha256` | works only because the v1 script writes absolute paths |
| QEMU | BIOS then UEFI, sequential | should be a `matrix: [bios, uefi]` so one firmware failure does not mask the other |
| Artifacts | ISO + `.sha256`, 30 days | drop retention to 7 days for branch builds; attach to the Release for tags |
| Signing | none | no `SHA256SUMS`, no detached signature; see §9 |
| Release | `softprops/action-gh-release@v2` | pin to a commit SHA; tag refs are mutable |

**Can the ISO job succeed today?** Only in the sense that the v1 repack path might produce a file. It
would be a GNOME Ubuntu ISO with `gateos-manager` pip-installed, almost certainly not bootable after the
xorriso re-master (F-37), and the QEMU step would fail on F-40 before proving anything.

Concrete changes, in the order they belong in the job:

1. Add a `free space` step before anything else: `df -h /` and `/mnt`, then
   `sudo rm -rf /usr/share/dotnet /usr/local/lib/android /opt/ghc /usr/local/.ghcup` (frees ~25 GB), and
   set `BUILD_DIR=/mnt/gateos-lb-build` so the build lands on the large ephemeral disk.
   Space arithmetic for this package set: `.deb` cache ~3.5 GiB (removable via `--cache-packages false`),
   chroot ~9-10 GiB, `binary/` ~3.2 GiB, ISO ~3.2 GiB built *inside the chroot* by `lb_binary_iso` before
   being moved out. Peak is therefore ~16-20 GiB. `lb_binary_chroot` takes the `cache/bootstrap` branch
   (`mv chroot chroot.tmp` + copy of the small bootstrap cache), so the 9 GiB tree is **moved**, not
   duplicated — otherwise peak would be ~28 GiB and hopeless. Instrument `df -h` after each stage for the
   first few runs.
2. `sudo apt-get install -y --no-install-recommends live-build debootstrap genisoimage xorriso
   squashfs-tools isolinux syslinux-common syslinux-utils mtools dosfstools cpio rsync
   qemu-system-x86 ovmf`.
3. `sudo -E BUILD_DIR=/mnt/gateos-lb-build MKSQUASHFS_OPTIONS='-comp xz -Xbcj x86 -b 1M'
   bash iso/build.sh --output dist/iso --version "$GATEOS_VERSION"`.
4. A size gate step: fail if `binary/casper/filesystem.squashfs` exceeds `3221225472` bytes, and write the
   measured size plus the top-20 packages by installed size into `$GITHUB_STEP_SUMMARY`.
5. Upload `chroot.packages.live`, `binary/casper/filesystem.manifest`, the live-build log and
   `df` output as a `gate-os-iso-evidence` artifact even on failure (`if: always()`).
6. Replace the two QEMU steps with `strategy: matrix: firmware: [bios, uefi]` in a **separate job** that
   downloads the ISO artifact, so a boot-test failure does not force a 40-minute rebuild.
7. Keep `dry_run`; make it call `iso/build.sh --dry-run`, which already prints the staged file list — a
   useful, cheap PR-time check that costs no disk.

### 8.2 Other workflows

| Workflow | Relevance to the ISO | Needed change |
| --- | --- | --- |
| `ci.yml` | lints and tests the Python package; `markdownlint-cli2 "**/*.md"` lints this report | add `shellcheck` for `iso/**` and a `yamllint`-style gate on `iso/config/package-lists/*` |
| `ci.yml` (`sbom-and-scan`) | Syft/Grype over the **repo**, not the image | add an image-level SBOM in the ISO job (§9) |
| `dev-check.yml` | pushes a coverage badge back to `main` | unrelated; note it needs `contents: write` and can race the ISO job |
| `docs-and-design.yml` | `mkdocs build --strict` plus Playwright design shots | this file is not in `mkdocs.yml` `nav`, which is fine (unlisted pages are informational, like `docs/decisions/**`) |
| `publish.yml` | PyPI on tags | should not run before the ISO job on the same tag; consider `needs:` or a release gate |
| `release-preflight.yml` | version/CHANGELOG checks | `$PY_VERSION` is used in the CHANGELOG step but defined in a different step's shell, so it is empty there: the grep silently passes. Add the ISO checksum/signature presence to this preflight |

Nothing in any workflow currently references `iso/`, so no ISO change is validated on PRs today.

## 9. Determinism and supply chain

| Control | State | Concrete action |
| --- | --- | --- |
| Suite pinning | `noble` only | add `--mirror-bootstrap`, `--mirror-chroot`, `--mirror-binary` pointing at `https://snapshot.ubuntu.com/ubuntu/<YYYYMMDDTHHMMSSZ>` and record the stamp in `iso/SNAPSHOT` |
| Security pocket | `--security true` (moving) | pin the same snapshot stamp, or accept drift and record it |
| Package manifest | not captured | copy live-build's `chroot.packages.live` and `binary/casper/filesystem.manifest` next to the ISO; diff them between builds as the determinism test |
| Python deps | unpinned PyPI at build time (F-18) | `requirements.lock` with hashes + vendored wheelhouse + `pip install --no-index` |
| Input verification | none in `iso/build.sh` | apt already verifies via `ubuntu-keyring`; add explicit SHA-256 checks for any hand-fetched blob (there are none today — keep it that way) |
| ISO SBOM | missing | `syft dir:/mnt/gateos-lb-build/chroot -o spdx-json > dist/iso/gate-os-<ver>.spdx.json` before the chroot is consumed, plus `grype` with `--fail-on critical` |
| Checksums | per-file `.sha256` with absolute paths | emit `dist/iso/SHA256SUMS` covering ISO + SBOM + manifest, generated from inside the directory |
| Signature | none | `gpg --batch --armor --detach-sign --local-user "$GATEOS_SIGNING_KEY_ID" dist/iso/SHA256SUMS` |
| Key custody | n/a | **human-only step.** Generating the release key, storing it in `secrets.GATEOS_SIGNING_KEY` + `secrets.GATEOS_SIGNING_PASSPHRASE`, and publishing the public key must be done by a maintainer; an agent must not create or handle the private key. A keyless alternative that needs no secret is `cosign sign-blob` with `permissions: id-token: write` |
| Reproducibility ceiling | not achievable yet | `genisoimage`/`mksquashfs` timestamps and the `splash.svg` date substitution in `lb_binary_syslinux` make byte-identical ISOs impossible; target *manifest* reproducibility, not byte reproducibility, and say so in the ADR |

## 10. Risk register: the ten most likely first-CI failures

| # | Risk | Log symptom you would see | Fix |
| --- | --- | --- | --- |
| R1 | `auto/config` not executable (F-01) | no `Automatically populating config tree.` line; later `E: Unknown distribution` or a Debian mirror 404 | `chmod +x`, run `lb config` explicitly |
| R2 | Workflow still runs v1 script (confirmed) | `Gate-OS ISO Builder v0.0.6` banner and a 6 GiB download | call `iso/build.sh` |
| R3 | Binary hook no-ops (F-22) | `P: Begin executing hooks...` then no `gateos.cfg`; QEMU shows an empty menu | prefix paths with `binary/`, add `set -eu` |
| R4 | Runner out of disk | `write error: No space left on device` during `mksquashfs` or `genisoimage` | build on `/mnt`, free preinstalled SDKs, `--cache-packages false` |
| R5 | casper cannot find the medium (F-04) | `(initramfs) Unable to find a medium containing a live file system` | add `ignore_uuid` / ship `.disk/casper-uuid-*` |
| R6 | QEMU argument conflict (F-40) | `cannot use stdio by multiple character devices` | `-display none -serial file:… -monitor none` |
| R7 | Boot test proves nothing (F-32/F-42) | job green, serial log contains only SeaBIOS lines | `timeout 50`, positive serial markers, fail on 124 |
| R8 | Size budget blown (F-12) | squashfs ~3.4-3.8 GiB in the step summary | `MKSQUASHFS_OPTIONS='-comp xz -Xbcj x86'`, trim F-15 packages |
| R9 | `gateos-api.service` dead on first boot (F-17) | `Failed to determine user credentials: No such process` | ship `sysusers.d` or use `DynamicUser` |
| R10 | UEFI leg cannot pass (F-34/F-44) | `BdsDxe: failed to load Boot0001 … Not Found`, OVMF shell prompt | build the ESP tree and master with xorriso; fix the OVMF invocation |

Honourable mentions: `pip install` reaching PyPI fails behind a transient 503 and kills a 40-minute
build (F-18); `apt-get install genisoimage` fails in the binary stage if the apt lists were purged and
not refreshed (F-19); `vesamenu.c32` missing a COM32 dependency shows `Failed to load COM32 file`
(F-23); a Windows-side commit introducing CRLF yields `/bin/sh^M: bad interpreter` (F-31).

## 11. Ordered task list to first booting ISO

Each task names the exact files, an acceptance criterion, and where it can be verified. "CI" means a
GitHub Actions run can prove it; "hardware" means real metal is required.

1. **Make the live-build config actually load.**
   Edit: `iso/auto/config` (git mode → `100755`), `iso/build.sh` (add `chmod +x "$BUILD_DIR/auto/config"`,
   add an explicit `lb config` before `lb build`, fix the stale `config/hooks/normal/` comment, add
   `lb config noauto "${@}"`).
   Acceptance: the build log contains `P: Begin config…`, and
   `grep LB_DISTRIBUTION $BUILD_DIR/config/bootstrap` prints `noble` while
   `grep LB_MODE $BUILD_DIR/config/common` prints `ubuntu`.
   Verify: CI (a `--dry-run` + `lb config`-only job, ~2 minutes, no disk pressure).
2. **Fix the binary hook so the boot menu exists.**
   Edit: `iso/config/hooks/0100-isolinux-finalize.binary` — paths become `binary/isolinux`,
   `binary/casper`, `chroot/usr/lib/syslinux/modules/bios`; add `set -eu`; `exit 1` if
   `binary/casper/vmlinuz-*` is missing; append `ignore_uuid`; add a third label `live-serial` carrying
   `console=tty0 console=ttyS0,115200`.
   Acceptance: `binary/isolinux/gateos.cfg` exists and names the real kernel version; the build fails
   loudly if it cannot.
   Verify: CI.
3. **Make the menu auto-boot and clean the theme.**
   Edit: `iso/config/bootloaders/isolinux/isolinux.cfg` (`timeout 50`, `default live`),
   `iso/config/bootloaders/isolinux/menu.cfg` (remove the `0x07` byte, resolve the `menu end`),
   add a preflight that fails when `isolinux.bin`/`vesamenu.c32` are not symlinks.
   Acceptance: QEMU reaches a kernel without any keystroke; serial log shows `Linux version 6.8`.
   Verify: CI.
4. **Give the live session its identity.**
   Create: `iso/config/includes.chroot/etc/casper.conf`,
   `iso/config/includes.chroot/etc/sddm.conf.d/10-gateos-autologin.conf`;
   create `iso/config/package-lists/base.list.chroot` with `locales`, `language-pack-en`,
   `console-setup`, `keyboard-configuration`, `tzdata`, `xwayland`, `xserver-xorg`,
   `xserver-xorg-video-all`, `cpio`, `desktop-file-utils`; edit
   `iso/config/package-lists/desktop.list.chroot` to drop `live-boot`, `ovmf`, `usb-creator-gtk` and to
   swap PulseAudio for PipeWire.
   Acceptance: live boot logs in as `gateos` into a Plasma Wayland session without a password prompt.
   Verify: CI for the serial/journal evidence; hardware for GPU-dependent session start.
5. **Rewrite the boot proof.**
   Edit: `scripts/qemu-boot-test.sh` per §7.2 (`-display none -serial file: -monitor none -no-reboot
   -m 4096 -smp 4`, QMP screendump, ordered positive markers, per-stage exit codes, `QEMU_BOOT_TIMEOUT`
   default 900, correct OVMF handling); create
   `iso/config/includes.chroot/lib/systemd/system/gateos-ci-marker.service` (one `echo` to
   `/dev/console` after `graphical.target`) and its `multi-user.target.wants` symlink.
   Acceptance: the script exits non-zero on a deliberately broken ISO and zero on a good one, with a
   `dist/qemu-boot/*.serial.log` containing the marker and a PNG screendump.
   Verify: CI.
6. **Wire CI to the live-build tree.**
   Edit: `.github/workflows/build-iso.yml` per §8.1 (disk-freeing step, corrected apt list, call
   `iso/build.sh`, drop the base-ISO cache, timeout 180, evidence artifacts, separate matrix boot-test
   job); edit `Makefile` (`iso` target → `iso/build.sh`).
   Acceptance: a `workflow_dispatch` run produces `gate-os-<version>-amd64.iso` plus
   `SHA256SUMS`, `chroot.packages.live` and the boot evidence as artifacts.
   Verify: CI. This is the first task whose green run means "we have an ISO".
7. **Harden the Gate-OS payload and its service.**
   Edit: `iso/config/hooks/0100-gateos-manager.chroot` (drop the duplicate `apt-get install`, drop the
   apt-list purge and the `/etc/hostname` write, install from a vendored wheelhouse with
   `--no-index --find-links`); create `iso/requirements.lock`,
   `iso/config/includes.chroot/usr/lib/sysusers.d/gateos.conf`,
   `iso/config/includes.chroot/lib/systemd/system/gateos-api.service` plus its
   `multi-user.target.wants` symlink, and
   `iso/config/includes.chroot/usr/share/applications/gate-os-manager.desktop`; add
   `--apt-indices false` in `iso/auto/config`; retire
   `iso/config/includes.chroot/usr/share/gateos-units/`.
   Acceptance: in the live session `systemctl is-active gateos-api` is `active` and
   `curl -s 127.0.0.1:8088/health` answers; no network access occurs during the chroot hook.
   Verify: CI (serial assertions).
8. **Hold the size budget.**
   Edit: `iso/build.sh` (export `MKSQUASHFS_OPTIONS`), `.github/workflows/build-iso.yml` (fail above
   3.0 GiB, publish the measurement and the top-20 packages to the step summary).
   Acceptance: `binary/casper/filesystem.squashfs` ≤ 3221225472 bytes, recorded in the run summary.
   Verify: CI.
9. **Add the UEFI half of the boot chain.**
   Create: `iso/config/hooks/0200-efi.binary` (assemble `binary/EFI/boot/{bootx64.efi,grubx64.efi}`,
   `binary/boot/grub/grub.cfg`, and a FAT `binary/boot/grub/efi.img` via `mtools`), add
   `grub-efi-amd64-signed`, `shim-signed`, `grub-efi-amd64-bin` to a package list, and replace the final
   mastering in `iso/build.sh` with an explicit `xorriso -as mkisofs` carrying both El Torito entries
   plus `-isohybrid-mbr`/`-isohybrid-gpt-basdat`.
   Acceptance: the same ISO boots under both SeaBIOS and OVMF in the matrix job.
   Verify: CI for OVMF; hardware for one real UEFI machine with Secure Boot on and off.
10. **Make it installable (Calamares).**
    Create: everything in §5 items 1-11 and 14-15.
    Acceptance: the live session launches the installer from a visible icon; an automated QEMU run
    installs to a 20 GiB virtual disk, reboots from that disk, reaches Plasma as the created user, and
    `gateos-api.service` is active on the installed system.
    Verify: CI (long-running job, 60-90 minutes under TCG); hardware for real-disk partitioning,
    NVMe and dual-boot cases.
11. **Lock determinism and sign the release.**
    Edit: `iso/auto/config` (snapshot mirrors), `iso/build.sh` (emit `SHA256SUMS`, SBOM, manifest),
    `.github/workflows/build-iso.yml` (SBOM step, signing step, release attachment, action pinning by
    SHA); create `iso/SNAPSHOT`.
    Acceptance: two builds against the same snapshot stamp produce identical `chroot.packages.live`;
    `gpg --verify SHA256SUMS.asc` (or `cosign verify-blob`) succeeds for a published artifact.
    Verify: CI for the manifest diff and SBOM; **human-only** for key creation and secret provisioning.
12. **Retire the v1 builder.**
    Move `scripts/build-iso.sh` to `scripts/legacy/build-iso-v1.sh` with a deprecation banner; remove its
    last references from `Makefile` and the workflow; update `docs/re/findings/s9-gateos-v1-builder.md`
    and ADR-0002's status to Accepted once task 6 has gone green.
    Acceptance: `grep -r "scripts/build-iso.sh"` matches only documentation.
    Verify: CI.
