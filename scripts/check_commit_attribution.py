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

"""Prepare and validate Gate-OS commit attribution trailers."""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

import yaml

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = REPOSITORY_ROOT / '.github' / 'commit-identities.yml'
GIT_TIMEOUT_SECONDS = 10
_TRAILER_KEY = re.compile(r'^[A-Za-z][A-Za-z0-9-]*$')
_TRAILER_LINE = re.compile(r'^([A-Za-z][A-Za-z0-9-]*):\s*.*$')
_KNOWN_TRAILER_KEYS = {
    'acked-by', 'co-authored-by', 'closes', 'fixes', 'organization', 'refs',
    'reviewed-by', 'signed-off-by', 'team', 'tested-by',
}
_EMAIL = re.compile(r'^[^<>\s@]+@[^<>\s@]+$')


class AttributionError(Exception):
    """Raised when attribution configuration, Git, or a message is invalid."""


def _run_git(
    arguments: list[str],
    *,
    input_text: str | None = None,
    check: bool = True,
) -> subprocess.CompletedProcess[str]:
    try:
        result = subprocess.run(
            ['git', *arguments],
            cwd=REPOSITORY_ROOT,
            input=input_text,
            capture_output=True,
            check=False,
            text=True,
            timeout=GIT_TIMEOUT_SECONDS,
        )
    except FileNotFoundError as exc:
        raise AttributionError('Git is required but was not found on PATH.') from exc
    except subprocess.TimeoutExpired as exc:
        raise AttributionError(f'Git command timed out: git {" ".join(arguments)}') from exc

    if check and result.returncode:
        detail = result.stderr.strip() or result.stdout.strip()
        raise AttributionError(
            f'Git command failed ({result.returncode}): git {" ".join(arguments)}'
            + (f': {detail}' if detail else '')
        )
    return result


