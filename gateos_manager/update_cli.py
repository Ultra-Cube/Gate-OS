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

"""``gateos update ...`` command group (check, status, download, apply, rollback, mode, choose, tick)."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from . import updater, updates

EXIT_OK = 0
EXIT_FAIL = 1
EXIT_OFFLINE = 2


def add_parser(sub: argparse._SubParsersAction) -> None:
    u = sub.add_parser(
        'update',
        help='Detect, stage, apply and roll back signed Gate-OS updates',
        description='Signed in-system updates. See docs/updates.md.',
    )
    us = u.add_subparsers(dest='ucmd', required=True)

    def cmd(name: str, help_: str) -> argparse.ArgumentParser:
        p = us.add_parser(name, help=help_)
        p.add_argument('--json', action='store_true', help='Machine-readable output')
        return p

    c = cmd('check', 'Fetch and verify the signed manifest; report availability and compatibility')
    c.add_argument('--channel', choices=updates.CHANNELS, default=None)
    c.add_argument('--manifest-url', default=None, help='Override the manifest URL (https only)')
    cmd('status', 'Show mode, last check, staged update and rollback availability (no network)')
    d = cmd('download', 'Download and verify the update into the staging directory')
    d.add_argument('--channel', choices=updates.CHANNELS, default=None)
    a = cmd('apply', 'Apply the staged update (verifies again first)')
    a.add_argument('--yes', action='store_true', help='Actually apply; without it only a plan is shown')
    a.add_argument('--at-boot', action='store_true', help='Boot-time safe point (auto mode only)')
    r = cmd('rollback', 'Return to the previous version')
    r.add_argument('--yes', action='store_true', help='Actually roll back')
    m = cmd('mode', 'Show or set the update mode (manual, notify, auto) and channel')
    m.add_argument('mode', nargs='?', choices=updates.MODES)
    m.add_argument('--channel', choices=updates.CHANNELS, default=None)
    ch = cmd('choose', 'Record your decision for one release')
    ch.add_argument('version')
    ch.add_argument('choice', choices=updates.CHOICES)
    cmd('tick', 'Periodic job used by gateos-update-check.timer')


def _emit(args: argparse.Namespace, payload: dict, text: str) -> None:
    print(json.dumps(payload, indent=2, sort_keys=True) if args.json else text)


def _format_check(res: updates.CheckResult) -> str:
    lines = [f'Status:        {res.status}']
    lines.append(f'Installed:     v{res.installed}   Channel: {res.channel}')
    if res.latest:
        lines.append(f'Latest:        v{res.latest}' + ('  (security fix)' if res.security_fix else ''))
    if res.compatible is not None:
        lines.append(f'Compatible:    {"yes" if res.compatible else "NO"}')
    if res.reason:
        lines.append(f'Detail:        {res.reason}')
    if res.signature_verified:
        lines.append(f'Signature:     verified ({res.key_fingerprint})')
    lines.append(f'Manifest:      {res.manifest_url}')
    lines.append(f'Releases page: {res.notes_url or res.release_page_url}')
    return '\n'.join(lines)


def run(args: argparse.Namespace) -> int:
    try:
        return _run(args)
    except updater.UpdateError as exc:
        if args.json:
            print(json.dumps({'error': str(exc)}))
        else:
            print(f'Update failed: {exc}', file=sys.stderr)
        return EXIT_FAIL


def _run(args: argparse.Namespace) -> int:
    cfg = updates.load_config()
    if getattr(args, 'channel', None) and args.ucmd in ('check', 'download'):
        cfg.channel = args.channel
    if getattr(args, 'manifest_url', None):
        cfg.manifest_url = args.manifest_url
    cmd = args.ucmd

    if cmd == 'check':
        res = updates.check(cfg)
        _emit(args, res.to_dict(), _format_check(res))
        if res.status == 'offline':
            return EXIT_OFFLINE
        return EXIT_FAIL if res.status in ('rejected', 'error') else EXIT_OK

    if cmd == 'status':
        st = updates.status(cfg)
        lines = [
            f'Installed: v{st["installed"]}   Mode: {st["mode"]}   Channel: {st["channel"]}',
            f'Manifest:  {st["manifest_url"]}',
            f'Releases:  {st["release_page_url"]}',
        ]
        if st['last_check']:
            lc = st['last_check']
            lines.append(f'Last check: {lc["checked_at"]} -> {lc["status"]}' + (f' (v{lc["latest"]})' if lc.get('latest') else ''))
        else:
            lines.append('Last check: never')
        if st['badge']:
            lines.append(f'Update available: v{st["notification"]["version"]}')
        if st['staged']:
            lines.append(f'Staged: v{st["staged"]["version"]} (apply with `gateos update apply --yes`)')
        lines.append(f'Rollback available: {"yes" if st["can_rollback"] else "no"}')
        _emit(args, st, '\n'.join(lines))
        return EXIT_OK

    if cmd == 'download':
        meta = updates.download(cfg)
        _emit(args, meta, f'Staged v{meta["version"]} in {meta["dir"]} (SHA-256 + signature verified)')
        return EXIT_OK

    if cmd == 'apply':
        if args.at_boot:
            out = updates.apply_at_boot(cfg)
            _emit(args, out, f'{out["action"]}: {out.get("reason", "")}'.rstrip(': '))
            return EXIT_OK
        staged = updates.staged_info()
        if not staged:
            raise updater.UpdateError('No staged update. Run `gateos update download` first')
        if not args.yes:
            _emit(
                args,
                {'dry_run': True, 'staged': staged},
                f'Dry run: v{staged["version"]} is staged. Re-run with --yes to apply.',
            )
            return EXIT_OK
        out = updates.apply(cfg)
        _emit(args, out, f'Applied v{out["applied"]} (previous v{out["previous"]}). Reboot to finish.')
        return EXIT_OK

    if cmd == 'rollback':
        st = updates.status(cfg)
        if not st['can_rollback']:
            raise updater.UpdateError('Nothing to roll back to')
        if not args.yes:
            _emit(args, {'dry_run': True}, 'Dry run: re-run with --yes to roll back to the previous version.')
            return EXIT_OK
        out = updates.rollback()
        _emit(args, out, f'Rolled back to v{out["rolled_back_to"]}. Reboot to finish.')
        return EXIT_OK

    if cmd == 'mode':
        if args.mode or args.channel:
            cfg = updates.set_mode(args.mode, channel=args.channel)
        _emit(
            args,
            {'mode': cfg.mode, 'channel': cfg.channel},
            f'mode={cfg.mode} channel={cfg.channel}',
        )
        return EXIT_OK

    if cmd == 'choose':
        item = updates.set_choice(args.version.lstrip('v'), args.choice)
        _emit(args, item, f'Recorded: {args.choice} for v{args.version.lstrip("v")}')
        return EXIT_OK

    if cmd == 'tick':
        out: dict[str, Any] = updates.tick(cfg)
        _emit(args, out, f'{out["action"]}: {out.get("status", out.get("reason", ""))}')
        return EXIT_OK  # a timer run must never fail the unit because the network is down

    raise updater.UpdateError(f'Unknown update command: {cmd}')  # pragma: no cover
