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

"""Insert the Ultra Cube Tech copyright banner into source and doc files.

The banner text lives in ``copy.txt`` (next to this script) and carries the
``[UCUBETECH-COPYRIGHT]`` marker. The script wraps it in the right comment
syntax for each file type, places it after anything that must stay first
(shebang, coding cookie, XML declaration, doctype, front matter), and skips
files where a comment would break the file or invalidate a signature or hash.

Modes: ``--dry-run`` (default), ``--apply``, ``--check``. The script is
idempotent and never raises on a bad file: problems are reported per file.
See docs/headers.md.
"""

from __future__ import annotations

import argparse
import ast
import contextlib
import fnmatch
import hashlib
import os
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from collections import Counter
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

try:  # PyYAML is a runtime dependency of the project, but stay optional here.
    import yaml
except ImportError:  # pragma: no cover
    yaml = None
try:
    import tomllib
except ImportError:  # pragma: no cover  (Python 3.10)
    try:
        import tomli as tomllib
    except ImportError:
        tomllib = None

HERE = Path(__file__).resolve().parent
COPY_FILE = HERE / 'copy.txt'
MARKER = '[UCUBETECH-' + 'COPYRIGHT]'
MARKER_SCAN_LINES = 80
MAX_BYTES = 2_000_000
COMPACT_TEXT = (
    MARKER
    + ' Gate OS \u00b7 Ultra Cube Tech \u00b7 ucubetech.com \u00b7 github.com/Ultra-Cube/Gate-OS'
)

# A header line: optional comment opener, optional box border, then the marker.
MARKER_RE = re.compile(
    r'^[ \t]*(?:#|//|/\*|\*|<!--|;|%%)?[ \t]*(?:\u2551[ \t]*)?' + re.escape(MARKER), re.M
)

# --- file type tables -------------------------------------------------------

HASH_EXT = {
    '.yml', '.yaml', '.toml', '.ini', '.cfg', '.conf', '.mk', '.rb', '.pl', '.ps1',
    '.service', '.timer', '.socket', '.target', '.rules', '.slice',
}  # fmt: skip
SHELL_EXT = {'.sh', '.bash', '.zsh', '.fish'}
PY_EXT = {'.py', '.pyi'}
BLOCK_EXT = {
    '.js', '.mjs', '.cjs', '.jsx', '.ts', '.tsx', '.css', '.scss', '.less', '.c', '.h',
    '.cc', '.cpp', '.hpp', '.java', '.kt', '.swift', '.cs', '.sql',
}  # fmt: skip
SLASH_EXT = {'.qml', '.go', '.rs', '.dart', '.proto'}
XML_EXT = {'.md', '.mdx', '.html', '.htm', '.xml', '.svg', '.xsl', '.xaml'}
FRONT_MATTER_EXT = {'.md', '.mdx', '.html', '.htm'}
HASH_NAMES = {'Makefile', 'GNUmakefile', 'Dockerfile', 'Containerfile', 'CMakeLists.txt'}
SHEBANG_SNIFF_EXT = {'', '.chroot', '.binary'}
SHEBANG_OK = re.compile(r'^#!\s*\S*(?:/|\benv\s+)(?:ba|z|da|k)?sh\b|^#!.*\bpython', re.I)
COMPACT_NAMES = {'copilot-instructions.md', 'SKILL.md'}
COMPACT_SUFFIXES = ('.instructions.md', '.agent.md', '.prompt.md')

SKIP_DIRS = {
    '.git', 'site', 'node_modules', 'dist', 'build', 'vendor', 'third_party', 'external',
    'patches', '.venv', 'venv', '__pycache__', '.tox', '.mypy_cache', '.pytest_cache',
    '.ruff_cache', 'htmlcov', '.cortex',
}  # fmt: skip
SKIP_PREFIXES = ('assets/icons/', 'docs/re/evidence/', 'keys/', 'debian/changelog')
SKIP_GLOBS = ('examples/environments/*.yaml', 'examples/environments/*.yml')
# Read with Path.read_text() and no encoding, so a non-ASCII banner breaks them on
# Windows (cp1252). Keep this list in sync with docs/headers.md until those readers
# pass encoding='utf-8'.
ENCODING_SENSITIVE_GLOBS = (
    'gateos_manager/manifest/schemas/*',
    'docs/architecture/schemas/*',
    'examples/environments/*',
    'examples/upstream/*',
)
SKIP_NAME_PREFIXES = ('LICENSE', 'COPYING', 'NOTICE', 'SHA256SUMS')
SKIP_NAMES = {
    '.gitattributes', '.gitignore', 'package-lock.json', 'poetry.lock', 'Cargo.lock',
    'uv.lock', 'yarn.lock', 'pnpm-lock.yaml',
}  # fmt: skip
SKIP_EXT = {'.sig', '.asc', '.lock', '.pub'}
JSON_EXT = {'.json', '.jsonc'}

