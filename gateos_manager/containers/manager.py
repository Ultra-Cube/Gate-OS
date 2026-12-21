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

"""Lightweight container orchestration abstraction.

This *minimal* implementation supports two modes:

1. Dry-run (default in tests) — no real runtime interaction, maintains in-memory state.
2. Runtime mode — attempts to invoke a container runtime (`podman` then fallback to `docker`).

Environment Variables:
 - GATEOS_CONTAINER_DRY_RUN=1  -> force dry-run (never execute subprocess)
 - GATEOS_CONTAINER_RUNTIME    -> explicit runtime binary name
 - GATEOS_SECURITY_ENFORCE=1   -> trigger isolation hooks (seccomp/AppArmor stubs)

Manifest Contract (subset expected):
{
  "name": "dev",  # optional, used to prefix container names
  "containers": [
     {
       "name": "redis",
       "image": "redis:7",
       "ports": ["6379:6379"],
       "env": {"FOO": "bar"},
       "mounts": [{"source": "/host/path", "target": "/ctr/path", "readOnly": false}]
     }
  ],
  "mounts": [   # top-level mounts applied to every container
     {"source": "/home/user/work", "target": "/workspace", "readOnly": false}
  ]
}

All operations are best-effort; failures emit telemetry/logs but do not raise unless critical.

Timeouts:
 - Container start: 30 s (GATEOS_CONTAINER_START_TIMEOUT env var overrides)
 - Container stop:  15 s (GATEOS_CONTAINER_STOP_TIMEOUT  env var overrides)
"""
from __future__ import annotations

import os
import re
import shlex
import shutil
import subprocess
from typing import Any

from gateos_manager.logging.structured import error, info, warn
from gateos_manager.security.isolation import apply_isolation, isolation_args
from gateos_manager.telemetry.emitter import emit

_START_TIMEOUT = int(os.getenv('GATEOS_CONTAINER_START_TIMEOUT', '30'))
_STOP_TIMEOUT = int(os.getenv('GATEOS_CONTAINER_STOP_TIMEOUT', '15'))


