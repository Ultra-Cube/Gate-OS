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

"""Menu UX settings: env_tap_behavior, update badge, Super key launcher (P5-20, N8-05, P5-11)."""

from __future__ import annotations

import copy
import json
import re
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
PLASMOID = ROOT / 'shell/gate-menu/plasmoid/io.gateos.menu'
UI = PLASMOID / 'contents/ui/gatemenu'
SEED = ROOT / 'iso/config/includes.chroot/usr/share/gateos/gate-menu-seed.sh'
KWINRC = ROOT / 'iso/config/includes.chroot/etc/xdg/kwinrc'
SCHEMA = json.loads((ROOT / 'schemas/menu.schema.json').read_text(encoding='utf-8'))
EVERYDAY = json.loads((ROOT / 'menus/everyday/menu.json').read_text(encoding='utf-8'))


def _read(name: str) -> str:
    return (UI / name).read_text(encoding='utf-8')


def _errors(doc: dict) -> list[str]:
    return sorted(e.message for e in Draft202012Validator(SCHEMA).iter_errors(doc))


# ---- P5-20 / P6-07: env_tap_behavior -------------------------------------------
def test_menus_without_settings_stay_valid_and_default_is_browse() -> None:
    assert 'settings' not in EVERYDAY
    assert _errors(EVERYDAY) == []
    prop = SCHEMA['properties']['settings']['properties']['env_tap_behavior']
    assert prop['default'] == 'browse'


@pytest.mark.parametrize('value', ['browse', 'switch'])
def test_schema_accepts_both_env_tap_values(value: str) -> None:
    doc = copy.deepcopy(EVERYDAY)
    doc['settings'] = {'env_tap_behavior': value}
    assert _errors(doc) == []


@pytest.mark.parametrize('value', ['open', 'Switch', '', None, True, 1])
def test_schema_rejects_other_env_tap_values(value: object) -> None:
    doc = copy.deepcopy(EVERYDAY)
    doc['settings'] = {'env_tap_behavior': value}
    assert _errors(doc) != []


def test_schema_rejects_unknown_settings_key() -> None:
    doc = copy.deepcopy(EVERYDAY)
    doc['settings'] = {'env_tap_behaviour': 'switch'}
    assert _errors(doc) != []


def test_sidebar_selection_behavior_stays_browse_only() -> None:
    doc = copy.deepcopy(EVERYDAY)
    doc['sidebar']['selectionBehavior'] = 'switch'
    assert _errors(doc) != []


def test_gate_menu_has_both_env_tap_branches() -> None:
    src = _read('GateMenu.qml')
    assert 'readonly property string envTapBehavior' in src
    assert 'm.settings.env_tap_behavior' in src
    assert 'v === "switch" ? "switch" : "browse"' in src
    assert 'function tapEnvironment(envId)' in src
    assert 'envTapBehavior !== "switch"' in src  # browse branch returns early
    body = src.split('function tapEnvironment(envId)', 1)[1].split('\n    }\n', 1)[0]
    assert 'selectEnvironment(envId)' in body
    assert 'gotoEnvironment()' in body  # switch branch uses the confirmation flow
    assert 'onEnvironmentSelected: function (envId) { menu.tapEnvironment(envId) }' in src


def test_switch_branch_never_bypasses_confirmation() -> None:
    src = _read('GateMenu.qml')
    body = src.split('function tapEnvironment(envId)', 1)[1].split('\n    }\n', 1)[0]
    assert 'switchEnvironment' not in body
    goto = src.split('function gotoEnvironment()', 1)[1].split('\n    }\n', 1)[0]
    assert 'phase = "confirming"' in goto


# ---- N8-05: update badge ---------------------------------------------------------
def test_control_api_client_reads_update_status() -> None:
    src = _read('ControlApiClient.qml')
    assert 'signal updateStatusReceived(bool badge, string version)' in src
    assert 'function getUpdateStatus()' in src
    assert '_get("/update/status"' in src
    assert 'body.badge === true' in src


def test_update_status_is_polled_on_open_not_on_a_timer() -> None:
    src = _read('GateMenu.qml')
    assert 'onVisibleChanged:' in src
    assert 'api.getUpdateStatus()' in src
    assert 'Timer' not in src
    assert 'Timer' not in _read('ControlApiClient.qml')


def test_bottom_region_shows_badge_and_emits_update_open() -> None:
    bottom = _read('BottomRegion.qml')
    assert 'visible: region.updateBadge' in bottom
    assert 'signal updateClicked()' in bottom
    menu = _read('GateMenu.qml')
    assert 'menu.actionRequested("update-open", menu.updateVersion)' in menu
    assert 'menu.chrome("updateAvailable")' in menu


def test_update_strings_have_english_and_arabic() -> None:
    src = _read('L10n.js')
    for key in ('updateAvailable', 'updateAvailableVersion'):
        m = re.search(rf'{key}: \{{en: \"([^\"]+)\", ar: \"([^\"]+)\"\}}', src)
        assert m, key
        assert re.search(r'[\u0600-\u06FF]', m.group(2))
    assert 'native review' in src


# ---- P5-11: Super key ----------------------------------------------------------------
def test_plasmoid_provides_launchermenu() -> None:
    meta = json.loads((PLASMOID / 'metadata.json').read_text(encoding='utf-8'))
    assert 'org.kde.plasma.launchermenu' in meta['X-Plasma-Provides']


def test_kwinrc_default_routes_meta_to_launcher_menu() -> None:
    text = KWINRC.read_text(encoding='utf-8')
    assert '[ModifierOnlyShortcuts]' in text
    assert 'Meta=org.kde.plasmashell,/PlasmaShell,org.kde.PlasmaShell,activateLauncherMenu' in text
    assert '\r' not in text
    assert '[UCUBETECH-COPYRIGHT]' in text


def test_seed_script_removes_kickoff_only_after_gate_menu_exists() -> None:
    text = SEED.read_text(encoding='utf-8')
    assert 'org.kde.plasma.kickoff' in text
    assert text.index('if (menu) {') < text.index('org.kde.plasma.kickoff')
    assert '.remove()' in text
    # the existing behaviour is intact
    assert 'menu.globalShortcut' in text
    assert 'MARKER="${STATE_DIR}/gate-menu-seeded"' in text
    assert '[ -f "$MARKER" ] && exit 0' in text
    assert ': > "$MARKER"' in text


def test_seed_script_always_exits_zero() -> None:
    lines = [ln.strip() for ln in SEED.read_text(encoding='utf-8').splitlines()]
    code = [ln for ln in lines if ln.startswith(('exit ', 'return '))]
    assert code and all(ln == 'exit 0' for ln in code)
    assert lines[-1] == 'exit 0'
    assert 'set -e' not in ' '.join(lines)