COPYRIGHT_LINE_RE = re.compile(r'(?i)copyright|spdx-license-identifier')
OURS_RE = re.compile(r'(?i)ultra[ -]?cube|gate[ -]?os|ucubetech')
CODING_RE = re.compile(r'^[ \t\f]*#.*?coding[:=][ \t]*[-\w.]+', re.M)
DOCTYPE_RE = re.compile(r'<!DOCTYPE\b', re.I)
XMLDECL_RE = re.compile(r'<\?xml\b[^>]*?\?>')
HEX64_RE = re.compile(rb'\b[0-9a-fA-F]{64}\b')


class HeaderError(Exception):
    """The header template itself is unusable."""


@dataclass
class Result:
    path: str
    action: str  # modify | ok | skip | error
    reason: str = ''
    kind: str = ''


# --- header template --------------------------------------------------------


def load_header(path: Path = COPY_FILE) -> list[str]:
    text = path.read_bytes().decode('utf-8').replace('\r\n', '\n')
    lines = text.strip('\n').split('\n')
    full = '\n'.join(lines)
    if MARKER not in full:
        raise HeaderError('copy.txt does not contain ' + MARKER)
    for bad in ('*/', '-->', '--', ']]'):
        if bad in full:
            raise HeaderError(f'copy.txt contains {bad!r}, which breaks some comment syntaxes')
    return lines


def wrap(lines: list[str], style: str, eol: str) -> str:
    if style == 'hash':
        body = [('# ' + ln).rstrip() for ln in lines]
    elif style == 'slash':
        body = [('// ' + ln).rstrip() for ln in lines]
    elif style == 'block':
        body = ['/*', *lines, '*/']
    elif style == 'xml':
        body = ['<!--', *lines, '-->']
    else:  # pragma: no cover
        raise ValueError(style)
    return eol.join(body) + eol


# --- classification ---------------------------------------------------------


def classify(rel: str, head: bytes) -> tuple[str | None, str, str]:
    """Return (style, kind, skip_reason). style None means skip."""
    p = PurePosixPath(rel)
    name, ext = p.name, p.suffix.lower()
    if ext in JSON_EXT:
        return None, ext, 'json-no-comments'
    if name in HASH_NAMES or name.endswith('.env.example'):
        return 'hash', name, ''
    if ext in PY_EXT:
        return 'hash', 'py', ''
    if ext in SHELL_EXT:
        return 'hash', 'sh', ''
    if ext == '.rules' and 'polkit' in rel.lower():
        return 'slash', 'polkit.rules', ''  # polkit rules are JavaScript, '#' is a syntax error
    if ext in HASH_EXT:
        return 'hash', ext, ''
    if ext in BLOCK_EXT:
        return 'block', ext, ''
    if ext in SLASH_EXT:
        return 'slash', ext, ''
    if ext in XML_EXT:
        return 'xml', ext, ''
    if ext in SHEBANG_SNIFF_EXT:
        first = head.split(b'\n', 1)[0].decode('utf-8', 'replace').rstrip('\r')
        if first.startswith('#!') and SHEBANG_OK.search(first):
            return 'hash', ext or 'shebang-script', ''
        return None, ext or '(none)', 'unsupported-type'
    return None, ext, 'unsupported-type'


def path_skip_reason(rel: str) -> str:
    p = PurePosixPath(rel)
    if SKIP_DIRS.intersection(p.parts[:-1]):
        return 'excluded-dir(generated/vendored/state)'
    if any(rel == pre or rel.startswith(pre) for pre in SKIP_PREFIXES):
        return 'excluded-path(pinned/evidence/keys)'
    if p.suffix.lower() in {'.sig', '.asc'}:
        return 'signature-file'
    if any(fnmatch.fnmatchcase(rel, g) for g in SKIP_GLOBS):
        return 'signed-manifest'
    if any(fnmatch.fnmatchcase(rel, g) for g in ENCODING_SENSITIVE_GLOBS):
        return 'encoding-sensitive-reader'
    name = p.name
    if name in SKIP_NAMES or p.suffix.lower() in SKIP_EXT or name.startswith(SKIP_NAME_PREFIXES):
        return 'excluded-name(license/lockfile/checksum)'
    if '.min.' in name:
        return 'minified'
    return ''


