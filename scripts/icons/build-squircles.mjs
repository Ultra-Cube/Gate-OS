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

// Squircle icon-background pipeline (S5/E5).
//
// Generates one tinted squircle SVG per environment from the accent colors
// declared in menus/<env>/menu.json — no third-party artwork, pure geometry.
// The superellipse exponent n=4 gives the continuous-corner "squircle" look;
// 128 samples per shape keeps edges smooth at hero-tile sizes.
//
//   node scripts/icons/build-squircles.mjs
//
// Outputs assets/icons/squircle/<env>.svg and refreshes
// assets/icons/squircle/SQUIRCLES.manifest.json (sha256 per file).

import { createHash } from "node:crypto";
import { mkdirSync, readdirSync, readFileSync, writeFileSync, existsSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..", "..");
const MENUS = join(ROOT, "menus");
const OUT = join(ROOT, "assets/icons/squircle");

const N = 4;          // superellipse exponent (squircle)
const SAMPLES = 128;  // points per closed shape
const SIZE = 192;     // viewBox px

function superellipsePath() {
  // |x/a|^n + |y/b|^n = 1 sampled in the first quadrant then mirrored.
  const pts = [];
  const c = SIZE / 2;
  const r = SIZE / 2 - 4; // 4px padding so the stroke isn't clipped
  for (let i = 0; i < SAMPLES; i++) {
    const t = (i / SAMPLES) * Math.PI * 2;
    const ct = Math.cos(t), st = Math.sin(t);
    const x = c + r * Math.sign(ct) * Math.pow(Math.abs(ct), 2 / N);
    const y = c + r * Math.sign(st) * Math.pow(Math.abs(st), 2 / N);
    pts.push([x.toFixed(2), y.toFixed(2)]);
  }
  return "M" + pts.map((p) => p.join(" ")).join("L") + "Z";
}

function shade(hex, f) {
  const n = parseInt(hex.slice(1), 16);
  const r = Math.min(255, Math.max(0, Math.round(((n >> 16) & 255) * f)));
  const g = Math.min(255, Math.max(0, Math.round(((n >> 8) & 255) * f)));
  const b = Math.min(255, Math.max(0, Math.round((n & 255) * f)));
  return `#${((r << 16) | (g << 8) | b).toString(16).padStart(6, "0")}`;
}

const path = superellipsePath();
mkdirSync(OUT, { recursive: true });

const manifest = { schemaVersion: "gateos.squircles.v1", exponent: N, icons: [] };
for (const dir of readdirSync(MENUS).sort()) {
  const menuPath = join(MENUS, dir, "menu.json");
  if (!existsSync(menuPath)) continue;
  const menu = JSON.parse(readFileSync(menuPath, "utf8"));
  const env = menu.environment;
  const theme = menu.theme || {};
  const accent = theme.accent || "#5d6b78";
  const accentStrong = theme.accentStrong || accent;
  const line = theme.line || "#d8d0c3";
  const gid = `g-${env}`;

  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${SIZE} ${SIZE}" width="${SIZE}" height="${SIZE}">
  <defs>
    <linearGradient id="${gid}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="${shade(accent, 1.12)}"/>
      <stop offset="1" stop-color="${accentStrong}"/>
    </linearGradient>
  </defs>
  <path d="${path}" fill="url(#${gid})"/>
  <path d="${path}" fill="none" stroke="${line}" stroke-opacity="0.35" stroke-width="2"/>
</svg>
`;
  const file = `${env}.svg`;
  writeFileSync(join(OUT, file), svg);
  manifest.icons.push({
    id: `gateos:squircle-${env}`,
    file: `squircle/${file}`,
    env,
    accent,
    accentStrong,
    sha256: createHash("sha256").update(svg).digest("hex"),
  });
  console.log(`wrote squircle/${file} (${accent} → ${accentStrong})`);
}

writeFileSync(join(OUT, "SQUIRCLES.manifest.json"), JSON.stringify(manifest, null, 2) + "\n");
console.log(`manifest: ${manifest.icons.length} squircles`);