class ContainerManager:
    def __init__(self, dry_run: bool | None = None, runtime: str | None = None) -> None:
        self._dry_run = (
            dry_run if dry_run is not None else os.getenv('GATEOS_CONTAINER_DRY_RUN') == '1'
        )
        self._runtime = (
            runtime or os.getenv('GATEOS_CONTAINER_RUNTIME') or self._detect_runtime()
        )
        self._state: dict[str, str] = {}

    # ------------------------- public API ------------------------- #
    def start(self, manifest: dict[str, Any], correlation_id: str | None = None) -> list[str]:
        containers = manifest.get('containers') or []
        started: list[str] = []
        top_mounts: list[dict] = manifest.get('mounts') or []
        for spec in containers:
            cname = self._container_name(manifest, spec)
            if self._state.get(cname) == 'running':
                continue
            if self._start_single(cname, spec, manifest_name=manifest.get('name') or 'env',
                                  top_mounts=top_mounts, correlation_id=correlation_id):
                started.append(cname)
        return started

    def stop(self, manifest: dict[str, Any], correlation_id: str | None = None) -> list[str]:
        containers = manifest.get('containers') or []
        stopped: list[str] = []
        for spec in containers:
            cname = self._container_name(manifest, spec)
            if self._state.get(cname) != 'running':
                continue
            if self._stop_single(cname, correlation_id=correlation_id):
                stopped.append(cname)
        return stopped

    def status(self, manifest: dict[str, Any]) -> dict[str, str]:
        containers = manifest.get('containers') or []
        return {self._container_name(manifest, c): self._state.get(self._container_name(manifest, c), 'unknown') for c in containers}

    # ------------------------- internals ------------------------- #
    def _detect_runtime(self) -> str:
        """Detect an available container runtime.

        Preference order: podman, docker. If neither is found, switch to dry-run
        mode and return 'none'.
        """
        for candidate in ('podman', 'docker'):
            if shutil.which(candidate):
                return candidate
        # Neither runtime found: enable dry-run fallback
        self._dry_run = True
        warn('container.runtime.missing', detail='podman/docker not found; switching to dry-run')
        return 'none'

    def _container_name(self, manifest: dict[str, Any], spec: dict[str, Any]) -> str:
        prefix = manifest.get('name') or 'env'
        return f'gateos_{prefix}_{spec.get("name", spec.get("image", "ctr"))}'

    def _start_single(
        self,
        cname: str,
        spec: dict[str, Any],
        *,
        manifest_name: str = 'env',
        top_mounts: list[dict] | None = None,
        correlation_id: str | None = None,
    ) -> bool:
        image = spec.get('image')
        if not image:
            warn('container.skip.no_image', container=cname, correlation_id=correlation_id)
            return False
        emit('container.start.attempt', container=cname, image=image, correlation_id=correlation_id)
        info('container.start.attempt', container=cname, image=image, runtime=self._runtime, dry_run=self._dry_run, correlation_id=correlation_id)
        if self._dry_run:
            self._state[cname] = 'running'
            apply_isolation(cname, spec, correlation_id=correlation_id)
            emit('container.start', container=cname, status='running', dry_run=True, correlation_id=correlation_id)
            return True
        try:
            cmd = [self._runtime, 'run', '-d', '--name', cname,
                   '--label', f'gateos.env={manifest_name}',
                   '--label', 'gateos.managed=true']
            for k, v in (spec.get('env') or {}).items():
                cmd += ['-e', f'{k}={v}']
            for p in spec.get('ports', []):
                cmd += ['-p', p]
            cmd += isolation_args(spec)
            cmd += resource_args(spec, container=cname, correlation_id=correlation_id)
            # top-level mounts applied to every container
            for m in (top_mounts or []):
                flag = f"{m['source']}:{m['target']}"
                if m.get('readOnly'):
                    flag += ':ro'
                cmd += ['-v', flag]
            # per-container mounts override / extend
            for m in (spec.get('mounts') or []):
                flag = f"{m['source']}:{m['target']}"
                if m.get('readOnly'):
                    flag += ':ro'
                cmd += ['-v', flag]
            # isolation stubs (future: seccomp/AppArmor flags)
            apply_isolation(cname, spec, correlation_id=correlation_id)
            cmd.append(image)
            if spec.get('command'):
                cmd += shlex.split(spec['command'])
            result = subprocess.run(
                cmd, check=False,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
                timeout=_START_TIMEOUT,
            )
            if result.returncode != 0:
                stderr_out = result.stderr.decode(errors='replace').strip()
                error('container.start.runtime_error', container=cname,
                      returncode=result.returncode, stderr=stderr_out,
                      correlation_id=correlation_id)
                emit('container.start', container=cname, status='error',
                     returncode=result.returncode, correlation_id=correlation_id)
                return False
            self._state[cname] = 'running'
            emit('container.start', container=cname, status='running', correlation_id=correlation_id)
            return True
        except subprocess.TimeoutExpired:
            error('container.start.timeout', container=cname, timeout=_START_TIMEOUT,
                  correlation_id=correlation_id)
            emit('container.start', container=cname, status='timeout', correlation_id=correlation_id)
            return False
        except Exception as e:  # noqa: BLE001
            error('container.start.error', container=cname, error=str(e), correlation_id=correlation_id)
            emit('container.start', container=cname, status='error', error=str(e), correlation_id=correlation_id)
            return False

    def _stop_single(self, cname: str, correlation_id: str | None = None) -> bool:
        emit('container.stop.attempt', container=cname, correlation_id=correlation_id)
        if self._dry_run:
            self._state[cname] = 'stopped'
            emit('container.stop', container=cname, status='stopped', dry_run=True, correlation_id=correlation_id)
            return True
        try:
            result = subprocess.run(
                [self._runtime, 'stop', cname], check=False,
                stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                timeout=_STOP_TIMEOUT,
            )
            if result.returncode != 0:
                stderr_out = result.stderr.decode(errors='replace').strip()
                warn('container.stop.runtime_error', container=cname,
                     returncode=result.returncode, stderr=stderr_out,
                     correlation_id=correlation_id)
            # always attempt rm even if stop failed
            subprocess.run(
                [self._runtime, 'rm', '--force', cname], check=False,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                timeout=_STOP_TIMEOUT,
            )
            self._state[cname] = 'stopped'
            emit('container.stop', container=cname, status='stopped', correlation_id=correlation_id)
            return True
        except subprocess.TimeoutExpired:
            error('container.stop.timeout', container=cname, timeout=_STOP_TIMEOUT,
                  correlation_id=correlation_id)
            emit('container.stop', container=cname, status='timeout', correlation_id=correlation_id)
            return False
        except Exception as e:  # noqa: BLE001
            error('container.stop.error', container=cname, error=str(e), correlation_id=correlation_id)
            emit('container.stop', container=cname, status='error', error=str(e), correlation_id=correlation_id)
            return False



