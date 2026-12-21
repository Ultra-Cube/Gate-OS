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

"""Tests for tools/headers/apply_headers.py (hidden copyright banner)."""

from __future__ import annotations

import ast
import importlib.util
import py_compile
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import tomllib
import yaml

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / 'tools' / 'headers' / 'apply_headers.py'

spec = importlib.util.spec_from_file_location('apply_headers', TOOL)
ah = importlib.util.module_from_spec(spec)
sys.modules['apply_headers'] = ah
spec.loader.exec_module(ah)

MARKER = '[UCUBETECH-' + 'COPYRIGHT]'
HEADER = ah.load_header()


def put(tmp_path: Path, rel: str, data: bytes | str) -> Path:
    p = tmp_path / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data.encode('utf-8') if isinstance(data, str) else data)
    return p


def apply(tmp_path: Path, rel: str, mode: str = 'apply', pinned: set[str] | None = None):
    return ah.process_file(tmp_path, rel, HEADER, pinned or set(), mode)


def text_of(p: Path) -> str:
    return p.read_bytes().decode('utf-8')


# --- the template -------------------------------------------------------------


def test_copy_txt_is_lf_utf8_with_marker():
    raw = (ROOT / 'tools' / 'headers' / 'copy.txt').read_bytes()
    assert b'\r' not in raw
    assert raw.endswith(b'\n')
    text = raw.decode('utf-8')
    assert MARKER in text
    assert len(HEADER) == 18
    assert 'Fadhel' not in text
    assert 'Proprietary' not in text
    assert 'SPDX' not in text  # the banner asserts no license


def test_header_is_safe_for_every_comment_syntax():
    joined = '\n'.join(HEADER)
    for bad in ('--', '*/', ']]'):
        assert bad not in joined


# --- per-type wrapping ----------------------------------------------------------


def test_python_after_shebang_and_cookie_and_compiles(tmp_path):
    src = '#!/usr/bin/env python3\n# -*- coding: utf-8 -*-\n"""Doc."""\nfrom __future__ import annotations\n\nX = 1\n'
    p = put(tmp_path, 'a.py', src)
    assert apply(tmp_path, 'a.py').action == 'modify'
    out = text_of(p)
    lines = out.split('\n')
    assert lines[0] == '#!/usr/bin/env python3'
    assert lines[1] == '# -*- coding: utf-8 -*-'
    assert lines[2].startswith('# \u2554')
    assert out.endswith(src.split('# -*- coding: utf-8 -*-\n', 1)[1])
    py_compile.compile(str(p), doraise=True)
    assert ast.get_docstring(ast.parse(out)) == 'Doc.'


def test_python_cookie_on_line_two_after_comment(tmp_path):
    src = '# comment\n# vim: set fileencoding=latin-1 :\nX = 1\n'
    p = put(tmp_path, 'c.py', src)
    apply(tmp_path, 'c.py')
    assert text_of(p).startswith('# comment\n# vim: set fileencoding=latin-1 :\n# \u2554')


def test_python_that_does_not_compile_is_skipped_not_modified(tmp_path):
    p = put(tmp_path, 'bad.py', 'def (:\n')
    r = apply(tmp_path, 'bad.py')
    assert r.action == 'skip' and 'unparseable' in r.reason
    assert text_of(p) == 'def (:\n'


def test_shell_after_shebang_keeps_mode(tmp_path):
    p = put(tmp_path, 's.sh', '#!/bin/sh\necho hi\n')
    p.chmod(0o755)
    mode_before = p.stat().st_mode
    assert apply(tmp_path, 's.sh').action == 'modify'
    out = text_of(p)
    assert out.startswith('#!/bin/sh\n# \u2554')
    assert out.endswith('\necho hi\n')
    assert p.stat().st_mode == mode_before


