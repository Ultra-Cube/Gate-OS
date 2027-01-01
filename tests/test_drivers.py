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

"""Tests for gateos_manager.drivers using fixture output in the real tool formats."""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

import jsonschema
import pytest
from fastapi.testclient import TestClient

from gateos_manager.drivers import actions, detect, parsers, policy, runner
from gateos_manager.drivers.cli import add_subparser, run_command
from gateos_manager.drivers.model import DriverCandidate, Inventory
from gateos_manager.drivers.runner import CommandResult

FIX = Path(__file__).parent / "fixtures" / "drivers"
ROOT = Path(__file__).resolve().parents[1]


def fx(name: str) -> str:
    return (FIX / name).read_text(encoding="utf-8")


def make_run(overrides: dict | None = None, missing: tuple = ()):
    """Fake runner keyed on argv[0] (+ argv[1] for fwupdmgr/ubuntu-drivers/apt-get)."""
    calls: list[list[str]] = []
    table = {
        "lspci": CommandResult(("lspci",), "ok", 0, fx("lspci-nn-k.txt")),
        "lsusb": CommandResult(("lsusb",), "ok", 0, fx("lsusb.txt")),
        "ubuntu-drivers": CommandResult(("ubuntu-drivers",), "ok", 0, fx("ubuntu-drivers-devices.txt")),
        "fwupdmgr": CommandResult(("fwupdmgr",), "ok", 0, fx("fwupd-get-updates.json")),
        "apt-get": CommandResult(("apt-get",), "ok", 0, ""),
    }
    table.update(overrides or {})

    def fake(argv, timeout=20.0):
        calls.append(list(argv))
        if argv[0] in missing:
            return CommandResult(tuple(argv), "unavailable", stderr="not found")
        r = table[argv[0]]
        return CommandResult(tuple(argv), r.status, r.returncode, r.stdout, r.stderr)

    fake.calls = calls
    return fake


# ------------------------------------------------------------------ runner
def test_runner_refuses_unlisted_tool():
    assert runner.run(["rm", "-rf", "/"]).status == "refused"
    assert runner.run([]).status == "refused"


def test_runner_missing_tool(monkeypatch):
    monkeypatch.setattr(runner.shutil, "which", lambda _: None)
    r = runner.run(["lspci"])
    assert r.status == "unavailable" and not r.ok


def test_runner_ok_uses_no_shell(monkeypatch):
    seen = {}

    def fake_run(argv, **kw):
        seen.update(kw)
        return subprocess.CompletedProcess(argv, 0, b"out", b"err")

    monkeypatch.setattr(runner.shutil, "which", lambda _: "/usr/bin/lspci")
    monkeypatch.setattr(runner.subprocess, "run", fake_run)
    r = runner.run(["lspci", "-nn"], timeout=3)
    assert r.ok and r.stdout == "out" and r.stderr == "err"
    assert seen["shell"] is False and seen["timeout"] == 3


@pytest.mark.parametrize("exc,status", [
    (subprocess.TimeoutExpired("lspci", 1), "timeout"),
    (PermissionError("denied"), "error"),
])
def test_runner_failures_are_data(monkeypatch, exc, status):
    def boom(*a, **k):
        raise exc

    monkeypatch.setattr(runner.shutil, "which", lambda _: "/x")
    monkeypatch.setattr(runner.subprocess, "run", boom)
    assert runner.run(["lspci"]).status == status


def test_runner_clip():
    assert runner._clip(None) == ""
    assert runner._clip("a" * (runner.MAX_OUTPUT_BYTES + 5)) == "a" * runner.MAX_OUTPUT_BYTES


# ------------------------------------------------------------------ parsers
def test_parse_lspci():
    devs = parsers.parse_lspci(fx("lspci-nn-k.txt"))
    assert len(devs) == 4
    gpu = devs[0]
    assert (gpu.vendor_id, gpu.device_id, gpu.kernel_driver) == ("8086", "3e92", "i915")
    nv = devs[2]
    assert nv.kernel_driver is None and nv.kernel_modules == ["nouveau"]
    assert nv.name.startswith("NVIDIA Corporation GP107")


