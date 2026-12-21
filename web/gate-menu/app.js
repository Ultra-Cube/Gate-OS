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

// Gate Menu web simulator. Concept only: it reads the same menus/<dir>/menu.json files
// that the real shell reads, and launches nothing. All text from JSON is set with
// textContent, never as markup.

const MENU_ROOT = "../../menus";
const ICON_ROOT = "../../assets/icons";
const ICON_MANIFEST = `${ICON_ROOT}/ICONS.manifest.json`;

// The environment id is not always the directory name (ADR-0003 decision 3).
const MENU_DIR = {
  everyday: "everyday",
  gaming: "gaming",
  dev: "development",
  design: "design",
  media: "media",
  security: "security",
  business: "business",
};
const ENV_IDS = Object.keys(MENU_DIR);

// Grid units per tile size (schema $defs/tileSize): [columns, rows].
const TILE_UNITS = {
  small: [1, 1],
  medium: [2, 2],
  wide: [4, 2],
  large: [4, 4],
  hero: [6, 4],
  folder: [2, 2],
};

// Shell strings that are not part of menu.json.
const UI = {
  en: {
    names: "Names", search: "Search", browsing: "browsing", active: "active",
    lang: "العربية", themeLight: "Dark mode", themeDark: "Light mode",
    still: (e) => `You are still in ${e}. Nothing was started.`,
    confirmTitle: (e) => `Switch to ${e}?`,
    confirmBody: (e) => `This would ask the orchestrator to stop the current environment and start ${e}. Simulated here: only the label changes.`,
    confirmOk: "Switch", cancel: "Cancel",
    sim: (what) => `Simulated: would open ${what}. Nothing was launched.`,
    placeholder: "Placeholder",
    folder: "Folder", items: "items", close: "Close folder",
    soon: "provider off", needsEnv: "needs environment", userInstalled: "user-installed",
    ifInstalled: "shown if installed", empty: "Generated at runtime. Nothing to show in the simulator.",
    loadFail: "Could not load the menu file. Serve the repository root over HTTP (see README.md); file:// does not work.",
    here: "current", unlocked: "",
    lock: "Lock", logout: "Log out", suspend: "Suspend", reboot: "Restart", shutdown: "Shut down",
    pins: "Pinned apps", taskbar: "Taskbar", skip: "Skip to menu", env: "Environment",
  },
  ar: {
    names: "الأسماء", search: "بحث", browsing: "تصفح", active: "نشطة",
    lang: "English", themeLight: "الوضع الداكن", themeDark: "الوضع الفاتح",
    still: (e) => `ما زلت في ${e}. لم يبدأ تشغيل أي شيء.`,
    confirmTitle: (e) => `التبديل إلى ${e}؟`,
    confirmBody: (e) => `سيطلب هذا من المنسق إيقاف البيئة الحالية وتشغيل ${e}. هذه محاكاة: تتغير التسمية فقط.`,
    confirmOk: "تبديل", cancel: "إلغاء",
    sim: (what) => `محاكاة: كان سيُفتح ${what}. لم يُشغَّل أي شيء.`,
    placeholder: "عنصر نائب",
    folder: "مجلد", items: "عناصر", close: "إغلاق المجلد",
    soon: "المزود متوقف", needsEnv: "يتطلب بيئة", userInstalled: "يثبّته المستخدم",
    ifInstalled: "يظهر إذا كان مثبّتاً", empty: "يُنشأ أثناء التشغيل. لا شيء للعرض في المحاكي.",
    loadFail: "تعذر تحميل ملف القائمة. شغّل خادم HTTP في جذر المستودع (انظر README.md)؛ file:// لا يعمل.",
    here: "الحالية", unlocked: "",
    lock: "قفل", logout: "تسجيل الخروج", suspend: "تعليق", reboot: "إعادة التشغيل", shutdown: "إيقاف التشغيل",
    pins: "التطبيقات المثبّتة", taskbar: "شريط المهام", skip: "الانتقال إلى القائمة", env: "البيئة",
  },
};

const state = {
  lang: "en",
  theme: "light",
  expanded: false,
  active: "everyday",
  browsing: "everyday",
  openFolder: null,
  notice: "",
  error: "",
};

