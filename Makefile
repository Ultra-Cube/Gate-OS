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

# Gate-OS Makefile
# Usage: make <target>
# Requires: Python 3.10+, virtualenv, Ubuntu 22.04+

PYTHON   := python3
VENV     := .venv
ACTIVATE := source $(VENV)/bin/activate
PIP      := $(VENV)/bin/pip
PYTEST   := $(VENV)/bin/pytest
GATEOS   := $(VENV)/bin/gateos
RUFF     := $(VENV)/bin/ruff
MKDOCS   := $(VENV)/bin/mkdocs
ISO      ?= $(firstword $(wildcard dist/iso/*.iso))

.PHONY: all setup test test-cov test-v lint lint-fix validate api token docs iso iso-check qemu-boot qemu-boot-uefi check clean help

## Default
all: help

## ── Setup ──────────────────────────────────────────────────────────────────
setup: ## Create venv and install all dev dependencies
	@echo "[Gate-OS] Setting up development environment..."
	$(PYTHON) -m venv $(VENV)
	$(PIP) install --upgrade pip
	$(PIP) install -e ".[dev,docs]"
	@echo "[Gate-OS] Done! Activate with: source $(VENV)/bin/activate"

## ── Testing ─────────────────────────────────────────────────────────────────
test: ## Run all tests
	$(PYTEST) tests/ -q

test-cov: ## Run tests with coverage report
	$(PYTEST) tests/ --cov=gateos_manager --cov-report=term-missing -q

test-v: ## Run tests (verbose)
	$(PYTEST) tests/ -v

## ── Linting ─────────────────────────────────────────────────────────────────
lint: ## Run ruff linter (check only)
	$(RUFF) check gateos_manager

lint-fix: ## Run ruff linter (auto-fix)
	$(RUFF) check --fix gateos_manager
	$(RUFF) format gateos_manager

## ── Manifest ─────────────────────────────────────────────────────────────────
validate: ## Validate all example environment manifests
	$(GATEOS) validate examples/environments/*.yaml \
		--schema docs/architecture/schemas/environment-manifest.schema.yaml

## ── API ─────────────────────────────────────────────────────────────────────
api: ## Start the Gate-OS Control API locally (port 8088)
	$(GATEOS) api --host 127.0.0.1 --port 8088

token: ## Generate a new API token
	$(GATEOS) gen-token --length 40

## ── Documentation and image evidence ──────────────────────────────────────
docs: ## Build MkDocs documentation strictly (requires docs toolchain)
	@test -x $(MKDOCS) || (echo "MkDocs is unavailable; run make setup or install the docs toolchain" >&2; exit 2)
	$(MKDOCS) build --strict --site-dir site

iso-check: ## Validate the live-build tree (fast, no root, no network)
	bash iso/preflight.sh --verbose

iso: ## Build the Gate-OS ISO with live-build (needs root, ~20 GiB scratch, Linux)
	@test "$$(id -u)" = "0" || (echo "make iso needs root: live-build bootstraps a chroot. Use: sudo make iso" >&2; exit 3)
	@command -v lb >/dev/null 2>&1 || (echo "live-build is missing: sudo apt-get install live-build debootstrap squashfs-tools xorriso isolinux syslinux-common syslinux-utils mtools dosfstools grub-pc-bin grub-efi-amd64-bin librsvg2-bin" >&2; exit 4)
	@grep -qi microsoft /proc/version 2>/dev/null && echo "WARNING: WSL detected. Loop devices and chroots are unreliable here; prefer CI or a Linux VM (docs/BUILDING.md)." >&2 || true
	bash iso/build.sh --output dist/iso

qemu-boot: ## Prove an ISO boots (BIOS). ISO=path/to/image.iso
	@test -n "$(ISO)" || (echo "No ISO found; pass ISO=path/to/image.iso" >&2; exit 2)
	@command -v qemu-system-x86_64 >/dev/null 2>&1 || (echo "qemu-system-x86_64 is missing: sudo apt-get install qemu-system-x86" >&2; exit 4)
	bash scripts/qemu-boot-test.sh "$(ISO)" --bios $(QEMU_ARGS)

qemu-boot-uefi: ## Prove an ISO boots (UEFI/OVMF). ISO=path/to/image.iso
	@test -n "$(ISO)" || (echo "No ISO found; pass ISO=path/to/image.iso" >&2; exit 2)
	@command -v qemu-system-x86_64 >/dev/null 2>&1 || (echo "qemu-system-x86_64 is missing: sudo apt-get install qemu-system-x86" >&2; exit 4)
	@test -f /usr/share/OVMF/OVMF_CODE_4M.fd -o -f /usr/share/OVMF/OVMF_CODE.fd || (echo "OVMF is missing: sudo apt-get install ovmf" >&2; exit 4)
	bash scripts/qemu-boot-test.sh "$(ISO)" --uefi $(QEMU_ARGS)

## ── Dev check ────────────────────────────────────────────────────────────────
check: lint validate test ## Run full dev-check (lint + validate + tests)

## ── Cleanup ──────────────────────────────────────────────────────────────────
clean: ## Remove venv, caches, build artifacts
	rm -rf $(VENV) __pycache__ .pytest_cache .ruff_cache htmlcov .coverage
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -name "*.pyc" -delete 2>/dev/null || true

## ── Help ─────────────────────────────────────────────────────────────────────
help: ## Show this help message
	@echo ""
	@echo "  Gate-OS — Available make targets:"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'
	@echo ""
