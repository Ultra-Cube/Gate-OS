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

# S8 — Odoo Community deployment for Business env

- **Classification:** A — Odoo Community LGPL-3.0 (official `odoo/docker` images)
- **Mode:** read official docs (docker-library/docs/odoo, odoo/docker repo)
- **Confidence:** high for deployment shape; medium for module/resource specifics.

## Deployment model (official, verified)

- `odoo:<ver>` image requires **PostgreSQL** (`postgres:15` etc.); connection via
  `HOST/PORT/USER/PASSWORD` env (supports `*_FILE` secrets pattern).
- Ports: **8069** (HTTP; 8071 longpolling legacy, gevent worker on newer). Web client
  at `:8069`; database manager at `/web/database/manager`.
- Data: named volumes — `/var/lib/odoo` (filestore) + PGDATA volume for postgres.
- Config: `/etc/odoo/odoo.conf` (template in odoo/docker repo) or CLI args after `--`.
- Addons: mount at `/mnt/extra-addons`; Enterprise modules mountable the same way
  (license-gated — we use **Community only**).
- Multi-instance: multiple odoo containers share one PG (different `--db-filter`).
- Upgrade: same-major nightly rebuilds; major upgrades need migration scripts
  (OCA OpenUpgrade community path) — plan for pinned minor versions.

## Modules relevant to Gate-OS Business env

Community covers: CRM, Sales, Invoicing/Accounting, Inventory, Purchase, MRP,
Website/eCommerce, Project, Helpdesk, Employees/HR, Calendar, Contacts.
Enterprise-only: Studio, Approvals, Planning, Sign, Marketing Automation —
**must be excluded** from our image (license + they check subscriptions).

## SSO / auth

- Community has `auth_oauth` (OAuth2/OIDC providers: Google, Microsoft, generic),
  `auth_ldap` (LDAP/AD), and keycloak-style via generic OAuth — enough for
  "log in with Gate-OS account" via our own OAuth provider or mock for I7/I8.
- Multi-company DB-per-company or shared DB with record rules — decide at I7.

## Backup

- DB dump (`pg_dump`) + `/var/lib/odoo` filestore = complete backup; Odoo has a
  built-in backup endpoint (manager) and `database` manager UI. For the env:
  nightly `pg_dump` + filestore tar to user's backup dir; document restore drill.

## Resources

- Odoo is Python+PG: ~500MB–1GB RAM idle per instance, workers scale via
  `workers=`/`limit_memory_hard` in conf. For a desktop env: run **one** instance,
  `workers=0` (threaded) is fine for single-user; cap via systemd slice/Podman
  quadlet memory limit (e.g. 2–4GB).
- Cron: `odoo` has its own cron workers; systemd timer alternative for backups.

## Implications for Gate-OS Business env (I7)

1. Ship `odoo` + `postgres` as **Quadlet/systemd units** (or our OCI env bundle):
   `odoo.service` depends on `postgres.service`, health check = `GET /web/login`
   200, readiness for I7 gate.
2. Pre-provision: demo data OFF, our company profile placeholder, auth_oauth
   configured for Gate-OS SSO (contract test I8 can reuse).
3. Dashboard embedding: Odoo backend is server-rendered; embed via iframe or
   reverse-proxy under `business.gateos.local` — decide at I7 (proxy = cleaner).
4. License: Community LGPL — fine to ship; Enterprise excluded; record module
   list in SBOM at I9.
5. Backup/restore must be part of env-switch safety (env stop shouldn't lose data —
   named volumes persist across env switches).

## Limitations

- No live Odoo instance tested yet (I7). Resource numbers are estimates from docs/
  community, to be **measured** in the ISO phase per truthful-reporting rule.