def test_extensionless_script_with_shebang_is_wrapped_but_data_file_is_not(tmp_path):
    put(tmp_path, 'hooks/0100-x.chroot', '#!/bin/bash\nset -e\n')
    put(tmp_path, 'profiles/gateos-env-dev', 'profile x {\n}\n')
    assert apply(tmp_path, 'hooks/0100-x.chroot').action == 'modify'
    r = apply(tmp_path, 'profiles/gateos-env-dev')
    assert r.action == 'skip' and r.reason == 'unsupported-type'


def test_yaml_and_toml_still_parse_with_same_content(tmp_path):
    y = 'on:\n  push:\n    branches: [main]\nname: ci\n'
    t = '[project]\nname = "x"\nversion = "1"\n'
    py_ = put(tmp_path, 'w.yml', y)
    pt = put(tmp_path, 'pyproject.toml', t)
    assert apply(tmp_path, 'w.yml').action == 'modify'
    assert apply(tmp_path, 'pyproject.toml').action == 'modify'
    assert yaml.safe_load(text_of(py_)) == yaml.safe_load(y)
    assert tomllib.loads(text_of(pt)) == tomllib.loads(t)
    assert text_of(py_).startswith('# \u2554')


def test_yaml_multidoc_stream_intact(tmp_path):
    y = '---\na: 1\n---\nb: 2\n'
    p = put(tmp_path, 'm.yaml', y)
    apply(tmp_path, 'm.yaml')
    assert list(yaml.safe_load_all(text_of(p))) == [{'a': 1}, {'b': 2}]


def test_makefile_and_dockerfile_directive(tmp_path):
    put(tmp_path, 'Makefile', 'all:\n\techo hi\n')
    p = put(tmp_path, 'Dockerfile', '# syntax=docker/dockerfile:1\nFROM scratch\n')
    assert apply(tmp_path, 'Makefile').action == 'modify'
    assert text_of(tmp_path / 'Makefile').endswith('all:\n\techo hi\n')
    apply(tmp_path, 'Dockerfile')
    out = text_of(p)
    assert out.startswith('# syntax=docker/dockerfile:1\n# \u2554')
    assert out.endswith('FROM scratch\n')


def test_js_css_qml_and_polkit(tmp_path):
    js = put(tmp_path, 'a.js', "#!/usr/bin/env node\n'use strict';\n")
    css = put(tmp_path, 'a.css', '@charset "utf-8";\nbody{}\n')
    qml = put(tmp_path, 'A.qml', 'import QtQuick 2.15\nItem {}\n')
    pk = put(tmp_path, 'etc/polkit-1/rules.d/49-x.rules', 'polkit.addRule(function(){});\n')
    ud = put(tmp_path, 'etc/udev/rules.d/60-x.rules', 'KERNEL=="x"\n')
    for rel in (
        'a.js',
        'a.css',
        'A.qml',
        'etc/polkit-1/rules.d/49-x.rules',
        'etc/udev/rules.d/60-x.rules',
    ):
        assert apply(tmp_path, rel).action == 'modify', rel
    assert text_of(js).startswith('#!/usr/bin/env node\n/*\n')
    assert "*/\n\n'use strict';" in text_of(js)
    assert text_of(css).startswith('@charset "utf-8";\n/*\n')
    assert text_of(qml).startswith('// \u2554') and text_of(qml).endswith(
        'import QtQuick 2.15\nItem {}\n'
    )
    assert text_of(pk).startswith('// ')  # polkit rules are JavaScript
    assert text_of(ud).startswith('# ')  # udev rules use '#'


def test_html_comment_goes_after_doctype(tmp_path):
    p = put(tmp_path, 'i.html', '<!DOCTYPE html>\n<html><body></body></html>\n')
    apply(tmp_path, 'i.html')
    out = text_of(p)
    assert out.startswith('<!DOCTYPE html>\n<!--\n')
    assert out.endswith('<html><body></body></html>\n')


