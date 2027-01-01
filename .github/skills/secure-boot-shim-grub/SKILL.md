---
name: secure-boot-shim-grub
description: "Keep and verify the Canonical-signed shim+GRUB chain in the Gate-OS ISO/ESP for Secure Boot, and document MOK enrollment for DKMS drivers."
---
<!--
[UCUBETECH-COPYRIGHT] Gate OS · Ultra Cube Tech · ucubetech.com · github.com/Ultra-Cube/Gate-OS
-->

## Procedure

Ensure the ISO boots via Canonical-signed `shim` → `grub` → signed kernel; never replace them with unsigned builds. Verify boot with Secure Boot enabled in OVMF-SecureBoot (`-machine q35,smm=on` + `OVMF_CODE.secboot.fd`) and record results. Document MOK enrollment for third-party DKMS modules (e.g. NVIDIA). Until verified on hardware, keep "Secure Boot not supported" wording in docs.

## Pitfalls

Shipping an unsigned kernel or custom GRUB that breaks the shim chain, claiming Secure Boot support from OVMF alone without hardware evidence.

## Verification

OVMF-SecureBoot QEMU boot log reaching `GATEOS-CI-OK`; `INSTALL.md` updated; honest status label.
