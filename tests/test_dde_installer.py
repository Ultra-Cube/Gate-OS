"""Tests for the fail-closed optional DDE installer."""
from __future__ import annotations

import subprocess
from pathlib import Path


def test_dde_installer_refuses_unverified_package_sources() -> None:
    repository = Path(__file__).resolve().parents[1]
    result = subprocess.run(
        ["bash", "scripts/install-dde.sh"],
        capture_output=True,
        check=False,
        cwd=repository,
        text=True,
        timeout=5,
    )

    assert result.returncode == 2
    assert "unsupported and untrusted" in result.stderr
    assert "intentionally makes no system changes" in result.stderr