def test_parse_lspci_ignores_garbage():
    assert parsers.parse_lspci("not a line\n\tKernel driver in use: x\n") == []


def test_parse_lsusb():
    devs = parsers.parse_lsusb(fx("lsusb.txt"))
    assert [d.vendor_id for d in devs] == ["8087", "1d6b", "046d"]
    assert devs[2].name == "Logitech, Inc. Unifying Receiver"


def test_parse_ubuntu_drivers():
    c = parsers.parse_ubuntu_drivers(fx("ubuntu-drivers-devices.txt"))
    by = {x.package: x for x in c}
    assert by["nvidia-driver-535"].recommended and by["nvidia-driver-535"].license == "non-free"
    assert by["nvidia-driver-535"].opt_in_required
    assert by["nvidia-driver-535"].model == "GP107 [GeForce GTX 1050 Ti]"
    nouveau = by["xserver-xorg-video-nouveau"]
    assert nouveau.license == "free" and nouveau.builtin and not nouveau.opt_in_required
    assert by["some-oddity"].license == "unknown" and by["some-oddity"].opt_in_required
    assert by["some-oddity"].origin == "third-party"


def test_parse_fwupd():
    ups = parsers.parse_fwupd_updates(fx("fwupd-get-updates.json"))
    assert [u.device_id for u in ups] == ["362301da643102b9f38477387e2193e57abaa590", "deadbeef01"]
    assert ups[0].version_new == "371" and ups[0].remote == "lvfs" and ups[0].requires_confirmation


@pytest.mark.parametrize("text", ["", "not json", "[1,2]", '{"Devices": 5}', '{"Devices": [1]}'])
def test_parse_fwupd_bad_input(text):
    assert parsers.parse_fwupd_updates(text) == []
    assert parsers.parse_fwupd_devices(text) == []


def test_parse_ids():
    text = (
        "# comment\n\n8086  Intel Corporation\n\t3e92  UHD Graphics 630\n"
        "\t\t1028 087c  Dell subsystem\n\tzz  skip\n"
        "C 03  Display controller\n\t00  VGA compatible controller\n"
    )
    v, d = parsers.parse_ids(text)
    assert v == {"8086": "Intel Corporation"}
    assert d == {("8086", "3e92"): "UHD Graphics 630"}


# ------------------------------------------------------------------ detection
def test_collect_inventory_full():
    inv = detect.collect_inventory(run_fn=make_run())
    assert len(inv.devices) == 7 and len(inv.drivers) == 4 and len(inv.firmware) == 2
    assert all(t.status == "ok" for t in inv.tools)
    jsonschema.validate(inv.to_dict(), json.loads((ROOT / "schemas/drivers-inventory.schema.json").read_text()))


def test_everything_missing_is_graceful(tmp_path):
    run_fn = make_run(missing=("lspci", "lsusb", "ubuntu-drivers", "fwupdmgr"))
    inv = detect.collect_inventory(run_fn=run_fn, sys_root=str(tmp_path))
    assert inv.devices == [] and inv.drivers == [] and inv.firmware == []
    assert {t.status for t in inv.tools} == {"unavailable"}


def test_fwupd_exit_2_means_nothing_to_update():
    run_fn = make_run({"fwupdmgr": CommandResult(("fwupdmgr",), "ok", 2, "", "No updatable devices")})
    inv = detect.collect_inventory(run_fn=run_fn, include_drivers=False)
    assert inv.firmware == [] and inv.tools[-1].status == "ok"


