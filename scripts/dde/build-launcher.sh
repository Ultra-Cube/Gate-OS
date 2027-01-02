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

# Configure and build dde-launcher, then record ldd output and the D-Bus
# service names the sources reference. Always writes logs to dist/dde/.
# Env: DDE_SRC (default dde-launcher), DDE_DIST (default dist/dde).
set -euo pipefail

SRC="${DDE_SRC:-dde-launcher}"
DIST="${DDE_DIST:-dist/dde}"
BUILD="$SRC/build"
mkdir -p "$DIST"
LOG="$DIST/build.log"

# Ubuntu Noble's DTK package configs expose library variables, not imported targets.
# Absolute: CMake resolves a relative CMAKE_PROJECT_INCLUDE from the source dir.
DTK_COMPAT="$(cd "$DIST" && pwd)/dtk-cmake-compat.cmake"
cat > "$DTK_COMPAT" <<'CMAKE'
find_package(Dtk REQUIRED COMPONENTS Core Gui)

if(NOT TARGET Dtk::Core)
    add_library(Dtk::Core INTERFACE IMPORTED)
    set_property(TARGET Dtk::Core PROPERTY
        INTERFACE_LINK_LIBRARIES "${DtkCore_LIBRARIES}")
    set_property(TARGET Dtk::Core PROPERTY
        INTERFACE_INCLUDE_DIRECTORIES "${DtkCore_INCLUDE_DIRS}")
endif()

if(NOT TARGET Dtk::Gui)
    add_library(Dtk::Gui INTERFACE IMPORTED)
    set_property(TARGET Dtk::Gui PROPERTY
        INTERFACE_LINK_LIBRARIES "${DtkGui_LIBRARIES}")
    set_property(TARGET Dtk::Gui PROPERTY
        INTERFACE_INCLUDE_DIRECTORIES "${DtkGui_INCLUDE_DIRS}")
endif()
CMAKE

# D-Bus names referenced by the sources (service and interface names).
grep -rhoE --include='*.cpp' --include='*.h' --include='*.xml' --include='*.service' \
  '(com|org)\.deepin\.[A-Za-z0-9_]+(\.[A-Za-z0-9_]+)*' "$SRC" 2>/dev/null \
  | sort -u > "$DIST/dbus-services.txt" || true
: > "$DIST/dbus-services-missing.txt"
while IFS= read -r name; do
  [ -n "$name" ] || continue
  if ! grep -rqs -F "$name" /usr/share/dbus-1 /etc/dbus-1 2>/dev/null; then
    echo "$name" >> "$DIST/dbus-services-missing.txt"
  fi
done < "$DIST/dbus-services.txt"

# DTK 5.5 (noble) does not set DTK_XML2CPP, so the D-Bus interface headers
# (e.g. imageeffect_interface.h) were silently not generated. Locate Deepin's
# qdbusxml2cpp-fix (libdtkcore5-bin) and pass it explicitly; fall back to Qt's
# qdbusxml2cpp only if the Deepin tool is absent.
XML2CPP="$(find /usr/lib /usr/libexec /usr/bin -name qdbusxml2cpp-fix -type f 2>/dev/null | head -1 || true)"
if [ -z "$XML2CPP" ]; then
  XML2CPP="$(command -v qdbusxml2cpp || true)"
fi
if [ -z "$XML2CPP" ]; then
  echo "GATEOS-DDE: missing-build-tool qdbusxml2cpp-fix"
  echo "GATEOS-DDE: build failed"
  exit 1
fi
echo "GATEOS-DDE: xml2cpp $XML2CPP"

# The generated interfaces include DBusExtendedAbstractInterface from
# libdframeworkdbus (dde-qt-dbus-factory). Add its include path, and link it at
# the end of the link line so --as-needed keeps it.
DBUS_CFLAGS="$(pkg-config --cflags dframeworkdbus 2>/dev/null || echo -I/usr/include/libdframeworkdbus-2.0)"
DBUS_LIBS="$(pkg-config --libs dframeworkdbus 2>/dev/null || echo -ldframeworkdbus)"
status=0
{
  cmake -S "$SRC" -B "$BUILD" -DCMAKE_BUILD_TYPE=Release \
    "-DCMAKE_PROJECT_INCLUDE=$DTK_COMPAT" "-DDTK_XML2CPP=$XML2CPP" \
    "-DCMAKE_CXX_FLAGS=$DBUS_CFLAGS" "-DCMAKE_CXX_STANDARD_LIBRARIES=$DBUS_LIBS" &&
    cmake --build "$BUILD" --parallel "$(nproc)"
} 2>&1 | tee "$LOG" || status=$?
# With pipefail the pipeline status is the first failing command.
if [ "$status" -ne 0 ]; then
  echo "GATEOS-DDE: build failed"
  exit 1
fi

BIN="$BUILD/dde-launcher"
if [ ! -x "$BIN" ]; then
  echo "GATEOS-DDE: build failed (binary not found at $BIN)"
  exit 1
fi
echo "GATEOS-DDE: build ok"
ldd "$BIN" > "$DIST/ldd.txt" 2>&1 || true
grep 'not found' "$DIST/ldd.txt" | sed 's/^/GATEOS-DDE: ldd /' || true
cp "$BIN" "$DIST/dde-launcher"
