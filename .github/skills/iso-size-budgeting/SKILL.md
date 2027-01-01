---
name: iso-size-budgeting
description: "Keep the Gate-OS core ISO within the size budget (target ≤1.5 GiB, GitHub asset limit 2 GiB) with environments delivered on demand."
---
<!--
[UCUBETECH-COPYRIGHT] Gate OS · Ultra Cube Tech · ucubetech.com · github.com/Ultra-Cube/Gate-OS
-->

## Procedure

Audit `iso/config/package-lists/` for locale/docs/firmware/unused packages; evaluate squashfs compression (size vs boot speed); move environment bundles out of the ISO into signed, digest-pinned on-demand downloads. Add a CI size gate that fails above budget. For any artifact near 2 GiB use split assets or external mirror/torrent with checksums + signatures.

## Pitfalls

Trimming packages the shell or installer needs, degrading boot time with maximum compression silently, shipping >2 GiB assets that GitHub rejects.

## Verification

ISO size recorded per CI run against the budget; size-gate job fails on regression; headroom documented.
