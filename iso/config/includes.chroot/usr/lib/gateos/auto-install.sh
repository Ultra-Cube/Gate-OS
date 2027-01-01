#!/usr/bin/env bash
# ╔══════════════════════════════════════════════════════════════════════════╗
# ║                                                                          ║
# ║   ██████╗  █████╗ ████████╗███████╗     ██████╗ ███████╗                 ║
# ║  ██╔════╝ ██╔══██╗╚══██╔══╝██╔════╝    ██╔═══██╗██╔════╝                 ║
# ║  ██║  ███╗███████║   ██║   █████╗      ██║   ██║███████╗                 ║
# ║  ██║   ██║██╔══██║   ██║   ██╔══╝      ██║   ██║╚════██║                 ║
# ║  ╚██████╔╝██║  ██║   ██║   ███████╗    ╚██████╔╝███████║                 ║
# ║   ╚═════╝ ╚═╝  ╚═╝   ╚═╝   ╚══════╝     ╚═════╝ ╚══════╝                 ║
# ║                                                                          ║
# ║ Project   : Gate OS — Modular Operating System                           ║
# ║ Developer : Ultra Cube Tech — ucubetech.com                              ║
# ║ Team      : Ultra Zone Team — ultra-zone.ucubetech.com                   ║
# ║ GitHub Org: github.com/Ultra-Cube                                        ║
# ║ Repository: github.com/Ultra-Cube/Gate-OS                                ║
# ║ Copyright : (c) Ultra Cube Tech — All rights reserved                    ║
# ║ [UCUBETECH-COPYRIGHT]                                                    ║
# ║                                                                          ║
# ╚══════════════════════════════════════════════════════════════════════════╝

# Gate-OS scripted install, for CI only.
#
# Calamares has no unattended mode, so scripts/qemu-install-test.sh cannot
# drive it. This script performs the same steps the Calamares sequence does
# (partition, unpack the squashfs, fstab, bootloader, post-install hook) so CI
# can prove that the installed filesystem boots. It does not exercise the
# Calamares GUI or its module configuration. See docs/INSTALL-TEST.md.
#
# It runs only when the kernel command line contains gateos.autoinstall=1
# (the systemd unit is gated the same way, and this script re-checks).
#
# Progress is reported on the serial console:
#   GATEOS-INSTALL: start | partitioned | unpacked | bootloader | post-install | done
#   GATEOS-INSTALL: failed <stage>: <reason>     (then the machine powers off)
set -eEuo pipefail

SETTINGS=/etc/gateos/auto-install.conf
SERIAL=/dev/ttyS0
TARGET=/target
STAGE=init
MOUNTED=0

say() {
    printf '%s\n' "$1"
    if [ -w "$SERIAL" ]; then
        printf '%s\n' "$1" >>"$SERIAL" 2>/dev/null || true
    fi
}
note() { say "gateos/auto-install: $*"; }
marker() { say "GATEOS-INSTALL: $1"; }

cleanup_mounts() {
    if [ "$MOUNTED" = 1 ]; then
        sync || true
        umount -R "$TARGET" 2>/dev/null || umount -R -l "$TARGET" 2>/dev/null || true
        MOUNTED=0
    fi
}

die() {
    marker "failed ${STAGE}: $*"
    cleanup_mounts
    systemctl --no-block poweroff || poweroff -f || true
    exit 1
}

on_error() {
    die "command failed at line $1 (exit $2)"
}
trap 'on_error $LINENO $?' ERR

# ── 0. Gate: only on explicit request ───────────────────────────────────────
if ! tr ' ' '\n' </proc/cmdline | grep -qx 'gateos.autoinstall=1'; then
    note 'gateos.autoinstall=1 not on the kernel command line; nothing to do'
    exit 0
fi
[ "$(id -u)" = 0 ] || die 'must run as root'

marker start

# ── Settings (whitelisted KEY=VALUE, never sourced) ─────────────────────────
INSTALL_DISK=/dev/vda
REQUIRED_DISK_SERIAL=GATEOSTEST
MAX_DISK_GIB=64
ESP_SIZE=512M
INSTALL_USER=gateos
INSTALL_PASSWORD=
INSTALL_HOSTNAME=gate-os
INSTALL_TIMEZONE=UTC
if [ -f "$SETTINGS" ]; then
    while IFS='=' read -r key value; do
        case "$key" in
            INSTALL_DISK|REQUIRED_DISK_SERIAL|MAX_DISK_GIB|ESP_SIZE|INSTALL_USER|INSTALL_PASSWORD|INSTALL_HOSTNAME|INSTALL_TIMEZONE)
                printf -v "$key" '%s' "$value" ;;
        esac
    done < <(grep -E '^[A-Z_]+=' "$SETTINGS" || true)