def is_compact(rel: str, text: str) -> bool:
    name = PurePosixPath(rel).name
    return name in COMPACT_NAMES or name.endswith(COMPACT_SUFFIXES)


def has_marker(text: str) -> bool:
    head = '\n'.join(text.split('\n', MARKER_SCAN_LINES)[:MARKER_SCAN_LINES])
    return MARKER_RE.search(head) is not None


def foreign_notice(text: str, style: str) -> bool:
    """True when the top of the file carries someone else's copyright/SPDX notice."""
    head = '\n'.join(text.split('\n', 40)[:40])
    if style == 'xml':
        chunks = re.findall(r'<!--(.*?)-->', head, re.S)
        cand = [c for c in chunks if COPYRIGHT_LINE_RE.search(c)]
        return any(not OURS_RE.search(c) for c in cand)
    comments = [ln for ln in head.split('\n') if re.match(r'^\s*(?:#|//|/\*|\*|;|--|%%)', ln)]
    flagged = any(COPYRIGHT_LINE_RE.search(ln) for ln in comments)
    return flagged and not any(OURS_RE.search(ln) for ln in comments)


# --- insertion point --------------------------------------------------------


def _line_end(text: str, pos: int) -> int:
    """Index just after the newline of the line starting at pos (or len)."""
    i = text.find('\n', pos)
    return len(text) if i < 0 else i + 1


def insertion_point(text: str, style: str, kind: str, rel: str) -> int | str:
    """Offset where the header goes, or a skip-reason string."""
    ext = PurePosixPath(rel).suffix.lower()
    name = PurePosixPath(rel).name
    pos = 0
    if style != 'xml':
        if text.startswith('#!'):
            pos = _line_end(text, 0)
        if kind == 'py':
            # PEP 263: the cookie is valid on line 1, or line 2 after a comment/shebang.
            if CODING_RE.match(text, pos):
                pos = _line_end(text, pos)
            elif pos == 0 and text.startswith('#'):
                nxt = _line_end(text, 0)
                if CODING_RE.match(text, nxt):
                    pos = _line_end(text, nxt)
        elif name in {'Dockerfile', 'Containerfile'}:
            while True:
                m = re.compile(r'#[ \t]*(?:syntax|escape)[ \t]*=[^\n]*\n?').match(text, pos)
                if not m:
                    break
                pos = m.end()
        elif ext in {'.css', '.scss', '.less'} and text.startswith('@charset', pos):
            pos = _line_end(text, pos)
        return pos
    # xml-style comment
    if ext in FRONT_MATTER_EXT:
        m = re.match(r'(?:---|\+\+\+)[ \t]*\r?\n', text)
        if m:
            fence = text[:3]
            close = re.compile(r'^(?:' + re.escape(fence) + r'|\.\.\.)[ \t]*\r?$', re.M)
            c = close.search(text, m.end())
            if not c:
                return 'unterminated-front-matter'
            return _line_end(text, c.start())
    m = XMLDECL_RE.match(text)
    if m:
        pos = m.end()
        nl = re.compile(r'[ \t]*\r?\n').match(text, pos)
        if nl:
            pos = nl.end()
    m = re.compile(r'\s*').match(text, pos)
    if DOCTYPE_RE.match(text, m.end()):
        dstart = m.end()
        gt = text.find('>', dstart)
        br = text.find('[', dstart)
        if 0 <= br < gt or gt < 0 and br >= 0:
            end = re.compile(r'\]\s*>').search(text, br)
            gt = end.end() - 1 if end else -1
        if gt < 0:
            return 'unterminated-doctype'
        pos = gt + 1
        nl = re.compile(r'[ \t]*\r?\n').match(text, pos)
        if nl:
            pos = nl.end()
    return pos


# --- validation -------------------------------------------------------------