def test_fwupd_failure_reported():
    run_fn = make_run({"fwupdmgr": CommandResult(("fwupdmgr",), "ok", 1, "", "boom")})
    inv = detect.collect_inventory(run_fn=run_fn, include_drivers=False)
    assert inv.firmware == [] and inv.tools[-1].status == "error"
    assert "exit 1" in inv.tools[-1].detail


def test_sysfs_fallback_and_hwdata_names(tmp_path, monkeypatch):
    dev = tmp_path / "bus" / "pci" / "devices" / "0000_00_02.0"
    dev.mkdir(parents=True)
    (dev / "vendor").write_text("0x8086\n")
    (dev / "device").write_text("0x3E92\n")
    bad = tmp_path / "bus" / "pci" / "devices" / "0000_00_03.0"
    bad.mkdir()  # no vendor file: skipped
    ids = tmp_path / "pci.ids"
    ids.write_text("8086  Intel Corporation\n\t3e92  UHD Graphics 630\n")
    monkeypatch.setattr(detect, "PCI_IDS_PATHS", (str(tmp_path / "nope"), str(ids)))
    monkeypatch.setattr(detect, "USB_IDS_PATHS", ("/nonexistent/usb.ids",))
    run_fn = make_run(missing=("lspci",), overrides={
        "lsusb": CommandResult(("lsusb",), "ok", 0, "Bus 001 Device 001: ID 1d6b:0002\n")})
    devs = detect.collect_devices(run_fn, str(tmp_path))
    assert devs[0].source == "sysfs" and devs[0].device_id == "3e92"
    assert devs[0].name == "Intel Corporation UHD Graphics 630"
    assert devs[1].name == "1d6b"  # unknown to hwdata: falls back to the id


def test_sysfs_missing_dir(tmp_path):
    assert detect.read_sysfs_pci(str(tmp_path)) == []


def test_sysfs_driver_symlink(tmp_path):
    dev = tmp_path / "bus" / "pci" / "devices" / "0000_00_02.0"
    dev.mkdir(parents=True)
    (dev / "vendor").write_text("0x8086")
    (dev / "device").write_text("0x3e92")
    target = tmp_path / "drivers" / "i915"
    target.mkdir(parents=True)
    try:
        (dev / "driver").symlink_to(target, target_is_directory=True)
    except OSError:
        pytest.skip("symlinks not permitted")
    assert detect.read_sysfs_pci(str(tmp_path))[0].kernel_driver == "i915"


# ------------------------------------------------------------------ policy
def cand(pkg="nvidia-driver-535", lic="non-free"):
    return DriverCandidate(pkg, license=lic, opt_in_required=lic != "free")


def test_policy_driver():
    assert not policy.decide_driver(cand(), False, True).allowed
    d = policy.decide_driver(cand(), True, False)
    assert d.allowed and d.dry_run
    assert not policy.decide_driver(cand(), True, True).dry_run
    assert policy.decide_driver(cand("x-free", "free"), False, True).dry_run is False
    assert not policy.decide_driver(cand("--evil"), True, True).allowed
    assert not policy.decide_driver(cand("a b"), True, True).allowed


def test_policy_firmware():
    assert policy.decide_firmware("abc123", False).dry_run
    assert not policy.decide_firmware("abc123", True).dry_run
    assert not policy.decide_firmware("--force", True).allowed


def test_iso_package_lists_have_no_nonfree():
    assert policy.iso_nonfree_violations(ROOT / "iso" / "config" / "package-lists") == []


def test_iso_violation_detected(tmp_path):
    (tmp_path / "x.list.chroot").write_text("# c\nnvidia-driver-535 # inline\nnano\n")
    assert policy.iso_nonfree_violations(tmp_path) == ["x.list.chroot: nvidia-driver-535"]


# ------------------------------------------------------------------ actions
@pytest.fixture
def inv():
    return detect.collect_inventory(run_fn=make_run())


@pytest.fixture
def audit(monkeypatch):
    events = []
    monkeypatch.setattr(actions.structured, "info", lambda msg, **kw: events.append((msg, kw)))
    return events


