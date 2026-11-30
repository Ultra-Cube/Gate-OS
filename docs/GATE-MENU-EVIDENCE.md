# Gate Menu runtime evidence

A non-gating serial diagnostic that shows whether the `io.gateos.menu`
plasmoid is installed and loaded in the live session. It is separate from the
six-marker boot contract in `ci-markers.sh` and never changes a CI verdict.

## Lines

| Line | Meaning |
|---|---|
| `GATEOS-MENU: installed <yes\|no>` | `/usr/share/plasma/plasmoids/io.gateos.menu` exists with `metadata.json` or `metadata.desktop` |
| `GATEOS-MENU: plasmashell <running\|absent>` | `plasmashell` appeared within 120 s |
| `GATEOS-MENU: in-panel <yes\|no\|unknown>` | a panel widget of type `io.gateos.menu` exists, asked via `evaluateScript`. `unknown` means the query returned nothing usable |
| `GATEOS-MENU: menus <count>` | `menu.json` files under `/usr/share/gateos/menus` |

## Components

- `usr/lib/gateos/gate-menu-probe.sh`: the probe. Always exits 0.
- `etc/xdg/autostart/gateos-gate-menu-probe.desktop`: starts it in the Plasma session.
- `usr/lib/systemd/system/gateos-gate-menu-relay.service`: root relay from the journal to `/dev/ttyS0`.

## Why an autostart entry and not a systemd user unit

A user unit under `/usr/lib/systemd/user` is inert until enabled with
`systemctl --global enable`, which needs a hook edit, and a unit started before
the session environment is imported cannot reach the session bus. The XDG
autostart entry needs no enabling, runs after the session starts, and uses the
same mechanism KDE uses for other session helpers.

## Serial path

The live user may not be able to write `/dev/ttyS0`. The probe writes there
when it can. Otherwise it calls `logger -t gateos-gate-menu`, and the relay
unit follows that tag in the journal and writes to the serial port.

Hook line to enable the relay (add to `iso/config/hooks/0110-gate-menu.chroot`):

```sh
systemctl enable gateos-gate-menu-relay.service || log "WARNING: could not enable gateos-gate-menu-relay.service"
```

## Reporting in CI

Add this line to `write_summary` in `scripts/qemu-boot-test.sh`, after the
markers loop (inside the `{ ... } >"$SUMMARY"` group):

```sh
        { printf '\ngate menu (non-gating):\n'; grep -a 'GATEOS-MENU:' "$SERIAL_LOG" 2>/dev/null | tr -d '\r' | sed 's/^/  /'; } || true
```

## Unverified

Not yet run on a real Plasma session: that `evaluateScript` returns
`print()` output on Plasma 5.27, that the journal relay ordering reaches the
serial log before the test deadline, and that the autostart runs after the
panel exists (the probe retries for up to 120 s).
