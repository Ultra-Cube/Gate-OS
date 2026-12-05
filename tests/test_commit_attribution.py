from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any

import pytest
import yaml

from scripts import check_commit_attribution as attribution

PRIMARY = {
    'login': 'maintainer',
    'name': 'Maintainer',
    'email': 'maintainer@example.org',
}
AI_AUTHOR = {
    'login': 'AI-Agent',
    'name': 'AI Agent',
    'email': 'ai-agent@example.org',
    'role': 'ai-agent',
}
ORGANIZATION = {
    'key': 'Organization',
    'name': 'Example Org',
    'url': 'https://example.org',
}


def _config(*, ai_policy: str = 'always') -> dict[str, Any]:
    return {
        'primary_author': PRIMARY,
        'co_authors': [AI_AUTHOR],
        'credits': [ORGANIZATION],
        'apply_when_author_email_matches_primary': True,
        'ai_coauthor': ai_policy,
        'enforcement_base': 'baseline',
    }


def _write_config(path: Path, config: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(config), encoding='utf-8')


def _git(repo: Path, *arguments: str) -> str:
    result = subprocess.run(
        ['git', *arguments],
        cwd=repo,
        check=True,
        capture_output=True,
        text=True,
        timeout=10,
    )
    return result.stdout.strip()


def _init_repo(repo: Path) -> str:
    _git(repo, 'init', '-b', 'main')
    _git(repo, 'config', 'user.name', 'Other Author')
    _git(repo, 'config', 'user.email', 'other@example.org')
    _git(repo, 'commit', '--allow-empty', '-m', 'old history')
    old_history = _git(repo, 'rev-parse', 'HEAD')
    _git(repo, 'commit', '--allow-empty', '-m', 'policy baseline')
    return old_history


def _commit(repo: Path, message: str, *, primary: bool = True) -> str:
    name = PRIMARY['name'] if primary else 'Other Author'
    email = PRIMARY['email'] if primary else 'other@example.org'
    _git(
        repo,
        '-c',
        f'user.name={name}',
        '-c',
        f'user.email={email}',
        'commit',
        '--allow-empty',
        '-m',
        message,
    )
    return _git(repo, 'rev-parse', 'HEAD')


def _valid_message() -> str:
    return (
        'feat: add feature\n\n'
        'Co-authored-by: AI Agent <ai-agent@example.org>\n'
        'Organization: Example Org <https://example.org>\n'
    )


def test_load_config_rejects_reserved_credit_key(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    config = _config()
    config['credits'] = [{'key': 'Co-Authored-By', 'name': 'Invalid', 'url': 'https://example.org'}]
    config_path = tmp_path / 'commit-identities.yml'
    _write_config(config_path, config)
    monkeypatch.setattr(attribution, 'CONFIG_PATH', config_path)

    with pytest.raises(attribution.AttributionError, match='reserved key'):
        attribution.load_config()


def test_prepare_message_is_idempotent_for_primary_author(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    repo = tmp_path / 'repo'
    repo.mkdir()
    _init_repo(repo)
    config_path = repo / '.github' / 'commit-identities.yml'
    _write_config(config_path, _config())
    message_path = repo / 'COMMIT_EDITMSG'
    message_path.write_text('feat: add feature\n', encoding='utf-8')
    monkeypatch.setattr(attribution, 'REPOSITORY_ROOT', repo)
    monkeypatch.setattr(attribution, 'CONFIG_PATH', config_path)
    monkeypatch.setattr(attribution, '_current_author_email', lambda: PRIMARY['email'])

    assert attribution.prepare_message(message_path)
    assert attribution.prepare_message(message_path)
    trailers = attribution._parse_trailers(message_path.read_text(encoding='utf-8'))
    assert trailers.count(('Co-authored-by', 'AI Agent <ai-agent@example.org>')) == 1
    assert trailers.count(('Organization', 'Example Org <https://example.org>')) == 1


def test_prepare_message_leaves_non_primary_author_untouched(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    config_path = tmp_path / 'commit-identities.yml'
    _write_config(config_path, _config())
    message_path = tmp_path / 'COMMIT_EDITMSG'
    original = 'feat: other contributor change\n'
    message_path.write_text(original, encoding='utf-8')
    monkeypatch.setattr(attribution, 'CONFIG_PATH', config_path)
    monkeypatch.setattr(attribution, '_current_author_email', lambda: 'other@example.org')

    assert not attribution.prepare_message(message_path)
    assert message_path.read_text(encoding='utf-8') == original


def test_when_used_policy_allows_missing_ai_and_rejects_wrong_ai(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    config = _config(ai_policy='when-used')
    config_path = tmp_path / 'commit-identities.yml'
    _write_config(config_path, config)
    monkeypatch.setattr(attribution, 'CONFIG_PATH', config_path)

    message = 'feat: add feature\n\nOrganization: Example Org <https://example.org>\n'
    assert attribution.validate_message(message, attribution.load_config()) == []

    wrong_ai = (
        message + 'Co-authored-by: AI Agent <wrong@example.org>\n'
    )
    errors = attribution.validate_message(wrong_ai, attribution.load_config())
    assert any('Invalid optional AI attribution' in error for error in errors)


def test_check_pr_description_requires_attribution(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    config_path = tmp_path / 'commit-identities.yml'
    _write_config(config_path, _config())
    body_path = tmp_path / 'pull-request.md'
    body_path.write_text('Adds a feature.\n', encoding='utf-8')
    monkeypatch.setattr(attribution, 'CONFIG_PATH', config_path)

    errors = attribution.check_pr_description(body_path)

    assert any(error.startswith('Missing required trailer:') for error in errors)
    body_path.write_text(_valid_message(), encoding='utf-8')
    assert attribution.check_pr_description(body_path) == []


def test_check_range_checks_primary_authored_commits_after_baseline(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    repo = tmp_path / 'repo'
    repo.mkdir()
    old_history = _init_repo(repo)
    baseline = _git(repo, 'rev-parse', 'HEAD')
    bad_primary_commit = _commit(repo, 'feat: missing attribution')
    config = _config()
    config['enforcement_base'] = baseline
    config_path = repo / '.github' / 'commit-identities.yml'
    _write_config(config_path, config)
    monkeypatch.setattr(attribution, 'REPOSITORY_ROOT', repo)
    monkeypatch.setattr(attribution, 'CONFIG_PATH', config_path)

    errors = attribution.check_range(old_history, bad_primary_commit)

    assert errors
    assert all(bad_primary_commit[:12] in error for error in errors)


def test_check_range_does_not_retroactively_check_before_baseline(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    repo = tmp_path / 'repo'
    repo.mkdir()
    _git(repo, 'init', '-b', 'main')
    _git(repo, 'config', 'user.name', PRIMARY['name'])
    _git(repo, 'config', 'user.email', PRIMARY['email'])
    _git(repo, 'commit', '--allow-empty', '-m', 'old primary commit without trailers')
    old_primary_commit = _git(repo, 'rev-parse', 'HEAD')
    _git(
        repo,
        '-c',
        'user.name=Other Author',
        '-c',
        'user.email=other@example.org',
        'commit',
        '--allow-empty',
        '-m',
        'policy baseline',
    )
    baseline = _git(repo, 'rev-parse', 'HEAD')
    config = _config()
    config['enforcement_base'] = baseline
    config_path = repo / '.github' / 'commit-identities.yml'
    _write_config(config_path, config)
    monkeypatch.setattr(attribution, 'REPOSITORY_ROOT', repo)
    monkeypatch.setattr(attribution, 'CONFIG_PATH', config_path)

    assert attribution.check_range(old_primary_commit, baseline) == []