def test_driver_dry_run_by_default(inv, audit):
    run_fn = make_run()
    r = actions.apply_driver(inv, "xserver-xorg-video-nouveau", run_fn=run_fn)
    assert r.dry_run and not r.executed and r.ok
    assert not any(c[0] == "apt-get" for c in run_fn.calls)
    assert audit[0][0] == "drivers.audit" and audit[0][1]["executed"] is False


def test_nonfree_driver_blocked_without_optin(inv, audit):
    run_fn = make_run()
    r = actions.apply_driver(inv, "nvidia-driver-535", confirmed=True, run_fn=run_fn)
    assert not r.allowed and not r.executed and not r.ok and "opt-in" in r.message
    assert run_fn.calls == []


def test_nonfree_driver_with_optin_and_yes(inv, audit):
    run_fn = make_run()
    r = actions.apply_driver(inv, "nvidia-driver-535", True, True, run_fn)
    assert r.executed and r.ok
    assert run_fn.calls == [["apt-get", "install", "-y", "--", "nvidia-driver-535"]]


def test_driver_install_failure(inv, audit):
    run_fn = make_run({"apt-get": CommandResult(("apt-get",), "ok", 100, "", "E: broken")})
    r = actions.apply_driver(inv, "xserver-xorg-video-nouveau", False, True, run_fn)
    assert r.executed and not r.ok and "broken" in r.message


def test_driver_unknown_candidate(inv, audit):
    r = actions.apply_driver(inv, "evil-pkg", True, True, make_run())
    assert not r.executed and not r.ok


def test_firmware_flow(inv, audit):
    dev = "362301da643102b9f38477387e2193e57abaa590"
    run_fn = make_run()
    dry = actions.apply_firmware(inv, dev, run_fn=run_fn)
    assert dry.dry_run and not dry.executed and run_fn.calls == []
    done = actions.apply_firmware(inv, dev, True, run_fn, actor="api")
    assert done.executed and done.ok
    assert run_fn.calls[0][:2] == ["fwupdmgr", "update"] and run_fn.calls[0][-1] == dev
    assert audit[-1][1]["actor"] == "api"


def test_firmware_failure_and_unknown(inv, audit):
    run_fn = make_run({"fwupdmgr": CommandResult(("fwupdmgr",), "timeout", None, "", "slow")})
    r = actions.apply_firmware(inv, "deadbeef01", True, run_fn)
    assert r.executed and not r.ok and r.message == "slow"
    run_fn2 = make_run({"fwupdmgr": CommandResult(("fwupdmgr",), "ok", 1, "", "")})
    r = actions.apply_firmware(inv, "deadbeef01", True, run_fn2)
    assert not r.ok and "exit 1" in r.message
    r = actions.apply_firmware(inv, "nope", True, make_run())
    assert not r.executed and not r.ok
    r = actions.apply_firmware(Inventory(), "x", True, make_run())
    assert not r.ok


def test_firmware_invalid_id_blocked(audit):
    from gateos_manager.drivers.model import FirmwareUpdate

    inv = Inventory(firmware=[FirmwareUpdate("--bad", "x")])
    r = actions.apply_firmware(inv, "--bad", True, make_run())
    assert not r.allowed and not r.executed


# ------------------------------------------------------------------ CLI
def parse(argv):
    p = argparse.ArgumentParser()
    add_subparser(p.add_subparsers(dest="cmd", required=True))
    return p.parse_args(argv)


def test_cli_list_check_json(capsys, audit):
    assert run_command(parse(["drivers", "list"]), make_run()) == 0
    out = capsys.readouterr().out
    assert "nvidia-driver-535" in out and "NON-FREE" in out and "i915" in out
    assert run_command(parse(["drivers", "check"]), make_run()) == 0
    assert "Devices" not in capsys.readouterr().out
    assert run_command(parse(["drivers", "list", "--json"]), make_run()) == 0
    assert json.loads(capsys.readouterr().out)["schema"] == "gateos.drivers-inventory.v1"


