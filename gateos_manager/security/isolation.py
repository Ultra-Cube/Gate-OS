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

"""Security isolation flags and telemetry for container execution.

This module centralizes future hardening. Currently it only emits log/telemetry
when enforcement is requested. Real profiles will be added later.

Environment Variables:
 - GATEOS_SECURITY_ENFORCE=0  -> disable isolation (enforcing is the default)
 - GATEOS_SECURITY_PROFILE    -> name of profile (future use)
 - GATEOS_SECURITY_READONLY=0 -> keep container root fs writable (read-only is the default)
"""
from __future__ import annotations

import os
import re
from typing import Any

from gateos_manager.logging.structured import info, warn
from gateos_manager.security import posture
from gateos_manager.telemetry.emitter import emit

# A Linux capability name, e.g. NET_BIND_SERVICE or CAP_SYS_NICE.
_CAP_RE = re.compile(r'^(CAP_)?[A-Za-z_]{2,32}$')


def isolation_args(spec: dict[str, Any]) -> list[str]:
    """Runtime flags that confine a container, following the security posture.

    Enforcing (the default) attaches, for every container:
      --security-opt no-new-privileges:true   setuid binaries cannot escalate
      --cap-drop ALL                          no Linux capabilities unless asked
      --read-only + tmpfs /tmp                immutable root filesystem
    A manifest relaxes these deliberately, per container: ``capabilities`` adds
    named capabilities back with --cap-add, and ``readOnlyRootfs: false`` keeps a
    writable root. Until now these flags were attached only when
    GATEOS_SECURITY_ENFORCE was exactly '1', which nothing ever set.
    """
    if not posture.enforcing():
        posture.warn_once(
            'container-isolation-off',
            'container isolation is disabled (GATEOS_SECURITY_ENFORCE=0): containers '
            'keep default capabilities and a writable root filesystem.',
        )
        return []
    security = spec.get('security') or {}
    args: list[str] = ['--security-opt', 'no-new-privileges:true', '--cap-drop', 'ALL']
    for cap in spec.get('capAdd') or security.get('capAdd') or []:
        if isinstance(cap, str) and _CAP_RE.match(cap):
            args += ['--cap-add', cap.upper()]
    apparmor = security.get('appArmorProfile') or os.getenv('GATEOS_SECURITY_PROFILE')
    seccomp = security.get('seccompProfile')
    if apparmor:
        args += ['--security-opt', f'apparmor={apparmor}']
    if seccomp:
        args += ['--security-opt', f'seccomp={seccomp}']
    read_only = spec.get('readOnlyRootfs')
    if read_only is None:
        read_only = os.getenv('GATEOS_SECURITY_READONLY', '1') != '0'
    if read_only:
        args += ['--read-only', '--tmpfs', '/tmp:rw,noexec,nosuid,nodev']
    if security.get('isolationLevel') == 'strict' or security.get('networkNamespace') == 'none':
        args += ['--network', 'none']
    return args

def apply_isolation(container_name: str, spec: dict[str, Any], correlation_id: str | None = None) -> None:  # pragma: no cover - trivial
    if not posture.enforcing():
        return
    profile = os.getenv('GATEOS_SECURITY_PROFILE', 'default')
    emit('security.isolation.apply', container=container_name, profile=profile, correlation_id=correlation_id)
    info('security.isolation.apply', container=container_name, profile=profile, correlation_id=correlation_id)
    flags = isolation_args(spec)
    emit('security.isolation.flags', container=container_name, flags=flags, correlation_id=correlation_id)
    if spec.get('privileged'):
        warn('security.isolation.privileged', container=container_name, correlation_id=correlation_id)

    # Phase 13.3 — read-only root + ephemeral overlay for 'security' environments
    if os.getenv('GATEOS_SECURITY_READONLY') == '1' or spec.get('readOnlyRootfs'):
        _apply_readonly_overlay(container_name, correlation_id)


def _apply_readonly_overlay(container_name: str, correlation_id: str | None = None) -> None:  # pragma: no cover - stub
    """Stub: flag container for read-only root + ephemeral tmpfs overlay.

    In a full implementation this writes OCI spec ``root.readonly = true`` and
    adds a ``/tmp`` tmpfs mount so the container can still create ephemeral
    files. Currently emits telemetry and a log entry.
    """
    emit('security.isolation.readonly_overlay', container=container_name,
         correlation_id=correlation_id)
    info('security.isolation.readonly_overlay', container=container_name,
         correlation_id=correlation_id)


def emit_sbom_generated(image: str, sbom_path: str, format: str = "spdx-json", correlation_id: str | None = None) -> None:
    """Emit a ``sbom_generated`` telemetry event after Syft produces an SBOM.

    Call this from the build / packaging pipeline after running Syft or a
    compatible SBOM tool.  The event is recorded in structured logs and
    forwarded to the OTLP endpoint.

    Args:
        image:          Container image reference (e.g. ``ghcr.io/ultra-cube/gate-os:v1.3.0``).
        sbom_path:      Filesystem path to the generated SBOM file.
        format:         SBOM format string (e.g. ``spdx-json``, ``cyclonedx``).
        correlation_id: Optional request correlation ID.
    """
    emit('sbom_generated', image=image, sbom_path=sbom_path, format=format,
         correlation_id=correlation_id)
    info('sbom_generated', image=image, sbom_path=sbom_path, format=format,
         correlation_id=correlation_id)