def validate(kind: str, rel: str, old: str, new: str) -> str:
    """Return '' when the edited text is still sound, else a reason."""
    ext = PurePosixPath(rel).suffix.lower()
    try:
        if kind == 'py':
            try:
                before = ast.dump(ast.parse(old))
            except (SyntaxError, ValueError):
                return 'python-unparseable-before-edit'
            if ast.dump(ast.parse(new)) != before:
                return 'python-ast-changed'
        elif ext in {'.yml', '.yaml'} and yaml is not None:
            try:
                before_y = list(yaml.safe_load_all(old))
            except yaml.YAMLError:
                return ''
            if list(yaml.safe_load_all(new)) != before_y:
                return 'yaml-content-changed'
        elif ext == '.toml' and tomllib is not None:
            try:
                before_t = tomllib.loads(old)
            except tomllib.TOMLDecodeError:
                return ''
            if tomllib.loads(new) != before_t:
                return 'toml-content-changed'
        elif ext in {'.xml', '.svg', '.xsl', '.xaml'}:
            try:
                before_x = ET.fromstring(old.encode('utf-8')).tag
            except ET.ParseError:
                return ''
            if ET.fromstring(new.encode('utf-8')).tag != before_x:
                return 'xml-root-changed'
    except Exception as exc:  # noqa: BLE001 - any failure means "do not write"
        return f'validation-failed:{type(exc).__name__}'
    return ''


# --- per-file processing ----------------------------------------------------


def build_new_text(text: str, rel: str, style: str, kind: str, header: list[str]) -> str | Result:
    pos = insertion_point(text, style, kind, rel)
    if isinstance(pos, str):
        return Result(rel, 'skip', pos, kind)
    first_nl = text.find('\n')
    eol = '\r\n' if first_nl > 0 and text[first_nl - 1] == '\r' else '\n'
    lines = [COMPACT_TEXT] if is_compact(rel, text) else header
    block = wrap(lines, style, eol)
    if pos > 0 and text[pos - 1] != '\n':
        block = eol + block
    # One blank separator line, unless the file already continues with a blank
    # line (a second one would trip markdownlint MD012 and similar linters).
    if pos < len(text) and not text.startswith(('\n', '\r\n'), pos):
        block += eol
    return text[:pos] + block + text[pos:]


def decode(raw: bytes) -> tuple[str, bool] | None:
    bom = raw.startswith(b'\xef\xbb\xbf')
    try:
        return raw[3:].decode('utf-8') if bom else raw.decode('utf-8'), bom
    except UnicodeDecodeError:
        return None


def process_file(root: Path, rel: str, header: list[str], pinned: set[str], mode: str) -> Result:
    reason = path_skip_reason(rel)
    if reason:
        return Result(
            rel, 'skip', reason, PurePosixPath(rel).suffix.lower() or PurePosixPath(rel).name
        )
    full = root / rel
    try:
        if full.is_symlink() or not full.is_file():
            return Result(rel, 'skip', 'not-a-regular-file')
        if full.stat().st_size > MAX_BYTES:
            return Result(rel, 'skip', 'too-large')
        raw = full.read_bytes()
    except OSError as exc:
        return Result(rel, 'error', f'read-failed:{type(exc).__name__}')
    style, kind, why = classify(rel, raw[:200])
    if style is None:
        return Result(rel, 'skip', why, kind)
    if (root / (rel + '.sig')).exists() or (root / (rel + '.asc')).exists():
        return Result(rel, 'skip', 'signed-artifact', kind)
    if hashlib.sha256(raw).hexdigest() in pinned:
        return Result(rel, 'skip', 'sha256-pinned', kind)
    if b'\x00' in raw:
        return Result(rel, 'skip', 'binary', kind)
    dec = decode(raw)
    if dec is None:
        return Result(rel, 'skip', 'not-utf8', kind)
    text, bom = dec
    if not text.strip():
        return Result(rel, 'skip', 'empty', kind)
    if has_marker(text):
        return Result(rel, 'ok', 'already-has-header', kind)
    if foreign_notice(text, style):
        return Result(rel, 'skip', 'foreign-copyright-or-spdx', kind)
    new = build_new_text(text, rel, style, kind, header)
    if isinstance(new, Result):
        new.kind = kind
        return new
    bad = validate(kind, rel, text, new)
    if bad:
        return Result(rel, 'error' if not bad.endswith('before-edit') else 'skip', bad, kind)
    if mode == 'apply':
        try:
            atomic_write(full, (b'\xef\xbb\xbf' if bom else b'') + new.encode('utf-8'))
        except OSError as exc:
            return Result(rel, 'error', f'write-failed:{type(exc).__name__}', kind)
    return Result(rel, 'modify', '', kind)


