#!/usr/bin/env python3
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

"""Turn the image package manifest into an SPDX 2.3 JSON SBOM.

Input: the ``*.iso.packages`` file iso/build.sh copies out of the live-build
tree (casper's ``filesystem.packages``): one package per line, name and
version separated by whitespace, e.g. ``plasma-desktop\t4:5.27.11-0ubuntu1``.

Output: an SPDX document with one package per line, a purl
(``pkg:deb/ubuntu/<name>@<version>?arch=amd64&distro=ubuntu-24.04``) for
vulnerability scanners, and a DESCRIBES relationship from the document.

Licences are recorded as NOASSERTION. They are not derivable from the
manifest, and guessing them would be exactly the kind of unverified claim the
project rules forbid. Reading /usr/share/doc/*/copyright inside the chroot is
the follow-up that would fill them in.

Usage: packages_to_spdx.py <packages-file> <iso-name> <output.spdx.json>
Exit codes: 0 ok, 2 usage, 3 empty or unparsable manifest.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

_LINE = re.compile(r'^(?P<name>[a-z0-9][a-z0-9+.\-]*)(?::(?P<arch>[a-z0-9]+))?\s+(?P<version>\S+)\s*$')


def parse(text: str) -> list[tuple[str, str, str]]:
    """Return (name, version, arch) for every well-formed manifest line."""
    out = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith('#'):
            continue
        m = _LINE.match(line)
        if m:
            out.append((m['name'], m['version'], m['arch'] or 'amd64'))
    return out


def _spdx_id(name: str, version: str) -> str:
    # SPDX ids allow letters, digits, '.' and '-' only.
    safe = re.sub(r'[^A-Za-z0-9.\-]', '-', f'{name}-{version}')
    return f'SPDXRef-Package-{safe}'


def build_document(packages: list[tuple[str, str, str]], iso_name: str,
                   created: str | None = None) -> dict:
    created = created or datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    digest = hashlib.sha256(
        '\n'.join(f'{n} {v} {a}' for n, v, a in packages).encode()
    ).hexdigest()[:16]
    doc = {
        'spdxVersion': 'SPDX-2.3',
        'dataLicense': 'CC0-1.0',
        'SPDXID': 'SPDXRef-DOCUMENT',
        'name': f'{iso_name} image packages',
        'documentNamespace': f'https://github.com/Ultra-Cube/Gate-OS/sbom/{quote(iso_name)}/{digest}',
        'creationInfo': {
            'created': created,
            'creators': ['Tool: Gate-OS scripts/ci/packages_to_spdx.py'],
        },
        'packages': [],
        'relationships': [],
    }
    seen = set()
    for name, version, arch in packages:
        sid = _spdx_id(name, version)
        if sid in seen:
            continue
        seen.add(sid)
        purl = (f'pkg:deb/ubuntu/{quote(name)}@{quote(version, safe="")}'
                f'?arch={arch}&distro=ubuntu-24.04')
        doc['packages'].append({
            'name': name,
            'SPDXID': sid,
            'versionInfo': version,
            'supplier': 'Organization: Ubuntu',
            'downloadLocation': 'NOASSERTION',
            'filesAnalyzed': False,
            'licenseConcluded': 'NOASSERTION',
            'licenseDeclared': 'NOASSERTION',
            'copyrightText': 'NOASSERTION',
            'externalRefs': [{
                'referenceCategory': 'PACKAGE-MANAGER',
                'referenceType': 'purl',
                'referenceLocator': purl,
            }],
        })
        doc['relationships'].append({
            'spdxElementId': 'SPDXRef-DOCUMENT',
            'relationshipType': 'DESCRIBES',
            'relatedSpdxElement': sid,
        })
    return doc


def main(argv: list[str]) -> int:
    if len(argv) != 4:
        print(__doc__.split('Usage:')[1].split('\n')[0].strip(), file=sys.stderr)
        return 2
    manifest, iso_name, output = Path(argv[1]), argv[2], Path(argv[3])
    packages = parse(manifest.read_text(encoding='utf-8', errors='replace'))
    if not packages:
        print(f'no packages parsed from {manifest}', file=sys.stderr)
        return 3
    doc = build_document(packages, iso_name)
    output.write_text(json.dumps(doc, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    print(f'{output}: {len(doc["packages"])} packages')
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