def test_xml_and_svg_after_declaration_and_still_parse(tmp_path):
    import xml.etree.ElementTree as ET

    x = put(tmp_path, 'a.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<root><a/></root>\n')
    s = put(
        tmp_path,
        'a.svg',
        '<?xml version="1.0"?>\n<!DOCTYPE svg [<!ENTITY e "x">]>\n<svg xmlns="http://www.w3.org/2000/svg"/>\n',
    )
    assert apply(tmp_path, 'a.xml').action == 'modify'
    assert apply(tmp_path, 'a.svg').action == 'modify'
    assert text_of(x).startswith('<?xml version="1.0" encoding="UTF-8"?>\n<!--\n')
    assert text_of(s).startswith('<?xml version="1.0"?>\n<!DOCTYPE svg [<!ENTITY e "x">]>\n<!--\n')
    assert ET.fromstring(x.read_bytes()).tag == 'root'
    assert ET.fromstring(s.read_bytes()).tag.endswith('svg')


def test_markdown_front_matter_stays_first(tmp_path):
    src = '---\nname: x\n---\n# Title\n'
    p = put(tmp_path, 'doc.md', src)
    apply(tmp_path, 'doc.md')
    out = text_of(p)
    assert out.startswith('---\nname: x\n---\n<!--\n')
    assert out.endswith('# Title\n')
    assert yaml.safe_load(out.split('---\n')[1]) == {'name': 'x'}


def test_no_double_blank_line_after_banner(tmp_path):
    p = put(tmp_path, 'doc.md', '---\nname: x\n---\n\n# Title\n')
    apply(tmp_path, 'doc.md')
    out = text_of(p)
    assert '-->\n\n# Title\n' in out
    assert '\n\n\n' not in out
    q = put(tmp_path, 'plain.md', '# Title\n')
    apply(tmp_path, 'plain.md')
    assert '-->\n\n# Title\n' in text_of(q)


def test_markdown_without_front_matter_and_unterminated_front_matter(tmp_path):
    p = put(tmp_path, 'a.md', '# T\n')
    assert apply(tmp_path, 'a.md').action == 'modify'
    assert text_of(p).startswith('<!--\n')
    q = put(tmp_path, 'b.md', '---\nname: x\n# T\n')
    r = apply(tmp_path, 'b.md')
    assert r.action == 'skip' and r.reason == 'unterminated-front-matter'
    assert text_of(q) == '---\nname: x\n# T\n'


def test_compact_variant_for_agent_files_only(tmp_path):
    long_body = ''.join(f'line {i}\n' for i in range(30))
    sk = put(tmp_path, '.github/skills/x/SKILL.md', '---\nname: x\n---\n' + long_body)
    plain = put(tmp_path, 'docs/long.md', long_body)
    for rel in ('.github/skills/x/SKILL.md', 'docs/long.md'):
        apply(tmp_path, rel)
    assert text_of(sk).count('\n') == (long_body.count('\n') + 3 + 4)
    assert text_of(plain).count('\n') == long_body.count('\n') + 21
    assert text_of(plain).startswith('<!--\n\u2554')


# --- encoding, line endings, BOM ----------------------------------------------------


def test_crlf_file_stays_crlf_and_lf_stays_lf(tmp_path):
    crlf = put(tmp_path, 'w.py', b'X = 1\r\nY = 2\r\n')
    lf = put(tmp_path, 'l.py', b'X = 1\nY = 2\n')
    apply(tmp_path, 'w.py')
    apply(tmp_path, 'l.py')
    raw_crlf, raw_lf = crlf.read_bytes(), lf.read_bytes()
    assert raw_crlf.count(b'\n') == raw_crlf.count(b'\r\n')
    assert b'\r' not in raw_lf


def test_utf8_bom_is_preserved_and_kept_first(tmp_path):
    p = put(tmp_path, 'b.py', b'\xef\xbb\xbfX = 1\n')
    assert apply(tmp_path, 'b.py').action == 'modify'
    raw = p.read_bytes()
    assert raw.startswith(b'\xef\xbb\xbf#') and not raw.startswith(b'\xef\xbb\xbf\xef\xbb\xbf')
    assert raw.endswith(b'X = 1\n')


