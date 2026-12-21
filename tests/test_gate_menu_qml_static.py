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

"""Static guards for QML mistakes that only surface at load time.

Run 46691730716 found `MenuTile.qml:21:5: Cannot override FINAL property`
in the live session: a custom `property string locale` on a Button clashed
with Qt Quick Controls' own Control.locale, so the tile component failed to
load. Nothing on this Windows host can parse QML, so the check that would
have caught it is a plain text rule.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

QML_DIR = Path('shell/gate-menu/plasmoid/io.gateos.menu/contents/ui')
QML_FILES = sorted(QML_DIR.rglob('*.qml'))

# Properties of QtQuick.Controls 2.15 Control / AbstractButton (and of Item for
# the first group) that a component must not redeclare. Several are FINAL and
# produce a hard load error; the rest silently shadow the base property, which
# is a bug of its own.
RESERVED = {
    # Control
    'locale', 'font', 'palette', 'padding', 'topPadding', 'bottomPadding',
    'leftPadding', 'rightPadding', 'horizontalPadding', 'verticalPadding',
    'spacing', 'mirrored', 'hovered', 'hoverEnabled', 'wheelEnabled',
    'background', 'contentItem', 'availableWidth', 'availableHeight',
    'focusPolicy', 'focusReason', 'visualFocus', 'inset', 'topInset',
    'bottomInset', 'leftInset', 'rightInset',
    # AbstractButton
    'text', 'icon', 'display', 'checkable', 'checked', 'down', 'pressed',
    'autoRepeat', 'autoExclusive', 'action', 'indicator',
    # Item
    'width', 'height', 'x', 'y', 'z', 'visible', 'enabled', 'opacity',
    'parent', 'children', 'state', 'states', 'clip', 'focus', 'scale',
    'rotation', 'anchors',
}

DECL = re.compile(r'^\s*(?:readonly\s+|required\s+|default\s+)*property\s+\S+\s+(\w+)', re.M)
SIGNAL_DECL = re.compile(r'^\s*signal\s+(\w+)\s*\(', re.M)


def test_there_are_qml_files_to_check():
    assert QML_FILES, f'no QML under {QML_DIR}'


def test_enter_button_does_not_assign_control_content_to_rectangle():
    source = (QML_DIR / 'gatemenu' / 'EnterButton.qml').read_text(encoding='utf-8')
    assert 'contentItem:' not in source
    assert 'id: contentLayout' in source
    assert 'anchors.fill: parent' in source
    assert 'contentLayout.implicitWidth' in source


def test_search_bar_host_binding_uses_its_exposed_text_property():
    search_bar = (QML_DIR / 'gatemenu' / 'SearchBar.qml').read_text(encoding='utf-8')
    gate_menu = (QML_DIR / 'gatemenu' / 'GateMenu.qml').read_text(encoding='utf-8')

    assert 'property alias searchText: input.text' in search_bar
    assert 'searchText: menu.searchQuery' in gate_menu
    assert 'query: menu.searchQuery' not in gate_menu


def test_optional_menu_header_estimate_is_safe_before_menu_loads():
    gate_menu = (QML_DIR / 'gatemenu' / 'GateMenu.qml').read_text(encoding='utf-8')

    assert 'var current = menu.current' in gate_menu
    assert 'var header = current ? current.header : null' in gate_menu
    assert 'var e = header ? header.estimate : null' in gate_menu
    assert 'if (!e) return ""' in gate_menu


def test_tile_long_press_enters_edit_mode_without_activating_the_tile():
    tile = (QML_DIR / 'gatemenu' / 'MenuTile.qml').read_text(encoding='utf-8')
    group = (QML_DIR / 'gatemenu' / 'GroupView.qml').read_text(encoding='utf-8')
    gate_menu = (QML_DIR / 'gatemenu' / 'GateMenu.qml').read_text(encoding='utf-8')

    assert 'onPressAndHold:' in tile
    assert 'if (holdHandled)' in tile
    assert 'signal tileLongPressed(var tile)' in group
    assert 'menu.startEdit()' in gate_menu


def test_repeater_keyboard_navigation_binds_delegate_indices_explicitly():
    group = (QML_DIR / 'gatemenu' / 'GroupView.qml').read_text(encoding='utf-8')

    assert group.count('required property int index') == 2
    assert 'KeyNavigation.up: index - cols' in group
    assert 'KeyNavigation.left: {' in group


def test_optional_section_fields_are_safe_qt_visible_and_text_values():
    sections = (QML_DIR / 'gatemenu' / 'SectionsView.qml').read_text(encoding='utf-8')
    gate_menu = (QML_DIR / 'gatemenu' / 'GateMenu.qml').read_text(encoding='utf-8')

    assert 'visible: !!(sec.sectionData && sec.sectionData.seeAll)' in sections
    assert 'visible: !!card.modelData.sub' in sections
    assert 'visible: !!(menu.current && menu.current.header && menu.current.header.subtitle)' in gate_menu
    assert 'visible: !!(menu.current && menu.current.header' in gate_menu


def test_provider_runtime_binding_uses_unambiguous_id_and_tile_icon_size():
    gate_menu = (QML_DIR / 'gatemenu' / 'GateMenu.qml').read_text(encoding='utf-8')
    tile = (QML_DIR / 'gatemenu' / 'MenuTile.qml').read_text(encoding='utf-8')

    assert 'id: providerRuntimeObject' in gate_menu
    assert 'providerRuntime: providerRuntimeObject' in gate_menu
    assert 'providerRuntime: providerRuntime\n' not in gate_menu
    assert 'icon.width: iconSize' in tile
    assert 'icon.height: iconSize' in tile


def test_compact_launcher_opens_menu_on_upward_swipe_and_keeps_tap_toggle():
    host = (QML_DIR / 'main.qml').read_text(encoding='utf-8')

    assert 'implicitWidth: 48' in host
    assert 'Plasmoid.globalShortcut = "Meta+Alt+G"' in host
    assert 'Plasmoid.globalShortcut: ' not in host  # a binding cannot load on Plasma 5.27
    assert 'gestureStartY - mouse.y >= 24' in host
    assert 'root.menuOpen = true' in host
    assert 'onCanceled: gestureOpened = false' in host
    assert 'root.menuOpen = !root.menuOpen' in host


@pytest.mark.parametrize('path', QML_FILES, ids=lambda p: p.name)
def test_no_property_shadows_a_qt_quick_controls_property(path: Path):
    declared = DECL.findall(path.read_text(encoding='utf-8'))
    clashes = sorted(set(declared) & RESERVED)
    assert not clashes, f'{path.name} redeclares reserved properties: {clashes}'


@pytest.mark.parametrize('path', QML_FILES, ids=lambda p: p.name)
def test_no_signal_redeclares_a_property_change_signal(path: Path):
    source = path.read_text(encoding='utf-8')
    property_change_signals = {f'{name}Changed' for name in DECL.findall(source)}
    duplicate_signals = sorted(set(SIGNAL_DECL.findall(source)) & property_change_signals)
    assert not duplicate_signals, (
        f'{path.name} redeclares generated property change signals: {duplicate_signals}'
    )


@pytest.mark.parametrize('path', QML_FILES, ids=lambda p: p.name)
def test_imports_are_versioned_for_qt5(path: Path):
    """Qt 5.15 resolves unversioned module imports unreliably."""
    for line in path.read_text(encoding='utf-8').splitlines():
        m = re.match(r'^\s*import\s+([A-Za-z][\w.]*)\s*(\S*)', line)
        if m:
            assert re.match(r'^\d+\.\d+$', m.group(2)), f'{path.name}: unversioned import: {line.strip()}'