else
    note "WARNING: $SETTINGS missing, using built-in defaults"
fi

# Values below end up in commands and file names; reject anything unusual.
[[ "$INSTALL_DISK" =~ ^/dev/[a-z0-9]+$ ]]        || die "unsafe INSTALL_DISK: $INSTALL_DISK"
[[ "$INSTALL_USER" =~ ^[a-z_][a-z0-9_-]{0,31}$ ]] || die "unsafe INSTALL_USER: $INSTALL_USER"
[[ "$INSTALL_HOSTNAME" =~ ^[A-Za-z0-9-]{1,63}$ ]] || die "unsafe INSTALL_HOSTNAME: $INSTALL_HOSTNAME"
[[ "$INSTALL_TIMEZONE" =~ ^[A-Za-z0-9_/+-]+$ ]]   || die "unsafe INSTALL_TIMEZONE: $INSTALL_TIMEZONE"
[[ "$ESP_SIZE" =~ ^[0-9]+[KMG]$ ]]                || die "unsafe ESP_SIZE: $ESP_SIZE"
[[ "$MAX_DISK_GIB" =~ ^[0-9]+$ ]]                 || die "unsafe MAX_DISK_GIB: $MAX_DISK_GIB"

# ── 1. Refuse to touch anything that is not the throwaway QEMU test disk ────
STAGE=guard
DISK="$INSTALL_DISK"
DISK_NAME="${DISK#/dev/}"
SYS="/sys/block/$DISK_NAME"

[ -b "$DISK" ] || die "$DISK is not a block device"
[ -d "$SYS" ]  || die "$SYS does not exist"

case "$(readlink -f "$SYS/device" 2>/dev/null || true)" in
    *virtio*) ;;
    *) die "$DISK is not behind a virtio controller" ;;
esac

actual_serial="$(tr -d '[:space:]' <"$SYS/serial" 2>/dev/null || true)"
[ "$actual_serial" = "$REQUIRED_DISK_SERIAL" ] \
    || die "$DISK serial '${actual_serial}' is not the required test serial '${REQUIRED_DISK_SERIAL}'"

size_bytes=$(( $(cat "$SYS/size") * 512 ))
[ "$size_bytes" -le $(( MAX_DISK_GIB * 1024 * 1024 * 1024 )) ] \
    || die "$DISK is larger than ${MAX_DISK_GIB} GiB"
[ "$size_bytes" -ge $(( 8 * 1024 * 1024 * 1024 )) ] \
    || die "$DISK is smaller than 8 GiB, too small for Gate-OS"

if compgen -G "$SYS/${DISK_NAME}[0-9]*" >/dev/null; then
    die "$DISK already has partitions"
fi
if [ -n "$(wipefs -n "$DISK" 2>/dev/null)" ]; then
    die "$DISK already carries a partition table or filesystem signature"
fi
if grep -q "^${DISK}" /proc/mounts; then
    die "$DISK has something mounted"
fi
note "target disk $DISK: virtio, serial $actual_serial, $(( size_bytes / 1024 / 1024 / 1024 )) GiB, empty"

if [ -d /sys/firmware/efi ]; then FW=uefi; else FW=bios; fi
note "firmware: $FW"

case "$DISK" in
    *[0-9]) P1="${DISK}p1"; P2="${DISK}p2" ;;
    *)      P1="${DISK}1";  P2="${DISK}2" ;;
esac

# ── 2. Partition and format ─────────────────────────────────────────────────
STAGE=partition
sgdisk --zap-all "$DISK" >/dev/null 2>&1 || true
if [ "$FW" = uefi ]; then
    sgdisk -n "1:0:+${ESP_SIZE}" -t 1:ef00 -c 1:EFI "$DISK"
else
    sgdisk -n 1:0:+1M -t 1:ef02 -c 1:bios_boot "$DISK"
fi
sgdisk -n 2:0:0 -t 2:8300 -c 2:gateos-root "$DISK"
partprobe "$DISK" 2>/dev/null || true
udevadm settle --timeout=30 2>/dev/null || true
for _ in $(seq 1 30); do
    [ -b "$P1" ] && [ -b "$P2" ] && break
    sleep 1