def test_missing_trailing_newline_is_not_added_to_body(tmp_path):
    p = put(tmp_path, 'n.py', 'X = 1')
    apply(tmp_path, 'n.py')
    assert text_of(p).endswith('\nX = 1')
    q = put(tmp_path, 'only-shebang.sh', '#!/bin/sh')
    apply(tmp_path, 'only-shebang.sh')
    assert text_of(q).startswith('#!/bin/sh\n# ')


# --- skip rules -------------------------------------------------------------------


@pytest.mark.parametrize(
    ('rel', 'data', 'reason'),
    [
        ('data.json', '{}\n', 'json-no-comments'),
        ('tsconfig.jsonc', '{}\n', 'json-no-comments'),
        ('examples/environments/dev.yaml', 'a: 1\n', 'signed-manifest'),
        ('examples/environments/dev.yaml.sig', 'abc\n', 'signature-file'),
        ('keys/signing.pub', 'abc\n', 'excluded-path(pinned/evidence/keys)'),
        ('site/index.html', '<html></html>\n', 'excluded-dir(generated/vendored/state)'),
        ('node_modules/x/a.js', 'x\n', 'excluded-dir(generated/vendored/state)'),
        ('dist/a.py', 'x = 1\n', 'excluded-dir(generated/vendored/state)'),
        ('assets/icons/svg/a.svg', '<svg/>\n', 'excluded-path(pinned/evidence/keys)'),
        ('LICENSE', 'text\n', 'excluded-name(license/lockfile/checksum)'),
        ('uv.lock', 'x\n', 'excluded-name(license/lockfile/checksum)'),
        ('SHA256SUMS', 'x\n', 'excluded-name(license/lockfile/checksum)'),
        ('.gitattributes', '* text\n', 'excluded-name(license/lockfile/checksum)'),
        ('app.min.js', 'x\n', 'minified'),
        ('img.png', b'\x89PNG\r\n\x1a\n', 'unsupported-type'),
        ('gateos_manager/manifest/schemas/s.yaml', 'a: 1\n', 'encoding-sensitive-reader'),
    ],
)
def test_skipped_files_are_never_modified(tmp_path, rel, data, reason):
    p = put(tmp_path, rel, data)
    before = p.read_bytes()
    r = apply(tmp_path, rel)
    assert r.action == 'skip'
    assert r.reason == reason
    assert p.read_bytes() == before


def test_sibling_signature_pins_the_file(tmp_path):
    p = put(tmp_path, 'conf/manifest.yaml', 'a: 1\n')
    put(tmp_path, 'conf/manifest.yaml.sig', 'sig\n')
    r = apply(tmp_path, 'conf/manifest.yaml')
    assert r.action == 'skip' and r.reason == 'signed-artifact'
    assert text_of(p) == 'a: 1\n'


def test_sha256_pinned_file_is_skipped(tmp_path):
    import hashlib

    data = b'<svg xmlns="http://www.w3.org/2000/svg"/>\n'
    p = put(tmp_path, 'icons/a.svg', data)
    r = apply(tmp_path, 'icons/a.svg', pinned={hashlib.sha256(data).hexdigest()})
    assert r.action == 'skip' and r.reason == 'sha256-pinned'
    assert p.read_bytes() == data


def test_collect_pinned_finds_hashes_in_any_text_file(tmp_path):
    import hashlib

    data = b'x = 1\n'
    put(tmp_path, 'a.py', data)
    put(tmp_path, 'pins.json', f'{{"sha256": "{hashlib.sha256(data).hexdigest().upper()}"}}')
    pinned = ah.collect_pinned(tmp_path, ['a.py', 'pins.json'])
    assert hashlib.sha256(data).hexdigest() in pinned


