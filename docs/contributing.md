<!--
╔══════════════════════════════════════════════════════════════════════════╗
║                                                                          ║
║   ██████╗  █████╗ ████████╗███████╗     ██████╗ ███████╗                 ║
║  ██╔════╝ ██╔══██╗╚══██╔══╝██╔════╝    ██╔═══██╗██╔════╝                 ║
║  ██║  ███╗███████║   ██║   █████╗      ██║   ██║███████╗                 ║
║  ██║   ██║██╔══██║   ██║   ██╔══╝      ██║   ██║╚════██║                 ║
║  ╚██████╔╝██║  ██║   ██║   ███████╗    ╚██████╔╝███████║                 ║
║   ╚═════╝ ╚═╝  ╚═╝   ╚═╝   ╚══════╝     ╚═════╝ ╚══════╝                 ║
║                                                                          ║
║ Project   : Gate OS — Modular Operating System                           ║
║ Developer : Ultra Cube Tech — ucubetech.com                              ║
║ Team      : Ultra Zone Team — ultra-zone.ucubetech.com                   ║
║ GitHub Org: github.com/Ultra-Cube                                        ║
║ Repository: github.com/Ultra-Cube/Gate-OS                                ║
║ Copyright : (c) Ultra Cube Tech — All rights reserved                    ║
║ [UCUBETECH-COPYRIGHT]                                                    ║
║                                                                          ║
╚══════════════════════════════════════════════════════════════════════════╝
-->

# Contributing to Gate-OS

Thank you for your interest in contributing to Gate-OS!

---

## Quick Start

```bash
git clone https://github.com/Ultra-Cube/Gate-OS.git
cd Gate-OS
make setup          # creates .venv + installs dev deps
source .venv/bin/activate
make test           # run all tests (last measured: 570 passed, 1 skipped)
make lint           # ruff
```

---

## Development Requirements

- Python 3.11+
- Linux (Ubuntu 22.04+ or Fedora 38+)
- `make` (GNU Make)
- `git`

Development dependencies are installed by `make setup`.

---

## Repository Structure

```text
Gate-OS/
├── gateos_manager/          # Core package
│   ├── api/                 # FastAPI control API + WebSocket
│   ├── containers/          # Container runtime abstraction
│   ├── manifest/            # Manifest loader + schema validator
│   ├── plugins/             # Plugin registry + entry-point discovery
│   ├── profile/             # Hardware profile (CPU, GPU, NIC)
│   ├── security/            # Signing, isolation, policy
│   ├── services/            # systemd service manager
│   ├── telemetry/           # OTLP, Prometheus
│   └── updater.py           # OTA update logic
├── examples/environments/   # Example environment manifests
├── tests/                   # pytest test suite
├── docs/                    # MkDocs documentation source
├── scripts/                 # Dev helper scripts
├── Makefile
└── pyproject.toml
```

---

## Testing

CI currently fails a build below **70%** coverage (`--cov-fail-under=70` in `.github/workflows/ci.yml`). Measured coverage was 92% on `gateos_manager`, `gateos_mcp` and `ultra_ai_mcp` before the latest changes. Please do not lower it.

```bash
make test                    # run all tests
make test-cov                # run tests with a coverage report
pytest tests/test_orchestrator.py -v   # run a specific test file
```

`make test-cov` prints a terminal coverage report with missing lines.

### Test Conventions

- Tests live in `tests/`; filename mirrors module: `test_<module>.py`
- Use `pytest` fixtures; mock external calls (`systemctl`, `podman`, HTTP) with `unittest.mock`
- Dry-run mode via `monkeypatch.setenv("GATEOS_CONTAINER_DRY_RUN", "1")` for integration tests

---

## Linting

```bash
make lint        # ruff (check only)
make lint-fix    # ruff auto-fix
```

Pre-commit hooks run lint + format automatically on `git commit`.

---

## Pull Request Process

1. **Fork** the repository and create a feature branch:

   ```bash
   git checkout -b feat/my-feature
   ```

2. **Write tests first** (TDD encouraged) — cover the happy path AND error cases.

3. **Ensure all checks pass**:

   ```bash
   make test && make lint
   ```

   Coverage must not drop below the CI gate (70%).

4. **Update documentation** if you add/change behaviour:
   - Add or update docs in `docs/`
   - Update `CHANGELOG.md` (Unreleased section)
   - Update `TODO.md` if resolving a planned item

5. **Open a Pull Request** with:
   - Clear title following Conventional Commits: `feat:`, `fix:`, `docs:`, `test:`
   - Description of what changed and why
   - Reference to any related issue: `Closes #123`

---

## Conventional Commits

We use [Conventional Commits](https://www.conventionalcommits.org/):

```text
feat(scope): short description
fix(scope): short description
docs(scope): short description
test(scope): short description
refactor(scope): short description
chore(scope): short description
```

Examples:

```text
feat(security): add Ed25519 manifest signing CLI
fix(containers): handle podman not found gracefully
docs(api): add WebSocket endpoint reference
test(updater): add apply_update schedule strategy tests
```

---

## Code Style

- **Python 3.11+** — use type hints on all public functions
- **ruff** for formatting + linting (config in `pyproject.toml`)
- **Docstrings**: Google style for public APIs; omit for private functions
- **No bare `except`** — always catch specific exceptions

---

## Adding a New Feature

1. Start with the module in `gateos_manager/`
2. Add tests in `tests/test_<module>.py`
3. Add CLI command in `gateos_manager/cli.py` if user-facing
4. Add REST endpoint in `gateos_manager/api/server.py` if API-facing
5. Add documentation in `docs/`
6. Update `CHANGELOG.md`

---

## Reporting Bugs

Open a GitHub Issue with:

- Gate-OS version (`gateos --version`)
- OS and Python version
- Steps to reproduce
- Expected vs actual behaviour
- Relevant logs (with `GATEOS_LOG_LEVEL=DEBUG`)

---

## Security Issues

Report security vulnerabilities via GitHub Security Advisories — **not** public issues.  
See [Security Overview](security/overview.md) for details.

---

## License

Gate-OS is licensed as described in the `LICENSE` file (`pyproject.toml` declares GPL-3.0-or-later). By contributing, you agree your contributions are licensed under the same terms.