# ---------------------------------------------------------------------------
# Resource limits
# ---------------------------------------------------------------------------
# The manifest schema has carried `resources: {cpu, memory}` since v0.1 and
# nothing ever read it, so every environment ran with the host's full memory
# and CPU available to it. A runaway container in one environment could stall
# the switch out of it, which defeats the point of isolating environments.

_MEMORY_RE = re.compile(r'^(?P<value>\d+(?:\.\d+)?)\s*(?P<unit>Ki|Mi|Gi|Ti|K|M|G|T|k|m|g|t|b|B)?$')
_CPU_RE = re.compile(r'^\d+(?:\.\d+)?$')
_PIDS_RE = re.compile(r'^\d+$')

# Kubernetes-style binary suffixes to the single letters the OCI runtimes take.
_MEMORY_UNITS = {
    'Ki': 'k', 'K': 'k', 'k': 'k',
    'Mi': 'm', 'M': 'm', 'm': 'm',
    'Gi': 'g', 'G': 'g', 'g': 'g',
    'Ti': 't', 'T': 't', 't': 't',
    'b': 'b', 'B': 'b',
}


def normalize_memory(raw: str) -> str | None:
    """Translate a manifest memory value into runtime syntax.

    ``4Gi`` becomes ``4g``: podman and docker reject the Kubernetes binary
    suffix outright, so passing the manifest value through unchanged would
    fail the container start rather than limit it. Returns None when the value
    cannot be understood, so the caller can warn instead of guessing.
    """
    match = _MEMORY_RE.match(str(raw).strip())
    if not match:
        return None
    value = match.group('value')
    unit = match.group('unit')
    if value.endswith('.0'):
        value = value[:-2]
    if unit is None:
        # A bare number is bytes, which is also what the runtimes assume.
        return value
    return f'{value}{_MEMORY_UNITS[unit]}'


def resource_args(
    spec: dict[str, Any],
    *,
    container: str = '',
    correlation_id: str | None = None,
) -> list[str]:
    """Runtime flags for the resource limits declared in the manifest.

    Unparsable values are dropped with a warning rather than forwarded: a
    rejected flag would turn a resource-limit typo into a failed environment
    switch.
    """
    resources = spec.get('resources') or {}
    if not isinstance(resources, dict):
        return []

    args: list[str] = []

    memory = resources.get('memory')
    if memory is not None:
        normalized = normalize_memory(memory)
        if normalized:
            args += ['--memory', normalized]
        else:
            warn('container.resources.bad_memory', container=container,
                 value=str(memory), correlation_id=correlation_id)

    cpu = resources.get('cpu', resources.get('cpus'))
    if cpu is not None:
        if _CPU_RE.match(str(cpu).strip()):
            args += ['--cpus', str(cpu).strip()]
        else:
            warn('container.resources.bad_cpu', container=container,
                 value=str(cpu), correlation_id=correlation_id)

    pids = resources.get('pids', resources.get('pidsLimit'))
    if pids is not None:
        if _PIDS_RE.match(str(pids).strip()):
            args += ['--pids-limit', str(pids).strip()]
        else:
            warn('container.resources.bad_pids', container=container,
                 value=str(pids), correlation_id=correlation_id)

    swap = resources.get('memorySwap')
    if swap is not None:
        normalized = normalize_memory(swap)
        if normalized:
            args += ['--memory-swap', normalized]
        else:
            warn('container.resources.bad_memory_swap', container=container,
                 value=str(swap), correlation_id=correlation_id)

    return args