done
[ -b "$P1" ] && [ -b "$P2" ] || die "partition nodes $P1 / $P2 did not appear"

if [ "$FW" = uefi ]; then
    mkfs.fat -F 32 -n GATEOS-ESP "$P1" >/dev/null
fi
mkfs.ext4 -F -q -L gateos-root "$P2"

mkdir -p "$TARGET"
mount "$P2" "$TARGET"
MOUNTED=1
if [ "$FW" = uefi ]; then
    mkdir -p "$TARGET/boot/efi"
    mount "$P1" "$TARGET/boot/efi"
fi
marker partitioned

# ── 3. Unpack the live squashfs ─────────────────────────────────────────────
STAGE=unpack
SQUASH=""
for c in /cdrom/casper/filesystem.squashfs \
         /run/live/medium/casper/filesystem.squashfs \
         /isodevice/casper/filesystem.squashfs; do
    if [ -f "$c" ]; then SQUASH="$c"; break; fi
done
[ -n "$SQUASH" ] || die 'filesystem.squashfs not found on the live medium'
note "unpacking $SQUASH"
unsquashfs -f -d "$TARGET" "$SQUASH" >/dev/null
[ -x "$TARGET/usr/local/bin/gateos-post-install" ] \
    || die 'unpacked system has no /usr/local/bin/gateos-post-install'
ls "$TARGET"/boot/vmlinuz-* >/dev/null 2>&1 || die 'unpacked system has no kernel in /boot'
marker unpacked

# ── 4. fstab, identity, user ────────────────────────────────────────────────
STAGE=configure
ROOT_UUID="$(blkid -s UUID -o value "$P2")"
[ -n "$ROOT_UUID" ] || die 'could not read the root filesystem UUID'
{
    printf '# Written by gateos auto-install.sh\n'
    printf 'UUID=%s / ext4 errors=remount-ro 0 1\n' "$ROOT_UUID"
    if [ "$FW" = uefi ]; then
        printf 'UUID=%s /boot/efi vfat umask=0077 0 2\n' "$(blkid -s UUID -o value "$P1")"
    fi
} >"$TARGET/etc/fstab"
printf '%s\n' "$INSTALL_HOSTNAME" >"$TARGET/etc/hostname"
printf '127.0.0.1 localhost\n127.0.1.1 %s\n' "$INSTALL_HOSTNAME" >"$TARGET/etc/hosts"
ln -sf "/usr/share/zoneinfo/$INSTALL_TIMEZONE" "$TARGET/etc/localtime"
# An empty machine-id makes systemd generate a fresh one on first boot.
: >"$TARGET/etc/machine-id"

# Bind mounts the chroot needs. rbind on /sys carries efivars on UEFI.
mount --bind /dev "$TARGET/dev"
mount --bind /dev/pts "$TARGET/dev/pts"
mount -t proc proc "$TARGET/proc"
mount --rbind /sys "$TARGET/sys"
mount --bind /run "$TARGET/run"

# Give the chroot working name resolution (the post-install hook runs apt).
RESOLV_SAVED=0
if [ -e "$TARGET/etc/resolv.conf" ] || [ -L "$TARGET/etc/resolv.conf" ]; then
    mv "$TARGET/etc/resolv.conf" "$TARGET/etc/resolv.conf.gateos-saved"
    RESOLV_SAVED=1
fi
cp -L /etc/resolv.conf "$TARGET/etc/resolv.conf" 2>/dev/null || true
restore_resolv() {
    rm -f "$TARGET/etc/resolv.conf"
    if [ "$RESOLV_SAVED" = 1 ]; then
        mv "$TARGET/etc/resolv.conf.gateos-saved" "$TARGET/etc/resolv.conf"
        RESOLV_SAVED=0
    fi
}

if ! chroot "$TARGET" id "$INSTALL_USER" >/dev/null 2>&1; then
    chroot "$TARGET" useradd -m -s /bin/bash -G sudo "$INSTALL_USER"
fi
if [ -n "$INSTALL_PASSWORD" ]; then
    printf '%s:%s\n' "$INSTALL_USER" "$INSTALL_PASSWORD" | chroot "$TARGET" chpasswd
else
    chroot "$TARGET" passwd -l "$INSTALL_USER" >/dev/null
fi
note "created user $INSTALL_USER"

