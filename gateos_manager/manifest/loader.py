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

"""Environment manifest loading & validation."""
from __future__ import annotations

import importlib.resources as pkg_resources
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import jsonschema
import yaml

from gateos_manager.security import validate_security_manifest


@dataclass
class ManifestValidationError(Exception):
    message: str
    def __str__(self) -> str:  # pragma: no cover - trivial
        return self.message


SUPPORTED_SCHEMA_VERSIONS = ["2.0", "1.0", "0.2.0"]  # 2.0 adds spec.components (upstream-untouched); 0.2.0 adds allowlistRef + networkNamespace

# Regex matching a valid image digest pin: <name>@sha256:<hex64>
_DIGEST_RE = re.compile(r".+@sha256:[a-fA-F0-9]{64}$")


def display_name(manifest: dict[str, Any]) -> str:
    """Return the environment's display name.

    Prefers the additive ``metadata.brand`` field and falls back to
    ``metadata.name`` (then ``name``) so manifests without a brand keep working.
    """
    meta = manifest.get("metadata") or {}
    brand = meta.get("brand")
    if isinstance(brand, str) and brand.strip():
        return brand.strip()
    return str(meta.get("name") or manifest.get("name") or "unknown")


def _check_digest_pins(data: dict[str, Any]) -> list[str]:
    """Return a list of unpinned image warnings (Phase 13.3 supply chain).

    Iterates over ``spec.containers[].image`` fields. Any image that does not
    include an ``@sha256:<hex>`` digest is flagged as a warning.  The manifest
    is not rejected — callers decide whether to treat warnings as errors.
    """
    warnings: list[str] = []
    containers = (data.get("spec") or {}).get("containers") or []
    for ctr in containers:
        image = ctr.get("image", "")
        if image and not _DIGEST_RE.match(image):
            warnings.append(
                f"container '{ctr.get('name', '?')}' image '{image}' "
                f"is not digest-pinned (use image@sha256:<hex> to pin)"
            )
    return warnings


def _migrate_v1_to_v02(data: dict[str, Any]) -> dict[str, Any]:
    """Migrate a v1.0 manifest to v0.2.0 shape (non-destructive).

    - Sets schemaVersion to "0.2.0"
    - Preserves all existing fields unchanged
    """
    data = dict(data)
    data["schemaVersion"] = "0.2.0"
    return data


def _resolve_schema(version: str | None, explicit_path: Path) -> Path:
    """Resolve schema path by version.

    Order:
      1. If explicit_path exists, use it.
      2. If version provided & packaged schema exists under resources, load it.
      3. Fallback: explicit_path (error if missing).
    """
    if explicit_path.exists():
        return explicit_path
    if version:
        if version not in SUPPORTED_SCHEMA_VERSIONS:
            raise ManifestValidationError(f"Unsupported manifest schemaVersion '{version}' (supported: {SUPPORTED_SCHEMA_VERSIONS})")
        # Attempt to load packaged schema (gateos_manager.manifest.schemas.environment-manifest-v{version}.yaml)
        resource_name = f"environment-manifest-v{version}.yaml"
        try:  # pragma: no cover - packaging dependent
            data = pkg_resources.files(__package__).joinpath("schemas").joinpath(resource_name)
            if data.is_file():
                return Path(str(data))
        except Exception:  # pragma: no cover
            pass
    # Last resort: raise if path not found
    raise ManifestValidationError(f"Schema not found: {explicit_path}")


def load_manifest(
    path: Path,
    schema_path: Path,
    auto_migrate: bool = False,
    require_digest_pins: bool | None = None,
) -> dict[str, Any]:
    """Load and validate a manifest against a schema (with version negotiation).

    The manifest may declare ``schemaVersion`` at top-level or under
    ``environment.schemaVersion``.  If present we attempt to map to an internal
    packaged schema; otherwise ``schema_path`` is used.

    Args:
        path: Path to the manifest YAML file.
        schema_path: Fallback schema path when version cannot be resolved.
        auto_migrate: If True, silently migrate v1.0 manifests to v0.2.0 shape
            before validation (adds missing allowlistRef / networkNamespace).
    """
    if not path.exists():  # noqa: SIM108 clarity
        raise ManifestValidationError(f"Manifest not found: {path}")

    try:
        # Support multi-document YAML (use first document) for flexibility
        data_docs = list(yaml.safe_load_all(path.read_text()))
        data = (data_docs[0] if data_docs else {}) or {}

        # Determine declared schema version (top-level or nested)
        declared_version = data.get("schemaVersion") or data.get("environment", {}).get("schemaVersion")
        if declared_version and declared_version not in SUPPORTED_SCHEMA_VERSIONS:
            raise ManifestValidationError(f"Unsupported manifest schemaVersion '{declared_version}' (supported: {SUPPORTED_SCHEMA_VERSIONS})")

        # Migration: v1.0 → v0.2.0 when requested
        if auto_migrate and declared_version == "1.0":
            data = _migrate_v1_to_v02(data)
            declared_version = "0.2.0"
            # After migration use the packaged v0.2.0 schema, ignoring the
            # caller-supplied schema_path which may point at v1.0.
            schema_path = Path(
                str(
                    pkg_resources.files(__package__)
                    .joinpath("schemas")
                    .joinpath("environment-manifest-v0.2.0.yaml")
                )
            )

        # Resolve schema path (may raise if unsupported / missing)
        resolved_schema_path = (
            _resolve_schema(declared_version, schema_path)
            if declared_version
            else (schema_path if schema_path.exists() else schema_path)
        )

        schema_docs = list(yaml.safe_load_all(resolved_schema_path.read_text()))
        schema = (schema_docs[0] if schema_docs else {}) or {}

        jsonschema.validate(data, schema)

        # Security policy pass (wrap to unify error type)
        try:
            validate_security_manifest(data)
        except Exception as e:  # pragma: no cover - ensures error path caught upstream
            raise ManifestValidationError(str(e)) from e

        # Phase 13.3 — warn by default; secure/release mode can reject tags.
        pin_warnings = _check_digest_pins(data)
        if pin_warnings:
            if require_digest_pins is None:
                require_digest_pins = os.getenv("GATEOS_REQUIRE_DIGESTS") == "1"
            if require_digest_pins:
                raise ManifestValidationError("digest pin required: " + "; ".join(pin_warnings))
            data.setdefault("_warnings", []).extend(pin_warnings)

        return data
    except jsonschema.ValidationError as e:  # pragma: no cover - formatting
        raise ManifestValidationError(f"schema validation error: {e.message}") from e
    except yaml.YAMLError as e:  # pragma: no cover
        raise ManifestValidationError(f"YAML parse error: {e}") from e
