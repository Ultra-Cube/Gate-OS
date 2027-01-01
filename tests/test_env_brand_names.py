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

"""Brand names are an additive field; ids, dirs and `name` values are unchanged."""
from __future__ import annotations

import json
from pathlib import Path

import jsonschema
import pytest
import yaml

from gateos_manager.manifest.loader import display_name, load_manifest

BRANDS = {
    'everyday': ('everyday', 'Stream-Everyday-Environment'),
    'gaming': ('gaming', 'StickBox-Gaming-Environment'),
    'dev': ('development', 'Lab-Development-Environment'),
    'design': ('design', 'Studio-Design-Environment'),
    # Intentionally no hyphen between StageHub and Media (owner-specified).
    'media': ('media', 'StageHubMedia-Environment'),
    'security': ('security', 'Sentinel-Security-Environment'),
    'business': ('business', 'Office-Business-Environment'),
}
SCHEMA = Path('docs/architecture/schemas/environment-manifest.schema.yaml')


@pytest.mark.parametrize('env', BRANDS)
def test_manifest_brand_and_name_unchanged(env):
    data = load_manifest(Path(f'examples/environments/{env}.yaml'), SCHEMA)
    assert data['metadata']['name'] == env
    assert data['metadata']['brand'] == BRANDS[env][1]
    assert display_name(data) == BRANDS[env][1]


@pytest.mark.parametrize('env', BRANDS)
def test_menu_brand_matches_and_validates(env):
    menu_dir, brand = BRANDS[env]
    menu = json.loads(Path(f'menus/{menu_dir}/menu.json').read_text(encoding='utf-8'))
    schema = json.loads(Path('schemas/menu.schema.json').read_text(encoding='utf-8'))
    jsonschema.validate(menu, schema)
    assert menu['environment'] == env
    assert menu['meta']['brand'] == brand
    assert menu['meta']['title']['en']  # old title kept


def test_media_brand_has_no_hyphen_after_stagehub():
    assert BRANDS['media'][1] == 'StageHubMedia-Environment'


def test_display_name_falls_back_without_brand():
    assert display_name({'metadata': {'name': 'dev'}}) == 'dev'
    assert display_name({'metadata': {'name': 'dev', 'brand': '  '}}) == 'dev'
    assert display_name({'name': 'x'}) == 'x'


@pytest.mark.parametrize('f', ['v0.2.0', 'v1.0', 'v2'])
def test_packaged_schemas_declare_brand(f):
    p = Path(f'gateos_manager/manifest/schemas/environment-manifest-{f}.yaml')
    schema = yaml.safe_load(p.read_text(encoding='utf-8'))
    assert schema['properties']['metadata']['properties']['brand']['type'] == 'string'


def test_menu_schema_brand_optional():
    schema = json.loads(Path('schemas/menu.schema.json').read_text(encoding='utf-8'))
    assert 'brand' in schema['properties']['meta']['properties']
    assert 'brand' not in schema['properties']['meta']['required']