const menus = new Map();   // env id -> parsed menu.json
let iconFiles = new Map(); // icon id -> relative file from the manifest
let lastOpener = null;

const $ = (id) => document.getElementById(id);
const ui = () => UI[state.lang];
const tx = (obj) => (obj && (obj[state.lang] || obj.en)) || "";

function el(tag, attrs = {}, text) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v === false || v === null || v === undefined) continue;
    node.setAttribute(k, v === true ? "" : String(v));
  }
  if (text !== undefined) node.textContent = text;
  return node;
}

// ---------- data loading ----------

async function loadJson(url) {
  const res = await fetch(url, { cache: "no-store" });
  if (!res.ok) throw new Error(`${url}: HTTP ${res.status}`);
  return res.json();
}

async function loadMenu(envId) {
  if (menus.has(envId)) return menus.get(envId);
  const menu = await loadJson(`${MENU_ROOT}/${MENU_DIR[envId]}/menu.json`);
  menus.set(envId, menu);
  return menu;
}

async function loadIcons() {
  const manifest = await loadJson(ICON_MANIFEST);
  iconFiles = new Map(manifest.icons.map((i) => [i.id, i.file]));
}

// ---------- icons ----------

// gateos:<name> resolves through the manifest only. theme: and app: references
// have no file here, so they get a one-letter placeholder glyph.
function iconNode(ref, label, big = false) {
  const node = el("span", { class: big ? "icon big" : "icon", "aria-hidden": "true" });
  const file = ref && iconFiles.get(ref);
  if (file) {
    node.style.setProperty("--icon", `url("${ICON_ROOT}/${file}")`);
  } else {
    node.classList.add("glyph");
    node.textContent = (label || "?").trim().charAt(0).toUpperCase();
  }
  return node;
}

// ---------- colour helpers (token values only, swapped not invented) ----------

