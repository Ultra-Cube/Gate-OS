# Attribution audit

**Checked:** 2026-12-05
**Scope:** Repository attribution, documentation footers, and license evidence.

## Findings

- `README.md` is English-only; it has a copyright notice and the Ultra Cube / Ultra Zone mission text, but no linked creator footer. `README.ar.md` is absent.
- Documentation is built with MkDocs Material. `mkdocs.yml` has a plain copyright string and no footer override; checked-in `site/` pages are generated output and should be rebuilt from source rather than edited individually.
- No attribution hook, commit template, `.mailmap`, attribution CI workflow, or `docs/attribution/` source existed at the start of this audit. The local Git config had `Ultra-Core Team <dev@ultra-core.io>` and no `core.hooksPath` or `commit.template`.
- GitHub API lookups confirm `Fadhel-SH` is the authenticated user and a User account. User-account IDs and API display names are recorded in [attribution/IDENTITIES.md](attribution/IDENTITIES.md). `Ultra-Cube` resolves as an Organization. The organization-team endpoint for `ultra-zone` returned HTTP 401, so its membership/ID and CODEOWNERS eligibility remain unverified; organizations and teams are not commit co-authors.
- License evidence conflicts: `pyproject.toml` and `README.md` specify `GPL-3.0-or-later`, while the introductory text in `LICENSE` says GPLv3 without stating “or later.” The SPDX choice is therefore unresolved. Do not generate copyright headers until the maintainer confirms the intended grant. The supplied logo's license is also recorded as pending in [LICENSES-AND-THIRD-PARTY.md](LICENSES-AND-THIRD-PARTY.md).

## Plan and guardrails

Proceed with forward-only attribution and page-footer work; do not rewrite published history. Do not add the unverified organization team to CODEOWNERS. Part C remains blocked until the license wording is reconciled. Preserve existing mission copy above any new footer, and update MkDocs source/templates rather than hand-editing generated pages.