def test_foreign_copyright_or_spdx_is_skipped_but_ours_is_not(tmp_path):
    other = put(tmp_path, 'o.py', '# Copyright (c) Somebody Else\nX = 1\n')
    spdx = put(tmp_path, 's.py', '# SPDX-License-Identifier: MIT\nX = 1\n')
    ours = put(
        tmp_path,
        'u.py',
        '# SPDX-License-Identifier: GPL-3.0-or-later\n# Copyright (c) Ultra Cube Tech\nX = 1\n',
    )
    assert apply(tmp_path, 'o.py').reason == 'foreign-copyright-or-spdx'
    assert apply(tmp_path, 's.py').reason == 'foreign-copyright-or-spdx'
    assert text_of(other).startswith('# Copyright (c) Somebody')
    assert text_of(spdx).startswith('# SPDX')
    assert apply(tmp_path, 'u.py').action == 'modify'
    out = text_of(ours)
    assert '# SPDX-License-Identifier: GPL-3.0-or-later\n' in out  # license lines are retained


def test_markdown_prose_mentioning_copyright_is_not_foreign(tmp_path):
    put(tmp_path, 'p.md', '# Copyright policy\n\nCopyright notes.\n')
    assert apply(tmp_path, 'p.md').action == 'modify'


def test_non_utf8_binary_and_empty_files_report_and_continue(tmp_path):
    put(tmp_path, 'l1.py', b'# caf\xe9\nX = 1\n')
    put(tmp_path, 'nul.py', b'X = 1\x00\n')
    put(tmp_path, 'empty.py', b'')
    assert apply(tmp_path, 'l1.py').reason == 'not-utf8'
    assert apply(tmp_path, 'nul.py').reason == 'binary'
    assert apply(tmp_path, 'empty.py').reason == 'empty'


def test_directory_or_missing_path_never_raises(tmp_path):
    (tmp_path / 'd.py').mkdir()
    assert apply(tmp_path, 'd.py').action == 'skip'
    assert apply(tmp_path, 'gone.py').action in {'skip', 'error'}


# --- idempotence and modes ----------------------------------------------------------


def test_second_run_changes_nothing(tmp_path):
    files = {
        'a.py': 'X = 1\n',
        'b.sh': '#!/bin/sh\ntrue\n',
        'c.yml': 'a: 1\n',
        'd.md': '---\nt: 1\n---\n# T\n',
        'e.html': '<!DOCTYPE html>\n<p>x</p>\n',
        'f.qml': 'Item {}\n',
        'g.css': 'a{}\n',
    }
    for rel, data in files.items():
        put(tmp_path, rel, data)
    assert ah.main(['--apply', '--root', str(tmp_path)]) == 0
    snap = {rel: (tmp_path / rel).read_bytes() for rel in files}
    assert all(MARKER.encode() in b for b in snap.values())
    assert ah.main(['--apply', '--root', str(tmp_path)]) == 0
    assert {rel: (tmp_path / rel).read_bytes() for rel in files} == snap
    for rel in files:
        assert apply(tmp_path, rel, mode='dry-run').action == 'ok'


def test_dry_run_and_check_do_not_write(tmp_path, capsys):
    p = put(tmp_path, 'a.py', 'X = 1\n')
    assert ah.main(['--root', str(tmp_path)]) == 0  # default is dry-run
    assert 'would modify: 1' in capsys.readouterr().out
    assert ah.main(['--dry-run', '--root', str(tmp_path)]) == 0
    assert ah.main(['--check', '--root', str(tmp_path)]) == 1
    assert text_of(p) == 'X = 1\n'
    assert ah.main(['--apply', '--root', str(tmp_path)]) == 0
    assert ah.main(['--check', '--root', str(tmp_path)]) == 0


