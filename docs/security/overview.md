<!--
╔══════════════════════════════════════════════════════════════════════════╗
║                                                                          ║
║   ██████╗  █████╗ ████████╗███████╗     ██████╗ ███████╗                 ║
║  ██╔════╝ ██╔══██╗╚══██╔══╝██╔════╝    ██╔═══██╗██╔════╝                 ║
║  ██║  ███╗███████║   ██║   █████╗      ██║   ██║███████╗                 ║
║  ██║   ██║██╔══██║   ██║   ██╔══╝      ██║   ██║╚════██║                 ║
║  ╚██████╔╝██║  ██║   ██║   ███████╗    ╚██████╔╝███████║                 ║
║   ╚═════╝ ╚═╝  ╚═╝   ╚═╝   ╚══════╝     ╚═════╝ ╚══════╝                 ║
║                                                                          ║
║ Project   : Gate OS — Modular Operating System                           ║
║ Developer : Ultra Cube Tech — ucubetech.com                              ║
║ Team      : Ultra Zone Team — ultra-zone.ucubetech.com                   ║
║ GitHub Org: github.com/Ultra-Cube                                        ║
║ Repository: github.com/Ultra-Cube/Gate-OS                                ║
║ Copyright : (c) Ultra Cube Tech — All rights reserved                    ║
║ [UCUBETECH-COPYRIGHT]                                                    ║
║                                                                          ║
╚══════════════════════════════════════════════════════════════════════════╝
-->

# Security Overview

Gate-OS applies a **layered security model** across manifests, API access, containers, plugins, and hardware profiles.

> **Status:** pre-alpha. No external security audit has been done. Done below means implemented in code with unit tests; enforcement on a booted Gate-OS system, Secure Boot and release signing are not yet verified. 1.x labels are planned milestones, not shipped versions.

---

## Security Layers

```text
Request (CLI / REST API)
       │
       ▼
  [1] API Authentication (Bearer Token)
       │
       ▼
  [2] Rate Limiting (per-IP sliding window)
       │
       ▼
  [3] Manifest Validation (JSON Schema)
       │
       ▼
  [4] Manifest Signing Verification (Ed25519)  ← follows the posture
       │
       ▼
  [5] Security Policy Apply (isolation level, capability allowlist)
       │
       ▼
  [6] Container & Service Execution
       │
       ▼
  [7] Plugin Invocation (currently in-process; sandboxed in v1.3.0)
```

---

## Quick Reference

| Feature | Status | Detail |
|---|---|---|
| Bearer token auth | Done | `GATEOS_API_TOKEN` env var or file; fails closed with no credential; constant-time compare; `/environments`, `/environments/{name}` and `/metrics` also require it |
| Rate limiting | Done | Per-IP; configurable via `GATEOS_API_RATE_LIMIT` |
| Manifest schema validation | Done | `gateos validate` |
| Ed25519 manifest signing | Done | `gateos sign/verify/gen-keypair` |
| Capability allowlist | Done | `capability-policy.json` per env |
| Container confinement by default | Done in code | `no-new-privileges`, `--cap-drop ALL`, read-only root with a `noexec` tmpfs `/tmp`; manifests opt back out with `capAdd` and `readOnlyRootfs: false`. `gateos_manager/security/isolation.py`. Not verified on a running system. |
| AppArmor profiles and resource limits | Partial | Profiles exist for five environments; host loading not re-checked. Memory, CPU and PID limits are attached from manifests. |
| Plugin signatures | Done | Verified with the host key directory over the distribution `RECORD`; hooks still run in-process, so sandboxing is not done |
| OIDC API auth | Done in code | Opt-in via `GATEOS_OIDC_ISSUER`; algorithm pinned to config (`GATEOS_OIDC_ALGORITHMS`, default RS256); audience required. `api/auth.py` |
| Unsigned manifest rejection | Done in code, relaxed on the live image | `switch_environment` follows the posture; `GATEOS_REQUIRE_MANIFEST_SIGNATURES=0` in the live image |
| Digest pin enforcement | Done in code, relaxed on the live image | `GATEOS_REQUIRE_DIGESTS=0` in the live image; example images are not pinned |
| OTA verification | Done in code | Follows the posture; no rollback |

---

## Detailed Guides

- [Manifest Signing](signing.md) — Ed25519 keys, sign/verify workflow
- [AppArmor Profiles](apparmor.md) — capability allowlist and isolation levels
- [Threat Model](threat-model.md) — attack surfaces, threat scenarios, open items
- [Supply Chain](../architecture/supply-chain.md) — SBOM, Grype, pip-audit

---

## API Security

The Gate-OS REST API requires a credential on the authenticated endpoints, including the read endpoints:

```http
Authorization: Bearer <GATEOS_API_TOKEN>
```

Token is read from `GATEOS_API_TOKEN` (env var) or `GATEOS_API_TOKEN_FILE` (path to file). Neither source commits the token to configuration files.

Generate a token:

```bash
export GATEOS_API_TOKEN="$(openssl rand -hex 32)"
```

Authentication fails closed: with no token and no OIDC configured, requests are refused unless the posture is explicitly relaxed (`GATEOS_SECURITY_ENFORCE=0`). Rate limiting blocks more than `GATEOS_API_RATE_LIMIT` (default: 60) requests per minute per IP address.

---

## Manifest Security

### Validation

Every manifest is validated against the JSON Schema before any switch operation:

```bash
gateos validate environments/gaming.yaml
# OK: environments/gaming.yaml
```

### Signing (Recommended)

Sign manifests to guarantee they were not tampered with:

```bash
gateos gen-keypair --key-dir /etc/gateos/keys
gateos sign environments/gaming.yaml --key-dir /etc/gateos/keys
gateos verify environments/gaming.yaml --key-dir /etc/gateos/keys
# OK: signature valid
```

See [Signing](signing.md) for the complete workflow.

---

## Reporting Security Issues

Please report security vulnerabilities privately via GitHub Security Advisories:
[https://github.com/Ultra-Cube/Gate-OS/security/advisories](https://github.com/Ultra-Cube/Gate-OS/security/advisories)

Do **not** open public issues for security vulnerabilities.

---

## See Also

- [Signing](signing.md)
- [AppArmor](apparmor.md)
- [Threat Model](threat-model.md)
