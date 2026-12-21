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

"""The image SBOM converter produces a valid, honest SPDX document."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

_SPEC = importlib.util.spec_from_file_location(
    'packages_to_spdx', Path('scripts/ci/packages_to_spdx.py')
)
mod = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(mod)

SAMPLE = (
    'plasma-desktop\t4:5.27.11-0ubuntu1\n'
    'libc6:amd64\t2.39-0ubuntu8.3\n'
    'python3 3.12.3-0ubuntu2\n'
    '\n'
    '# comment\n'
    'garbage line with too many fields here\n'
)


def test_parse_reads_name_version_and_arch():
    assert mod.parse(SAMPLE) == [
        ('plasma-desktop', '4:5.27.11-0ubuntu1', 'amd64'),
        ('libc6', '2.39-0ubuntu8.3', 'amd64'),
        ('python3', '3.12.3-0ubuntu2', 'amd64'),
    ]


def test_document_is_spdx_2_3_with_one_package_per_entry():
    doc = mod.build_document(mod.parse(SAMPLE), 'gate-os-0.0.6-amd64.iso',
                             created='2026-11-30T00:00:00Z')
    assert doc['spdxVersion'] == 'SPDX-2.3'
    assert len(doc['packages']) == 3
    assert len(doc['relationships']) == 3
    ids = [p['SPDXID'] for p in doc['packages']]
    assert len(set(ids)) == 3
    assert all(i.startswith('SPDXRef-Package-') for i in ids)
    # SPDX ids may only contain letters, digits, '.' and '-'.
    assert all(set(i) <= set('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.-') for i in ids)


def test_purls_are_present_and_licences_are_not_guessed():
    doc = mod.build_document(mod.parse(SAMPLE), 'x.iso', created='2026-11-30T00:00:00Z')
    plasma = next(p for p in doc['packages'] if p['name'] == 'plasma-desktop')
    purl = plasma['externalRefs'][0]['referenceLocator']
    assert purl.startswith('pkg:deb/ubuntu/plasma-desktop@4%3A5.27.11-0ubuntu1')
    assert 'distro=ubuntu-24.04' in purl
    assert plasma['licenseConcluded'] == 'NOASSERTION'
    assert plasma['licenseDeclared'] == 'NOASSERTION'


def test_cli_writes_json_and_rejects_empty_input(tmp_path):
    manifest = tmp_path / 'img.packages'
    manifest.write_text(SAMPLE, encoding='utf-8')
    out = tmp_path / 'img.spdx.json'
    assert mod.main(['x', str(manifest), 'img.iso', str(out)]) == 0
    assert len(json.loads(out.read_text(encoding='utf-8'))['packages']) == 3

    empty = tmp_path / 'empty.packages'
    empty.write_text('\n# nothing\n', encoding='utf-8')
    assert mod.main(['x', str(empty), 'img.iso', str(tmp_path / 'e.json')]) == 3


@pytest.mark.parametrize('argv', [['x'], ['x', 'a', 'b']])
def test_cli_usage_error(argv):
    assert mod.main(argv) == 2