def atomic_write(path: Path, data: bytes) -> None:
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix='.hdr-', suffix='.tmp')
    try:
        with os.fdopen(fd, 'wb') as fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())
        with contextlib.suppress(OSError):
            os.chmod(tmp, path.stat().st_mode & 0o7777)
        os.replace(tmp, path)
    except BaseException:
        with contextlib.suppress(OSError):
            os.unlink(tmp)
        raise


# --- discovery --------------------------------------------------------------


def list_files(root: Path) -> list[str]:
    if (root / '.git').exists():
        try:
            out = subprocess.run(
                ['git', '-C', str(root), 'ls-files', '-z'],
                check=True, capture_output=True,
            ).stdout  # fmt: skip
            return sorted(p for p in out.decode('utf-8', 'surrogateescape').split('\0') if p)
        except (OSError, subprocess.CalledProcessError):
            pass
    found = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            found.append(Path(dirpath, fn).relative_to(root).as_posix())
    return sorted(found)


def collect_pinned(root: Path, files: list[str]) -> set[str]:
    """Every 64-hex token mentioned in any text file: those hashes pin file bytes."""
    pinned: set[str] = set()
    for rel in files:
        if PurePosixPath(rel).parts[0] == 'site' or PurePosixPath(rel).suffix.lower() in {
            '.png', '.gz', '.whl', '.bin', '.c32', '.pyc',
        }:  # fmt: skip
            continue
        try:
            p = root / rel
            if p.is_file() and p.stat().st_size <= MAX_BYTES:
                pinned.update(m.decode().lower() for m in HEX64_RE.findall(p.read_bytes()))
        except OSError:
            continue
    return pinned


def run(root: Path, mode: str) -> list[Result]:
    header = load_header()
    files = list_files(root)
    pinned = collect_pinned(root, files)
    results = []
    for rel in files:
        try:
            results.append(process_file(root, rel, header, pinned, mode))
        except Exception as exc:  # noqa: BLE001 - never abort the whole run
            results.append(Result(rel, 'error', f'unexpected:{type(exc).__name__}'))
    return results


def summarize(results: list[Result]) -> dict:
    return {
        'modify': Counter(r.kind for r in results if r.action == 'modify'),
        'ok': sum(r.action == 'ok' for r in results),
        'skip': Counter(r.reason for r in results if r.action == 'skip'),
        'error': [r for r in results if r.action == 'error'],
        'total': len(results),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    g = ap.add_mutually_exclusive_group()
    g.add_argument('--dry-run', action='store_true', help='report only (default)')
    g.add_argument('--apply', action='store_true', help='write headers')
    g.add_argument('--check', action='store_true', help='exit 1 if any file lacks the header')
    ap.add_argument('--root', default='.', help='repository root (default: cwd)')
    ap.add_argument('--list', action='store_true', help='print one line per file')
    args = ap.parse_args(argv)
    mode = 'apply' if args.apply else 'check' if args.check else 'dry-run'
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(errors='backslashreplace')
    try:
        results = run(Path(args.root).resolve(), mode)
    except (HeaderError, OSError) as exc:
        print(f'error: {exc}', file=sys.stderr)
        return 2
    if args.list:
        for r in results:
            if r.action != 'ok':
                print(f'{r.action:7} {r.path}  {r.reason}')
    s = summarize(results)
    verb = 'modified' if mode == 'apply' else 'would modify'
    print(f'files scanned: {s["total"]}')
    print(f'{verb}: {sum(s["modify"].values())}')
    for k, n in sorted(s['modify'].items()):
        print(f'  {k}: {n}')
    print(f'already has header: {s["ok"]}')
    print(f'skipped: {sum(s["skip"].values())}')
    for k, n in sorted(s['skip'].items()):
        print(f'  {k}: {n}')
    print(f'errors: {len(s["error"])}')
    for r in s['error']:
        print(f'  {r.path}: {r.reason}')
    if s['error']:
        return 1
    if mode == 'check' and s['modify']:
        print('header check failed: run with --apply', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
