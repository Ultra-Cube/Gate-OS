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

"""Resource limits declared in a manifest must reach the runtime argv.

The manifest schema has carried ``resources: {cpu, memory}`` since v0.1 and
the container manager never read it, so every environment ran with the whole
host available to it. These tests pin the translation and the argv.
"""
from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from gateos_manager.containers.manager import (
    ContainerManager,
    normalize_memory,
    resource_args,
)


class TestNormalizeMemory:
    @pytest.mark.parametrize(
        ('raw', 'expected'),
        [
            ('4Gi', '4g'),
            ('512Mi', '512m'),
            ('2G', '2g'),
            ('1Ti', '1t'),
            ('256k', '256k'),
            ('1048576', '1048576'),
            ('1.5Gi', '1.5g'),
            ('2.0Gi', '2g'),
        ],
    )
    def test_translates_kubernetes_suffixes(self, raw, expected):
        assert normalize_memory(raw) == expected

    @pytest.mark.parametrize('raw', ['lots', '4GiB', '-1Gi', '', '4 Gi Gi', '$(whoami)'])
    def test_rejects_nonsense(self, raw):
        assert normalize_memory(raw) is None


class TestResourceArgs:
    def test_cpu_and_memory(self):
        args = resource_args({'resources': {'cpu': '2', 'memory': '4Gi'}})
        assert args == ['--memory', '4g', '--cpus', '2']

    def test_pids_and_swap(self):
        args = resource_args(
            {'resources': {'pids': 512, 'memorySwap': '8Gi'}}
        )
        assert '--pids-limit' in args
        assert args[args.index('--pids-limit') + 1] == '512'
        assert args[args.index('--memory-swap') + 1] == '8g'

    def test_no_resources_means_no_flags(self):
        assert resource_args({}) == []
        assert resource_args({'resources': None}) == []

    def test_unparsable_values_are_dropped_not_forwarded(self):
        # Forwarding a bad value would turn a typo into a failed switch.
        args = resource_args({'resources': {'cpu': '2; rm -rf /', 'memory': 'plenty'}})
        assert args == []

    def test_malformed_resources_block_is_ignored(self):
        assert resource_args({'resources': ['4Gi']}) == []


class TestIntegratedCommand:
    def test_limits_appear_in_the_runtime_argv(self):
        manager = ContainerManager(dry_run=False)
        manager._runtime = 'podman'
        completed = MagicMock(returncode=0, stderr=b'')
        with patch(
            'gateos_manager.containers.manager.subprocess.run',
            return_value=completed,
        ) as run:
            started = manager._start_single(
                'gateos-dev-toolchain',
                {
                    'image': 'ghcr.io/ultra-cube/dev-suite:1.0.0',
                    'resources': {'cpu': '2', 'memory': '4Gi'},
                },
                manifest_name='dev',
            )
        assert started is True
        argv = run.call_args[0][0]
        assert '--memory' in argv
        assert argv[argv.index('--memory') + 1] == '4g'
        assert '--cpus' in argv
        assert argv[argv.index('--cpus') + 1] == '2'
        # The limits must precede the image, or the runtime treats them as
        # arguments to the container's own command.
        assert argv.index('--memory') < argv.index('ghcr.io/ultra-cube/dev-suite:1.0.0')