def test_check_exits_zero_when_only_skips_exist(tmp_path):
    put(tmp_path, 'data.json', '{}\n')
    put(tmp_path, 'LICENSE', 'x\n')
    assert ah.main(['--check', '--root', str(tmp_path)]) == 0


def test_modes_are_mutually_exclusive(tmp_path):
    with pytest.raises(SystemExit):
        ah.main(['--apply', '--check', '--root', str(tmp_path)])


def test_atomic_write_leaves_no_temp_files(tmp_path):
    put(tmp_path, 'a.py', 'X = 1\n')
    ah.main(['--apply', '--root', str(tmp_path)])
    assert [p.name for p in tmp_path.iterdir()] == ['a.py']


def test_failed_write_keeps_original(tmp_path, monkeypatch):
    p = put(tmp_path, 'a.py', 'X = 1\n')

    def boom(*_a, **_k):
        raise PermissionError('nope')

    monkeypatch.setattr(ah.os, 'replace', boom)
    r = apply(tmp_path, 'a.py')
    assert r.action == 'error' and 'write-failed' in r.reason
    assert text_of(p) == 'X = 1\n'
    assert [x.name for x in tmp_path.iterdir()] == ['a.py']


# --- integration over the real repository -----------------------------------------------

MUST_NOT_CHANGE = (
    'LICENSE',
    '.gitattributes',
    'keys/',
    'site/',
    'assets/icons/',
    'dist/',
    'uv.lock',
    'examples/environments/',
)


def _tracked() -> list[str] | None:
    if not (ROOT / '.git').exists():
        return None
    try:
        out = subprocess.run(
            ['git', '-C', str(ROOT), 'ls-files', '-z'], check=True, capture_output=True
        ).stdout
    except (OSError, subprocess.CalledProcessError):
        return None
    return [p for p in out.decode('utf-8').split('\0') if p]


def test_real_repo_dry_run_has_no_errors_and_respects_skip_list():
    tracked = _tracked()
    if tracked is None:
        pytest.skip('not a git checkout')
    before = {rel: (ROOT / rel).stat().st_mtime_ns for rel in tracked if (ROOT / rel).is_file()}
    results = ah.run(ROOT, 'dry-run')
    assert [r for r in results if r.action == 'error'] == []
    modified = {r.path for r in results if r.action == 'modify'}
    assert not any(
        rel.endswith(('.sig', '.json', '.jsonc', '.png', '.pub', '.lock')) for rel in modified
    )
    assert not any(rel.startswith(MUST_NOT_CHANGE + ('LICENSE',)) for rel in modified)
    # Required skips are present and reported as skips.
    by_path = {r.path: r for r in results}
    for rel in ('LICENSE', 'examples/environments/dev.yaml', 'examples/environments/dev.yaml.sig'):
        if rel in by_path:
            assert by_path[rel].action == 'skip', rel
    # Dry run wrote nothing.
    after = {rel: (ROOT / rel).stat().st_mtime_ns for rel in before}
    assert after == before


def test_applying_to_a_copy_of_tests_and_package_keeps_python_compiling(tmp_path):
    ignore = shutil.ignore_patterns('__pycache__', '*.pyc', '.pytest_cache')
    for sub in ('tests', 'gateos_manager'):
        if (ROOT / sub).is_dir():
            shutil.copytree(ROOT / sub, tmp_path / sub, ignore=ignore)
    assert ah.main(['--apply', '--root', str(tmp_path)]) == 0
    pys = sorted(tmp_path.rglob('*.py'))
    assert pys
    for py in pys:
        py_compile.compile(str(py), cfile=str(tmp_path / 'x.pyc'), doraise=True)
    assert any(MARKER in p.read_text(encoding='utf-8') for p in pys)
    snap = {p: p.read_bytes() for p in pys}
    assert ah.main(['--apply', '--root', str(tmp_path)]) == 0
    assert {p: p.read_bytes() for p in pys} == snap
    assert ah.main(['--check', '--root', str(tmp_path)]) == 0
