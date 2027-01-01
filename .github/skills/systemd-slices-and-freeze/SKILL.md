---
name: systemd-slices-and-freeze
description: "Author per-environment systemd slice/unit sets and keep|freeze|stop background policies for Gate-OS environments."
---
<!--
[UCUBETECH-COPYRIGHT] Gate OS · Ultra Cube Tech · ucubetech.com · github.com/Ultra-Cube/Gate-OS
-->

## Procedure

Give each environment its own systemd slice (e.g. `gateos-<env>.slice`) and unit set; when an environment is inactive apply the manifest's `backgroundPolicy.inactive` policy: `keep` (leave running), `freeze` (cgroup v2 freezer via `systemctl freeze` where safe), or `stop`. Never freeze anything that would corrupt state, drop live audio/network sessions, or break a running download without user consent — document the policy table per component. Services start lazily on first use where the spec allows (e.g. Android container session).

## Pitfalls

Freezing databases or downloaders mid-write, starting heavy services when only browsing a menu, units without proper `PartOf`/`BindsTo` cleanup on switch.

## Verification

`systemctl status` evidence per env; forced-failure switch shows rollback; freeze test on a dummy service proves resume.