def test_cli_notes_for_unavailable_tools(capsys, tmp_path):
    run_fn = make_run(missing=("lspci", "lsusb", "ubuntu-drivers", "fwupdmgr"))
    assert run_command(parse(["drivers", "list"]), run_fn, str(tmp_path)) == 0
    assert "unavailable" in capsys.readouterr().err


def test_cli_apply(capsys, audit):
    assert run_command(parse(["drivers", "apply", "--driver", "xserver-xorg-video-nouveau"]),
                       make_run()) == 0
    assert "DRY-RUN" in capsys.readouterr().out
    assert run_command(parse(["drivers", "apply", "--driver", "nvidia-driver-535", "--yes"]),
                       make_run()) == 1
    assert "opt-in" in capsys.readouterr().out
    args = parse(["drivers", "apply", "--driver", "nvidia-driver-535", "--allow-nonfree", "--yes"])
    assert run_command(args, make_run()) == 0
    assert "DONE" in capsys.readouterr().out
    fail = make_run({"apt-get": CommandResult(("apt-get",), "ok", 1, "", "x")})
    assert run_command(args, fail) == 1
    assert "FAILED" in capsys.readouterr().out
    assert run_command(parse(["drivers", "apply", "--firmware", "deadbeef01", "--yes"]),
                       make_run()) == 0


def test_cli_wired_into_main(capsys, monkeypatch):
    from gateos_manager import cli
    from gateos_manager.drivers import cli as dcli

    monkeypatch.setattr(dcli.detect, "collect_inventory", lambda **kw: Inventory())
    assert cli.main(["drivers", "list"]) == 0
    assert "Devices (0)" in capsys.readouterr().out


# ------------------------------------------------------------------ API
@pytest.fixture
def api(monkeypatch):
    from gateos_manager.api.server import app
    from gateos_manager.drivers import detect as d

    real = d.collect_inventory
    run_fn = make_run()
    monkeypatch.setattr(d, "collect_inventory", lambda **kw: real(run_fn=run_fn, **kw))
    monkeypatch.setattr(actions, "run", run_fn)
    monkeypatch.setattr(actions.structured, "info", lambda *a, **k: None)
    return TestClient(app), run_fn


def test_api_requires_auth(enforcing_auth, api):
    client, _ = api
    assert client.get("/drivers").status_code == 401
    assert client.get("/drivers/firmware").status_code == 401
    assert client.post("/drivers/apply", json={"kind": "driver", "target": "x"}).status_code == 401


def test_api_read_endpoints(permissive_auth, api):
    client, _ = api
    body = client.get("/drivers").json()
    assert body["firmware"] == [] and len(body["drivers"]) == 4
    fw = client.get("/drivers/firmware").json()
    assert len(fw["firmware"]) == 2


def test_api_apply(permissive_auth, api):
    client, run_fn = api
    r = client.post("/drivers/apply", json={"kind": "driver", "target": "nvidia-driver-535"})
    assert r.status_code == 200 and not r.json()["executed"]
    r = client.post("/drivers/apply", json={"kind": "firmware", "target": "deadbeef01"})
    assert r.json()["dry_run"] is True
    r = client.post("/drivers/apply", json={"kind": "firmware", "target": "deadbeef01", "confirm": True})
    assert r.json()["executed"] is True
    assert client.post("/drivers/apply", json={"kind": "x", "target": "y"}).status_code == 422

def test_runner_refuses_unsafe_arguments():
    from gateos_manager.drivers import runner
    for bad in ('pkg; rm -rf /', 'a b', '$(id)', '', '-x=$y'):
        res = runner.run(['apt-get', 'install', bad])
        assert res.status == 'refused'
        assert res.stderr == 'unsafe argument'