function luminance(hex) {
  const n = parseInt(hex.slice(1), 16);
  const ch = [(n >> 16) & 255, (n >> 8) & 255, n & 255].map((v) => {
    const s = v / 255;
    return s <= 0.03928 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * ch[0] + 0.7152 * ch[1] + 0.0722 * ch[2];
}

function applyTheme(menu) {
  const th = menu.theme;
  const root = document.documentElement.style;
  let surface = th.surface;
  let onSurface = th.onSurface;
  // Dark mode: if the environment surface is light, swap surface and text colour.
  if (state.theme === "dark" && luminance(surface) > 0.4) [surface, onSurface] = [onSurface, surface];
  root.setProperty("--env-accent", th.accent);
  root.setProperty("--env-accent-strong", th.accentStrong);
  root.setProperty("--env-on-accent", th.onAccent);
  root.setProperty("--env-surface", surface);
  root.setProperty("--env-on-surface", onSurface);
  root.setProperty("--env-line", th.line || onSurface);
  root.setProperty("--env-font", `var(--font-${th.font || "body"})`);
  root.setProperty("--env-radius", `var(--r-${th.radius || "md"})`);
  const layout = menu.layout || {};
  root.setProperty("--unit", `${layout.gridUnitPx || 88}px`);
  root.setProperty("--gap", `${layout.gapPx ?? 8}px`);
  root.setProperty("--cols", String(layout.columns || 12));
  const sb = menu.sidebar;
  root.setProperty("--side-w", `${sb.widthPx || 72}px`);
  root.setProperty("--side-w-expanded", `${sb.widthExpandedPx || 240}px`);
  return luminance(surface) < 0.4;
}

// ---------- rendering ----------

function renderChrome(menu) {
  const s = ui();
  const html = document.documentElement;
  html.lang = state.lang;
  html.dir = state.lang === "ar" ? "rtl" : "ltr"; // dir=rtl flips the sidebar to the right
  document.body.dataset.theme = state.theme;

  $("hamburger-label").textContent = s.names;
  $("hamburger").setAttribute("aria-label", s.names);
  $("hamburger").setAttribute("aria-expanded", String(state.expanded));
  $("hamburger-icon").style.setProperty("--icon", `url("${ICON_ROOT}/${iconFiles.get("gateos:menu")}")`);
  $("sidebar").classList.toggle("expanded", state.expanded);
  $("shell").dataset.sidebarPos = menu.sidebar.position || "auto";
  document.querySelector(".skip").textContent = s.skip;
  $("taskbar").setAttribute("aria-label", s.taskbar);
  $("pins").setAttribute("aria-label", s.pins);
  $("search-label").textContent = s.search;
  $("search").placeholder = s.search;
  $("lang-toggle").textContent = s.lang;
  $("lang-toggle").setAttribute("lang", state.lang === "ar" ? "en" : "ar");
  $("theme-toggle").textContent = state.theme === "dark" ? s.themeDark : s.themeLight;
  $("theme-toggle").setAttribute("aria-pressed", String(state.theme === "dark"));
}

function envLabel(menu, envId) {
  const entry = menu.sidebar.entries.find((e) => e.id === envId);
  return entry ? tx(entry.label) : envId;
}

function renderSidebar(menu) {
  const list = $("env-list");
  list.replaceChildren();
  for (const entry of menu.sidebar.entries) {
    const label = tx(entry.label);
    const btn = el("button", {
      type: "button", class: "side-btn", "data-env": entry.id,
      "aria-label": label, title: label,
      "aria-current": entry.id === state.browsing ? "true" : false,
    });
    btn.append(iconNode(entry.icon, label), el("span", { class: "side-label" }, label));
    if (menu.sidebar.showStatusDots !== false && entry.id === state.active) {
      btn.append(el("span", { class: "dot", "aria-hidden": "true" }));
    }
    // Clicking only browses. It never switches the active environment.
    btn.addEventListener("click", () => browse(entry.id, `[data-env="${entry.id}"]`));
    list.append(btn);
  }

  const bottom = $("bottom-region");
  bottom.replaceChildren();
  for (const item of menu.bottomRegion.items) {
    const label = tx(item.label);
    const btn = el("button", {
      type: "button", class: "side-btn", "data-action": item.action,
      "aria-label": label, title: label,
      "aria-haspopup": item.action === "power" ? "menu" : false,
    });
    btn.append(iconNode(item.icon, label), el("span", { class: "side-btn-label side-label" }, label));
    btn.addEventListener("click", () => bottomAction(item, btn));
    bottom.append(btn);
  }
}

function renderHeader(menu) {
  const s = ui();
  $("env-title").textContent = tx(menu.meta.title);
  $("env-desc").textContent = tx(menu.meta.description);

  const activeMenu = menus.get(state.active) || menu;
  const browsingName = envLabel(activeMenu, state.browsing);
  const activeName = envLabel(activeMenu, state.active);
  $("state").textContent = `${s.browsing}: ${browsingName} / ${s.active}: ${activeName}`;
  $("env-now").textContent = `${s.env}: ${activeName}`;

  const row = $("goto-row");
  row.replaceChildren();
  const g = menu.sidebar.gotoButton;
  if (g && g.show !== false) {
    const btn = el("button", { type: "button", class: "btn primary", id: "goto" }, tx(g.label));
    btn.prepend(iconNode("gateos:goto", "", false));
    btn.querySelector(".icon").style.marginInlineEnd = "8px";
    if (state.browsing === state.active) {
      btn.disabled = true;
      btn.title = s.here;
    }
    btn.addEventListener("click", () => askSwitch(state.browsing, btn));
    row.append(btn);
  }
  const notice = $("notice");
  const text = state.notice || (state.browsing !== state.active ? s.still(activeName) : "");
  notice.hidden = !text;
  notice.textContent = text;
  const error = $("error");
  error.hidden = !state.error;
  error.textContent = state.error;
}

function tileBadges(tile) {
  const s = ui();
  const out = [];
  if (tile.kind === "app") {
    if (tile.provenance === "proprietary") out.push(s.userInstalled);
    if (tile.requiresEnvironment) out.push(s.needsEnv);
    if (tile.visibleWhen) out.push(s.ifInstalled);
  } else if (tile.kind === "live") {
    out.push(s.soon);
  } else if (tile.kind === "folder") {
    out.push(`${tile.children.length} ${s.items}`);
  }
  return out;
}

function tileNode(tile, defaultSize) {
  const s = ui();
  const size = tile.size || defaultSize || "small";
  const [w, h] = TILE_UNITS[size] || [1, 1];
  const label = tx(tile.label);
  const node = el("button", {
    type: "button", class: "tile", tabindex: "-1",
    "data-tile": tile.id, "data-kind": tile.kind, "data-size": size,
    "data-hidden-default": tile.hiddenByDefault ? "true" : false,
    "aria-label": label,
  });
  node.style.gridColumn = `span ${w}`;
  node.style.gridRow = `span ${h}`;
  node.append(iconNode(tile.icon, label, w >= 2));
  node.append(el("span", { class: "name" }, label));
  if (tile.kind === "live") {
    node.append(el("span", { class: "meta" }, tx(tile.placeholder)));
    node.append(el("span", { class: "meta" }, `${s.placeholder}: ${tile.providerId} / ${tile.component}`));
  }
  const badges = tileBadges(tile);
  if (badges.length) node.append(el("span", { class: "badge" }, badges.join(" · ")));
  node.addEventListener("click", () => activateTile(tile, node));
  node.addEventListener("focus", () => setRoving(node));
  return node;
}

function renderGroups(menu) {
  const pane = $("pane");
  pane.replaceChildren();
  const th = menu.theme;
  pane.dataset.template = th.template;
  pane.dataset.tileStyle = th.tileStyle || "flat";
  pane.dataset.density = th.density || "regular";
  pane.dataset.darkSurface = String(applyTheme(menu));

  const regions = { header: [], main: [], side: [] };
  for (const group of menu.groups) (regions[group.region] || regions.main).push(group);
  const board = el("div", { class: regions.side.length ? "board has-side" : "board" });
  for (const name of ["header", "main", "side"]) {
    if (!regions[name].length) continue;
    const col = el("div", { class: `region region-${name}` });
    for (const group of regions[name]) col.append(groupNode(group));
    board.append(col);
  }
  pane.append(board);
}

function groupNode(group) {
  const s = ui();
  const section = el("section", { class: "group", "data-group": group.id, "aria-labelledby": `h-${group.id}` });
  section.append(el("h2", { id: `h-${group.id}` }, tx(group.title)));
  const tiles = group.source === "static" ? (group.tiles || []) : [];
  if (!tiles.length) {
    // recents and frequent are generated at runtime by the real shell.
    section.append(el("p", { class: "empty" }, tx(group.emptyState) || s.empty));
    return section;
  }
  const grid = el("div", { class: "tiles", "data-presentation": group.presentation || "grid", role: "group", "aria-label": tx(group.title) });
  let openFolder = null;
  for (const tile of tiles.slice(0, group.max || 128)) {
    grid.append(tileNode(tile, group.defaultTileSize));
    if (tile.kind === "folder" && state.openFolder === tile.id) openFolder = tile;
  }
  section.append(grid);
  if (openFolder) {
    const box = el("div", { class: "folder-open" });
    const head = el("h3", {}, tx(openFolder.label));
    const close = el("button", { type: "button", class: "btn", style: "margin-inline-start:12px" }, s.close);
    close.addEventListener("click", () => closeFolder());
    head.append(close);
    const sub = el("div", { class: "tiles", "data-presentation": "grid" });
    for (const child of openFolder.children) sub.append(tileNode(child, "medium"));
    box.append(head, sub);
    section.append(box);
  }
  return section;
}

function renderPins() {
  const pins = $("pins");
  pins.replaceChildren();
  const menu = menus.get(state.active);
  if (!menu) return;
  const apps = [];
  for (const g of menu.groups) {
    for (const t of g.tiles || []) if (t.kind === "app") apps.push(t);
  }
  for (const app of apps.slice(0, 6)) {
    const label = tx(app.label);
    const btn = el("button", { type: "button", class: "pin", title: label });
    btn.append(iconNode(app.icon, label), el("span", {}, label));
    btn.addEventListener("click", () => note(ui().sim(label)));
    pins.append(btn);
  }
}

function render(focusSel) {
  const menu = menus.get(state.browsing);
  if (!menu) return;
  renderChrome(menu);
  renderSidebar(menu);
  renderHeader(menu);
  renderGroups(menu);
  renderPins();
  tickClock();
  const first = document.querySelector("#pane .tile");
  if (first) first.tabIndex = 0;
  if (focusSel) {
    const target = document.querySelector(focusSel);
    if (target) target.focus();
  }
}

// ---------- behaviour ----------

async function browse(envId, focusSel) {
  state.error = "";
  state.notice = "";
  state.openFolder = null;
  try {
    await loadMenu(envId);
  } catch (err) {
    state.error = `${ui().loadFail} (${err.message})`;
    renderHeader(menus.get(state.browsing));
    return;
  }
  state.browsing = envId; // browse only: state.active is untouched, nothing launches
  render(focusSel);
}

function note(text) {
  state.notice = text;
  const menu = menus.get(state.browsing);
  if (menu) renderHeader(menu);
}

function askSwitch(envId, opener) {
  const name = envLabel(menus.get(state.browsing), envId);
  openConfirm(ui().confirmTitle(name), ui().confirmBody(name), ui().confirmOk, opener, () => {
    state.active = envId; // simulated switch: only this label changes
    state.notice = "";
    render('[data-env="' + envId + '"]');
  });
}

function activateTile(tile, node) {
  const label = tx(tile.label);
  if (tile.kind === "folder") {
    state.openFolder = state.openFolder === tile.id ? null : tile.id;
    render(`[data-tile="${tile.id}"]`);
  } else if (tile.kind === "app") {
    if (tile.requiresEnvironment && state.browsing !== state.active) askSwitch(state.browsing, node);
    else note(ui().sim(label));
  } else if (tile.kind === "action" && tile.action === "browse-environment" && ENV_IDS.includes(tile.target)) {
    browse(tile.target);
  } else if (tile.kind === "live") {
    note(`${label}: ${tx(tile.placeholder)}`);
  } else {
    note(ui().sim(label));
  }
}

function closeFolder() {
  const id = state.openFolder;
  state.openFolder = null;
  render(id ? `[data-tile="${id}"]` : undefined);
}

// power submenu and other bottom-region actions
function bottomAction(item, btn) {
  const pop = $("power-menu");
  if (item.action !== "power") {
    closePower();
    note(ui().sim(tx(item.label)));
    return;
  }
  if (!pop.hidden) { closePower(); return; }
  pop.replaceChildren();
  for (const key of item.submenu || []) {
    const label = ui()[key] || key;
    const b = el("button", { type: "button", role: "menuitem" }, label);
    b.addEventListener("click", () => {
      closePower(btn);
      if (["logout", "reboot", "shutdown"].includes(key)) {
        openConfirm(label, ui().sim(label), ui().confirmOk, btn, () => note(ui().sim(label)));
      } else {
        note(ui().sim(label));
      }
    });
    pop.append(b);
  }
  pop.hidden = false;
  const r = btn.getBoundingClientRect();
  const rtl = document.documentElement.dir === "rtl";
  pop.style.bottom = `${window.innerHeight - r.bottom}px`;
  pop.style.insetInlineStart = "auto";
  pop.style.left = rtl ? "auto" : `${r.right + 4}px`;
  pop.style.right = rtl ? `${window.innerWidth - r.left + 4}px` : "auto";
  btn.setAttribute("aria-expanded", "true");
  pop.querySelector("button")?.focus();
}

function closePower(returnTo) {
  const pop = $("power-menu");
  if (pop.hidden) return;
  pop.hidden = true;
  document.querySelector('[data-action="power"]')?.setAttribute("aria-expanded", "false");
  (returnTo || document.querySelector('[data-action="power"]'))?.focus();
}

function openConfirm(title, body, okLabel, opener, onOk) {
  const dlg = $("confirm");
  lastOpener = opener;
  $("confirm-title").textContent = title;
  $("confirm-body").textContent = body;
  $("confirm-ok").textContent = okLabel;
  $("confirm-cancel").textContent = ui().cancel;
  $("confirm-ok").onclick = () => { dlg.close("ok"); onOk(); };
  $("confirm-cancel").onclick = () => dlg.close("cancel");
  dlg.showModal(); // Escape closes it natively
  $("confirm-cancel").focus();
}

// ---------- roving focus and arrow navigation ----------

function setRoving(node) {
  for (const t of document.querySelectorAll("#pane .tile")) t.tabIndex = t === node ? 0 : -1;
}

function moveFocus(from, key) {
  const tiles = [...document.querySelectorAll("#pane .tile")];
  const a = from.getBoundingClientRect();
  const ax = a.left + a.width / 2;
  const ay = a.top + a.height / 2;
  let best = null;
  let bestScore = Infinity;
  for (const t of tiles) {
    if (t === from) continue;
    const r = t.getBoundingClientRect();
    const dx = r.left + r.width / 2 - ax;
    const dy = r.top + r.height / 2 - ay;
    const [primary, cross] =
      key === "ArrowRight" ? [dx, dy] : key === "ArrowLeft" ? [-dx, dy] :
      key === "ArrowDown" ? [dy, dx] : [-dy, dx];
    if (primary <= 1) continue;
    const score = primary + 2 * Math.abs(cross);
    if (score < bestScore) { bestScore = score; best = t; }
  }
  if (best) { best.focus(); best.scrollIntoView({ block: "nearest", inline: "nearest" }); }
}

document.addEventListener("keydown", (ev) => {
  if ($("confirm").open) return; // native dialog handles Escape and Tab
  if (ev.key === "Escape") {
    if (!$("power-menu").hidden) { closePower(); ev.preventDefault(); return; }
    if (state.openFolder) { closeFolder(); ev.preventDefault(); return; }
    if (state.expanded) {
      state.expanded = false;
      $("sidebar").classList.remove("expanded");
      $("hamburger").setAttribute("aria-expanded", "false");
      $("hamburger").focus();
      ev.preventDefault();
    }
    return;
  }
  const pop = $("power-menu");
  if (!pop.hidden && (ev.key === "ArrowDown" || ev.key === "ArrowUp")) {
    const items = [...pop.querySelectorAll("button")];
    const i = items.indexOf(document.activeElement);
    const next = ev.key === "ArrowDown" ? (i + 1) % items.length : (i - 1 + items.length) % items.length;
    items[next].focus();
    ev.preventDefault();
    return;
  }
  const tile = ev.target.closest && ev.target.closest(".tile");
  if (tile && ["ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown"].includes(ev.key)) {
    ev.preventDefault();
    moveFocus(tile, ev.key);
  }
  // Enter and Space on a focused <button> fire click, which activates the tile.
});

document.addEventListener("click", (ev) => {
  if (!$("power-menu").hidden && !ev.target.closest("#power-menu") && !ev.target.closest('[data-action="power"]')) {
    $("power-menu").hidden = true;
  }
});

$("confirm").addEventListener("close", () => lastOpener && lastOpener.isConnected && lastOpener.focus());

// ---------- toggles, clock, start ----------

$("hamburger").addEventListener("click", () => {
  state.expanded = !state.expanded;
  $("sidebar").classList.toggle("expanded", state.expanded);
  $("hamburger").setAttribute("aria-expanded", String(state.expanded));
});

$("lang-toggle").addEventListener("click", () => {
  state.lang = state.lang === "en" ? "ar" : "en";
  render("#lang-toggle");
});

$("theme-toggle").addEventListener("click", () => {
  state.theme = state.theme === "light" ? "dark" : "light";
  render("#theme-toggle");
});

function tickClock() {
  const now = new Date();
  const c = $("clock");
  c.textContent = now.toLocaleTimeString(state.lang === "ar" ? "ar" : "en-GB", { hour: "2-digit", minute: "2-digit" });
  c.setAttribute("datetime", now.toISOString());
}
setInterval(tickClock, 15000);

async function start() {
  try {
    await loadIcons();
    await loadMenu(state.active);
  } catch (err) {
    const e = $("error");
    e.hidden = false;
    e.textContent = `${ui().loadFail} (${err.message})`;
    return;
  }
  render();
}
start();
