#!/usr/bin/env node
/*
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
*/

// Static QA checks for the Gate Menu shell (phase E8).
// Runs without Qt/Python: scans the gatemenu QML module and menus/*/menu.json
// for the invariants the architecture depends on. Exit 1 on any failure.
//
//   node scripts/qa/menu-static-checks.mjs
//
// What it proves statically (what it cannot prove is listed in
// docs/qa/menu-verification.md — live rendering still needs the ISO+QEMU pass).

import { readdirSync, readFileSync, existsSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..", "..");
const QML_DIR = join(ROOT, "shell/gate-menu/plasmoid/io.gateos.menu/contents/ui/gatemenu");
const MENUS_DIR = join(ROOT, "menus");
const SCHEMA = join(ROOT, "schemas/menu.schema.json");

let failures = 0;
const fail = (check, detail) => { failures++; console.error(`FAIL ${check}: ${detail}`); };
const ok = (check) => console.log(`ok   ${check}`);

const qmlFiles = readdirSync(QML_DIR).filter((f) => f.endsWith(".qml"));
const read = (f) => readFileSync(join(QML_DIR, f), "utf8");

// -- 1. Host-agnostic module: no Plasma/KDE imports inside gatemenu/ ---------
{
  const offenders = [];
  for (const f of qmlFiles) {
    for (const m of read(f).matchAll(/^\s*import\s+(\S+)/gm)) {
      if (/org\.kde|org\.kde\.plasma/.test(m[1])) offenders.push(`${f}: ${m[1]}`);
    }
  }
  offenders.length ? fail("host-agnostic", offenders.join("; ")) : ok("host-agnostic (no org.kde imports)");
}

// -- 2. qmldir lists every .qml file ----------------------------------------
{
  const qmldir = readFileSync(join(QML_DIR, "qmldir"), "utf8");
  const missing = qmlFiles.filter((f) => !qmldir.includes(f.replace(/\.qml$/, "")));
  missing.length ? fail("qmldir", `unlisted: ${missing.join(", ")}`) : ok("qmldir covers all files");
}

// -- 3. Accessibility: every Button/AbstractButton has Accessible.name --------
{
  const missing = [];
  for (const f of qmlFiles) {
    const src = read(f);
    const buttonBlocks = src.match(/(?:Button|AbstractButton)\s*\{[^}]*\}/gs) || [];
    // Heuristic: a file declaring `Button {` must mention Accessible.name somewhere.
    if (/^\s*(?:\w+\.)?(?:Button|AbstractButton)\s*\{/m.test(src) && !/Accessible\.name/.test(src))
      missing.push(f);
    void buttonBlocks;
  }
  missing.length ? fail("a11y", `buttons without Accessible.name: ${missing.join(", ")}`) : ok("a11y Accessible.name present");
}

// -- 4. No shell execution / unsafe URLs in QML --------------------------------
{
  const banned = [/XMLHttpRequest[^]*"file:\/\/\/etc\//, /Process\s*\{/, /\bexec\s*\(/, /std\.system/];
  const hits = [];
  for (const f of qmlFiles) {
    const src = read(f);
    for (const re of banned) if (re.test(src)) hits.push(`${f}: ${re}`);
  }
  hits.length ? fail("no-exec", hits.join("; ")) : ok("no process execution in QML");
}

// -- 5. Menu JSON invariants ---------------------------------------------------
{
  const envDirs = readdirSync(MENUS_DIR).filter((d) => existsSync(join(MENUS_DIR, d, "menu.json")));
  const problems = [];
  const providerStatus = new Set(["placeholder", "builtin", "external"]);
  for (const d of envDirs) {
    const doc = JSON.parse(readFileSync(join(MENUS_DIR, d, "menu.json"), "utf8"));
    if (!["gateos.menu.v1", "gateos.menu.v1.1"].includes(doc.schemaVersion))
      problems.push(`${d}: bad schemaVersion ${doc.schemaVersion}`);
    if (doc.schemaVersion !== "gateos.menu.v1.1")
      problems.push(`${d}: not migrated to v1.1`);
    const blob = JSON.stringify(doc);
    // Menu data is inert: no command lines, no arbitrary URLs, no file paths.
    if (/"(command|cmd|exec|shell|url|uri|href|path|script)"\s*:/i.test(blob))
      problems.push(`${d}: forbidden executable/URL field present`);
    for (const p of doc.providers || []) {
      if (!providerStatus.has(p.status)) problems.push(`${d}/${p.id}: bad provider status ${p.status}`);
      if (p.status === "placeholder" && p.enabled !== false)
        problems.push(`${d}/${p.id}: placeholder provider enabled`);
      if ((p.status === "builtin" || p.status === "external") && p.enabled !== true)
        problems.push(`${d}/${p.id}: ${p.status} provider not enabled`);
    }
  }
  problems.length ? fail("menu-data", problems.join("; ")) : ok(`menu-data invariants (${envDirs.length} envs)`);

  // Squircle plate assets: every environment needs a generated tinted SVG
  // under assets/icons/squircle/<environment>.svg (staged by
  // iso/stage-gate-menu.sh and resolved by GateMenu.squircleUrlFor).
  const squircleDir = join(ROOT, "assets", "icons", "squircle");
  const missingSquircle = envDirs.filter((d) => {
    const env = JSON.parse(readFileSync(join(MENUS_DIR, d, "menu.json"), "utf8")).environment;
    return !existsSync(join(squircleDir, `${env}.svg`));
  });
  missingSquircle.length
    ? fail("squircles", `missing assets/icons/squircle/<env>.svg for: ${missingSquircle.join(", ")}`)
    : ok(`squircles present for all ${envDirs.length} envs`);
}

// -- 6. Schema sanity ----------------------------------------------------------
{
  const schema = JSON.parse(readFileSync(SCHEMA, "utf8"));
  const provider = schema.$defs?.provider;
  const statuses = provider?.properties?.status?.enum;
  if (!statuses || !statuses.includes("builtin"))
    fail("schema", "provider status enum missing builtin");
  else ok("schema provider status enum");
}

// -- 7. RTL: layout uses mirroring, not hard-coded left/right ------------------
{
  const suspects = [];
  for (const f of qmlFiles) {
    const src = read(f);
    // anchors.left/right without LayoutMirroring or explicit rtl handling is a
    // smell; report files that hard-code horizontal anchors heavily.
    const hard = (src.match(/anchors\.(left|right)/g) || []).length;
    if (hard > 6 && !/mirrored|layoutDirection|rtl/i.test(src))
      suspects.push(`${f} (${hard} hard anchors)`);
  }
  suspects.length
    ? console.log(`warn rtl: review hard-coded anchors in ${suspects.join(", ")}`)
    : ok("rtl no obvious hard-coded anchors");
}

console.log(failures ? `\n${failures} check(s) FAILED` : "\nall static checks passed");
process.exit(failures ? 1 : 0);
