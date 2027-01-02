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

# Install the dde-launcher build dependencies on Ubuntu 24.04 (noble).
# Prints "GATEOS-DDE: missing-build-dep <name>" for each package apt cannot
# find, keeps going, and exits 1 at the end if any were missing.
# Env overrides (used by tests): GATEOS_APT_GET, GATEOS_APT_CACHE, GATEOS_SUDO.
set -euo pipefail

APT_GET="${GATEOS_APT_GET:-apt-get}"
APT_CACHE="${GATEOS_APT_CACHE:-apt-cache}"
if [ -n "${GATEOS_SUDO+x}" ]; then
  SUDO="${GATEOS_SUDO}"
elif [ "$(id -u)" -ne 0 ] && command -v sudo >/dev/null 2>&1; then
  SUDO="sudo"
else
  SUDO=""
fi

# Toolchain plus debian/control Build-Depends of linuxdeepin/dde-launcher.
# libdtkcommon-dev provides the DtkTools CMake package used by CMakeLists.txt.
PACKAGES=(
  build-essential
  git
  ca-certificates
  pkg-config
  cmake
  qtbase5-dev
  qtbase5-private-dev
  qttools5-dev-tools
  libqt5svg5-dev
  libqt5x11extras5-dev
  libxcb-ewmh-dev
  libdtkcommon-dev
  libdtkwidget-dev
  libdtkcore5-bin
  # DBusExtendedAbstractInterface, used by the generated D-Bus interfaces
  libdframeworkdbus-dev
  libdtkcore-dev
  libdtkgui-dev
  libgsettings-qt-dev
  libgtest-dev
  libgmock-dev
  libglib2.0-dev
)

export DEBIAN_FRONTEND=noninteractive
$SUDO $APT_GET update || echo "GATEOS-DDE: apt-get update failed" >&2

available=()
missing=()
for pkg in "${PACKAGES[@]}"; do
  if $APT_CACHE show "$pkg" >/dev/null 2>&1; then
    available+=("$pkg")
  else
    echo "GATEOS-DDE: missing-build-dep $pkg"
    missing+=("$pkg")
  fi
done

if [ "${#available[@]}" -gt 0 ]; then
  $SUDO $APT_GET install -y --no-install-recommends "${available[@]}"
fi

if [ "${#missing[@]}" -gt 0 ]; then
  echo "GATEOS-DDE: ${#missing[@]} build dependencies missing"
  exit 1
fi
echo "GATEOS-DDE: build deps ok"
