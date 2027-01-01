---
name: git-commit
description: "Create Gate-OS commits with the repository's permanent Conventional Commit template and verified attribution hooks."
disable-model-invocation: false
---
<!--
[UCUBETECH-COPYRIGHT] Gate OS · Ultra Cube Tech · ucubetech.com · github.com/Ultra-Cube/Gate-OS
-->

# Gate-OS Git commits

Use the repository's existing commit configuration for every Gate-OS commit.

## Install once per checkout

Run this from the repository root in Git Bash:

```bash
scripts/install-git-identity.sh
```

This sets repository-local `user.name`, `user.email`, `core.hooksPath`, and
`commit.template`. The `.gitmessage` template and `.githooks/` hooks are the
single source of commit formatting and attribution. Do not replace them with
global Git settings or manually copy attribution trailers into every message.

## Write the commit

Use a Conventional Commit subject:

```text
<type>(<scope>): <short imperative subject>
```

Use a concise body to explain the reason and relevant behavior. Leave the
trailer block to `prepare-commit-msg`; `commit-msg` validates it before Git
creates the commit. The hooks handle editor commits, `-m`, `-F`, amend,
merge, squash, rebase, and cherry-pick message flows without duplicating
trailers. Do not use `--no-verify` to evade validation.

To create the configured sample without creating a commit:

```bash
git var GIT_AUTHOR_IDENT
git config --local --get commit.template
```

When AI assistance was used and policy later changes to `when-used`, set
`GATEOS_AI_USED=1` for that commit. Current policy is `always`, which is an
explicit attribution policy and does not claim every line was AI-generated.

The primary author is `Fadhel-SH`; configured co-authors are verified user
accounts. Organization and team pages use credit trailers because they cannot
be GitHub commit co-authors. Never impersonate an account, forge a signature,
or rewrite existing history. External contributors' commits are not modified
by the hooks. See [the attribution guide](../../../docs/attribution/README.md)
and [verified identity register](../../../docs/attribution/IDENTITIES.md).