def _nonempty_string(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise AttributionError(f'Invalid attribution config: {label} must be a non-empty string.')
    return value.strip()


def load_config() -> dict[str, Any]:
    """Load and validate the attribution policy YAML."""
    try:
        with CONFIG_PATH.open(encoding='utf-8') as config_file:
            config = yaml.safe_load(config_file)
    except FileNotFoundError as exc:
        raise AttributionError(f'Attribution config is missing: {CONFIG_PATH}') from exc
    except (OSError, yaml.YAMLError) as exc:
        raise AttributionError(f'Cannot read attribution config {CONFIG_PATH}: {exc}') from exc

    if not isinstance(config, dict):
        raise AttributionError('Invalid attribution config: the YAML root must be a mapping.')

    primary = config.get('primary_author')
    if not isinstance(primary, dict):
        raise AttributionError('Invalid attribution config: primary_author must be a mapping.')
    for field in ('login', 'name', 'email'):
        _nonempty_string(primary.get(field), f'primary_author.{field}')
    if not _EMAIL.fullmatch(primary['email'].strip()):
        raise AttributionError('Invalid attribution config: primary_author.email is malformed.')
    if config.get('apply_when_author_email_matches_primary') is not True:
        raise AttributionError(
            'Invalid attribution config: apply_when_author_email_matches_primary must be true.'
        )
    _nonempty_string(config.get('enforcement_base'), 'enforcement_base')

    policy = config.get('ai_coauthor')
    if policy not in {'always', 'when-used'}:
        raise AttributionError(
            'Invalid attribution config: ai_coauthor must be "always" or "when-used".'
        )

    co_authors = config.get('co_authors')
    if not isinstance(co_authors, list):
        raise AttributionError('Invalid attribution config: co_authors must be a list.')
    for index, co_author in enumerate(co_authors):
        label = f'co_authors[{index}]'
        if not isinstance(co_author, dict):
            raise AttributionError(f'Invalid attribution config: {label} must be a mapping.')
        for field in ('login', 'role', 'name', 'email'):
            _nonempty_string(co_author.get(field), f'{label}.{field}')
        if not _EMAIL.fullmatch(co_author['email'].strip()):
            raise AttributionError(f'Invalid attribution config: {label}.email is malformed.')

    credits = config.get('credits')
    if not isinstance(credits, list):
        raise AttributionError('Invalid attribution config: credits must be a list.')
    seen_credit_keys: set[str] = set()
    for index, credit in enumerate(credits):
        label = f'credits[{index}]'
        if not isinstance(credit, dict):
            raise AttributionError(f'Invalid attribution config: {label} must be a mapping.')
        key = _nonempty_string(credit.get('key'), f'{label}.key')
        if not _TRAILER_KEY.fullmatch(key):
            raise AttributionError(f'Invalid attribution config: {label}.key is malformed.')
        if key.casefold() in seen_credit_keys or key.casefold() == 'co-authored-by':
            raise AttributionError(f'Invalid attribution config: duplicate or reserved key {key}.')
        seen_credit_keys.add(key.casefold())
        _nonempty_string(credit.get('name'), f'{label}.name')
        url = _nonempty_string(credit.get('url'), f'{label}.url')
        parsed_url = urlsplit(url)
        if parsed_url.scheme not in {'http', 'https'} or not parsed_url.netloc:
            raise AttributionError(f'Invalid attribution config: {label}.url must be an HTTP(S) URL.')

    return config


def _trailer_values(config: dict[str, Any], *, include_ai: bool) -> list[tuple[str, str]]:
    trailers: list[tuple[str, str]] = []
    for co_author in config['co_authors']:
        if co_author['role'].casefold() == 'ai-agent' and not include_ai:
            continue
        trailers.append(
            ('Co-authored-by', f"{co_author['name'].strip()} <{co_author['email'].strip()}>")
        )
    for credit in config['credits']:
        trailers.append((credit['key'].strip(), f"{credit['name'].strip()} <{credit['url'].strip()}>"))
    return trailers


def _ai_is_required(config: dict[str, Any]) -> bool:
    return config['ai_coauthor'] == 'always'


def _validate_optional_ai(
    trailers: list[tuple[str, str]],
    config: dict[str, Any],
) -> list[str]:
    ai_authors = [
        author for author in config['co_authors'] if author['role'].casefold() == 'ai-agent'
    ]
    errors: list[str] = []
    for author in ai_authors:
        expected = f"{author['name'].strip()} <{author['email'].strip()}>"
        supplied = [
            value
            for key, value in trailers
            if key.casefold() == 'co-authored-by'
            and (
                author['name'].strip().casefold() in value.casefold()
                or author['email'].strip().casefold() in value.casefold()
            )
        ]
        if any(value != expected for value in supplied):
            errors.append(f'Invalid optional AI attribution: expected Co-authored-by: {expected}.')
        if supplied.count(expected) > 1:
            errors.append(f'Duplicate optional AI attribution: Co-authored-by: {expected}.')
    return errors


def _current_author_email() -> str:
    ident = _run_git(['var', 'GIT_AUTHOR_IDENT']).stdout.strip()
    match = re.search(r'<([^<>]+)>', ident)
    if not match:
        raise AttributionError(f'Could not determine Git author email from GIT_AUTHOR_IDENT: {ident}')
    return match.group(1)


def _normalize_trailer_block(message: str) -> str:
    """Collapse legacy blank-separated trailing trailers into one Git trailer block."""
    lines = message.splitlines()
    end = len(lines)
    while end and not lines[end - 1].strip():
        end -= 1

    start = end
    found_trailer = False
    while start:
        line = lines[start - 1]
        match = _TRAILER_LINE.fullmatch(line)
        if match and match.group(1).casefold() in _KNOWN_TRAILER_KEYS:
            found_trailer = True
            start -= 1
        elif found_trailer and not line.strip():
            start -= 1
        else:
            break

    if not found_trailer:
        return message

    body = '\n'.join(lines[:start]).rstrip()
    trailer_lines = [line for line in lines[start:end] if line.strip()]
    normalized = f'{body}\n\n' + '\n'.join(trailer_lines)
    if message.endswith(('\n', '\r')):
        normalized += '\n'
    return normalized


def prepare_message(message_path: Path, *, ai_used: bool = False) -> bool:
    """Add required trailers if the current Git author is the configured primary author."""
    config = load_config()
    message = message_path.read_text(encoding='utf-8')
    if _current_author_email().casefold() != config['primary_author']['email'].strip().casefold():
        return False

    message = _normalize_trailer_block(message)
    include_ai = _ai_is_required(config) or ai_used
    trailers = _trailer_values(config, include_ai=include_ai)
    arguments = [
        'interpret-trailers',
        '--if-exists',
        'addIfDifferent',
        '--if-missing',
        'add',
    ]
    for key, value in trailers:
        arguments.extend(['--trailer', f'{key}: {value}'])
    result = _run_git(arguments, input_text=message)
    message_path.write_text(result.stdout, encoding='utf-8')
    return True


def _parse_trailers(message: str) -> list[tuple[str, str]]:
    normalized = _normalize_trailer_block(message)
    parsed = _run_git(['interpret-trailers', '--parse'], input_text=normalized).stdout
    trailers: list[tuple[str, str]] = []
    for line in parsed.splitlines():
        if ':' not in line:
            continue
        key, value = line.split(':', 1)
        trailers.append((key.strip(), value.strip()))
    return trailers


def _format_error(key: str, value: str) -> str | None:
    if not _TRAILER_KEY.fullmatch(key):
        return f'Malformed trailer key: {key!r}.'
    if not value:
        return f'Malformed {key} trailer: value is empty.'
    if key.casefold() == 'co-authored-by':
        match = re.fullmatch(r'(.+?)\s+<([^<>]+)>', value)
        if not match or not match.group(1).strip() or not _EMAIL.fullmatch(match.group(2)):
            return f'Malformed Co-authored-by trailer: {value!r}; expected Name <email>.'
    elif key.casefold() in {'organization', 'team'}:
        match = re.fullmatch(r'(.+?)\s+<([^<>]+)>', value)
        if not match or not match.group(1).strip():
            return f'Malformed {key} trailer: {value!r}; expected Name <URL>.'
        parsed_url = urlsplit(match.group(2))
        if parsed_url.scheme not in {'http', 'https'} or not parsed_url.netloc:
            return f'Malformed {key} trailer: {value!r}; expected an HTTP(S) URL.'
    return None


def validate_message(
    message: str,
    config: dict[str, Any],
    *,
    include_ai: bool | None = None,
) -> list[str]:
    """Return trailer validation errors; additional well-formed trailers are allowed."""
    trailers = _parse_trailers(message)
    errors = [error for key, value in trailers if (error := _format_error(key, value))]
    required_ai = _ai_is_required(config) if include_ai is None else include_ai
    expected = _trailer_values(config, include_ai=required_ai)

    # Under when-used policy, an AI trailer is optional, but never silently accept
    # a malformed or incorrect value if one was supplied.
    for key, value in expected:
        matches = [
            trailer_value
            for trailer_key, trailer_value in trailers
            if trailer_key.casefold() == key.casefold() and trailer_value == value
        ]
        if not matches:
            errors.append(f'Missing required trailer: {key}: {value}')
        elif len(matches) > 1:
            errors.append(f'Duplicate required trailer: {key}: {value}')

    if config['ai_coauthor'] == 'when-used' and not required_ai:
        errors.extend(_validate_optional_ai(trailers, config))
    return errors


def check_message(message_path: Path) -> list[str]:
    """Validate a message for the current Git author, leaving other authors alone."""
    config = load_config()
    if _current_author_email().casefold() != config['primary_author']['email'].strip().casefold():
        return []
    return validate_message(message_path.read_text(encoding='utf-8'), config)


def _is_ancestor(ancestor: str, descendant: str) -> bool:
    result = _run_git(
        ['merge-base', '--is-ancestor', ancestor, descendant],
        check=False,
    )
    if result.returncode == 0:
        return True
    if result.returncode == 1:
        return False
    detail = result.stderr.strip()
    raise AttributionError(
        f'Cannot verify ancestry of {ancestor} and {descendant}'
        + (f': {detail}' if detail else '')
    )


def _resolve_commit(revision: str, label: str) -> str:
    result = _run_git(['rev-parse', '--verify', f'{revision}^{{commit}}'], check=False)
    if result.returncode:
        raise AttributionError(f'Invalid {label} commit {revision!r}: {result.stderr.strip()}')
    return result.stdout.strip()


def check_range(base: str, head: str) -> list[str]:
    """Validate primary-authored commits after the configured policy baseline."""
    config = load_config()
    baseline = _resolve_commit(config['enforcement_base'], 'configured enforcement_base')
    base_commit = _resolve_commit(base, '--base')
    head_commit = _resolve_commit(head, '--head')

    if not _is_ancestor(baseline, head_commit):
        raise AttributionError(
            f'Configured enforcement_base {baseline} is not an ancestor of --head {head_commit}; '
            'set enforcement_base to a commit on this history.'
        )
    if not _is_ancestor(base_commit, head_commit):
        raise AttributionError(f'--base {base_commit} is not an ancestor of --head {head_commit}.')

    # Do not retroactively police commits before the policy cutoff. For a PR whose
    # base predates the cutoff, start at the configured baseline instead.
    start = base_commit if _is_ancestor(baseline, base_commit) else baseline
    commits = _run_git(['rev-list', '--reverse', f'{start}..{head_commit}']).stdout.splitlines()
    errors: list[str] = []
    for commit in commits:
        details = _run_git(['show', '-s', '--format=%ae%n%B', commit]).stdout
        author_email, separator, message = details.partition('\n')
        if not separator:
            raise AttributionError(f'Could not read author and message for commit {commit}.')
        if author_email.strip().casefold() != config['primary_author']['email'].strip().casefold():
            continue
        for error in validate_message(message, config):
            errors.append(f'{commit[:12]}: {error}')
    return errors


def check_pr_description(body_path: Path, *, author_login: str) -> list[str]:
    """Validate a maintainer-authored PR body used for squash commits."""
    config = load_config()
    if not author_login.strip():
        raise AttributionError('The pull request author login must not be empty.')
    if author_login.strip().casefold() != config['primary_author']['login'].strip().casefold():
        return []

    message = body_path.read_text(encoding='utf-8')
    if config['ai_coauthor'] == 'always':
        return validate_message(message, config, include_ai=True)

    # The AI co-author is not mandatory for a PR description under when-used,
    # but validate it when present, as well as all non-AI mandatory trailers.
    errors = validate_message(message, config, include_ai=False)
    if config['ai_coauthor'] == 'when-used':
        errors.extend(_validate_optional_ai(_parse_trailers(message), config))
    return errors


def _message_argument(parser: argparse.ArgumentParser, option: str, help_text: str) -> None:
    parser.add_argument(option, required=True, metavar='PATH', help=help_text)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)

    prepare = commands.add_parser('prepare', help='append required trailers to a commit message')
    _message_argument(prepare, '--message-file', 'commit message file')
    prepare.add_argument('--ai-used', action='store_true', help='include the AI co-author if policy permits')

    check = commands.add_parser('check-message', help='validate a commit message')
    _message_argument(check, '--message-file', 'commit message file')

    check_range_parser = commands.add_parser('check-range', help='validate primary-authored commits')
    check_range_parser.add_argument('--base', required=True, metavar='SHA', help='PR range base commit')
    check_range_parser.add_argument('--head', required=True, metavar='SHA', help='PR range head commit')

    pr = commands.add_parser(
        'check-pr-description',
        help='validate attribution trailers in a pull request body',
    )
    _message_argument(pr, '--body-file', 'pull request body file')
    pr.add_argument(
        '--author-login',
        required=True,
        help='GitHub login that opened the pull request',
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == 'prepare':
            prepare_message(Path(args.message_file), ai_used=args.ai_used)
            return 0
        if args.command == 'check-message':
            errors = check_message(Path(args.message_file))
        elif args.command == 'check-range':
            errors = check_range(args.base, args.head)
        else:
            errors = check_pr_description(Path(args.body_file), author_login=args.author_login)
        if errors:
            for error in errors:
                print(error, file=sys.stderr)
            return 1
        return 0
    except (AttributionError, OSError, UnicodeError) as exc:
        print(f'Commit attribution error: {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