# ── 5. Bootloader ───────────────────────────────────────────────────────────
STAGE=bootloader
mkdir -p "$TARGET/etc/default/grub.d"
# Keep the serial console on the installed system so the CI log can see the
# boot, and show kernel messages rather than a splash.
cat >"$TARGET/etc/default/grub.d/99-gateos-install.cfg" <<'EOF'
GRUB_CMDLINE_LINUX_DEFAULT="console=tty0 console=ttyS0,115200"
GRUB_TERMINAL="console serial"
GRUB_SERIAL_COMMAND="serial --speed=115200 --unit=0 --word=8 --parity=no --stop=1"
GRUB_TIMEOUT=1
GRUB_TIMEOUT_STYLE=menu
GRUB_RECORDFAIL_TIMEOUT=1
GRUB_DISABLE_OS_PROBER=true
EOF
if [ "$FW" = uefi ]; then
    # --removable writes /EFI/BOOT/BOOTX64.EFI, which a blank OVMF NVRAM finds
    # without any boot entry. --no-nvram: there is nothing useful to register.
    chroot "$TARGET" grub-install --target=x86_64-efi --efi-directory=/boot/efi \
        --bootloader-id=GateOS --removable --no-nvram
else
    chroot "$TARGET" grub-install --target=i386-pc --recheck "$DISK"
fi
chroot "$TARGET" update-grub
[ -s "$TARGET/boot/grub/grub.cfg" ] || die 'grub.cfg is missing or empty'
grep -q "$ROOT_UUID" "$TARGET/boot/grub/grub.cfg" || die 'grub.cfg does not reference the root UUID'
marker bootloader

# ── 6. Post-install hook (the same one Calamares runs) ──────────────────────
STAGE=post-install
chroot "$TARGET" /usr/local/bin/gateos-post-install
marker post-install

# ── 7. Installed-system marker ──────────────────────────────────────────────
# gateos-post-install removes the live boot-marker service, so the installed
# system gets its own. It reports only what the installed system itself
# proves: systemd is up, and gateos-api.service became active.
STAGE=installed-marker
mkdir -p "$TARGET/usr/lib/gateos" "$TARGET/usr/lib/systemd/system"
cat >"$TARGET/usr/lib/gateos/installed-markers.sh" <<'EOF'
#!/bin/sh
# Installed-system boot markers (CI install test only; written by
# /usr/lib/gateos/auto-install.sh, not part of a Calamares install).
set -u
SERIAL="${GATEOS_MARKER_SERIAL:-/dev/ttyS0}"
TIMEOUT="${GATEOS_MARKER_TIMEOUT:-600}"
say() {
    printf '%s\n' "$1"
    if [ -w "$SERIAL" ]; then
        printf '%s\n' "$1" >>"$SERIAL" 2>/dev/null || true
    fi
}
[ -d /run/systemd/system ] || { say 'gateos/installed: systemd is not PID 1'; exit 0; }
say 'GATEOS-BOOT: systemd'
say "gateos/installed: root: $(grep ' / ' /proc/mounts | head -1)"
waited=0
while [ "$waited" -lt "$TIMEOUT" ]; do
    if systemctl is-active --quiet gateos-api.service; then
        say 'GATEOS-BOOT: gateos-api'
        say 'GATEOS-INSTALLED-OK'
        exit 0
    fi
    sleep 2
    waited=$((waited + 2))
done
say "gateos/installed: STALLED waiting for gateos-api.service after ${TIMEOUT}s"
say "gateos/installed: api state: $(systemctl show -p ActiveState -p SubState -p Result --value gateos-api.service 2>/dev/null | tr '\n' ' ')"
exit 0
EOF
chmod 0755 "$TARGET/usr/lib/gateos/installed-markers.sh"
cat >"$TARGET/usr/lib/systemd/system/gateos-installed-marker.service" <<'EOF'
[Unit]
Description=Gate-OS installed-system boot markers (CI install test)
After=gateos-api.service multi-user.target

[Service]
Type=oneshot
ExecStart=/usr/lib/gateos/installed-markers.sh
StandardOutput=journal+console
StandardError=journal+console
TimeoutStartSec=900

[Install]
WantedBy=multi-user.target
EOF
chroot "$TARGET" systemctl enable gateos-installed-marker.service

# ── 8. Finish ───────────────────────────────────────────────────────────────
STAGE=finish
restore_resolv
cleanup_mounts
marker done
systemctl --no-block poweroff || poweroff -f
exit 0
