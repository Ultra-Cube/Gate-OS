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

# Arabic glossary (EN → AR)

Scope: Arabic UI text in `menus/*/menu.json`, the Gate Menu plasmoid
(`L10n.js`), the web simulator (`web/gate-menu/app.js`), the `.desktop`
launchers and the Calamares slideshow.

This is a model-assisted editorial review, not a native-speaker sign-off. A
pass by a native Arabic speaker on a running system is still recommended for
context-dependent phrasing (see "Open points").

## Conventions

- Modern Standard Arabic, short UI register.
- Buttons and menu commands use the verbal noun (التبديل، الانتقال، التثبيت),
  not the imperative.
- Brand, product and app names stay in Latin script wherever the string has
  other Arabic words around it (Gate-OS, Ultra AI, Odoo, "Odoo غير متصل").
- Exception: `tests/test_menu_schema.py` requires every `ar` value in
  `menu.json` to contain Arabic script. For menu tiles whose label is only an
  app name (Steam, Blender, GIMP, Kate ...), the existing Arabic
  transliteration therefore stays. This conflicts with the Latin-only rule.
  To fix it, relax that test for name-only labels, then switch those tiles to
  the Latin names.
- Shadda is written only where it disambiguates (مثبّت / مثبّتة / يثبّته).
  No tatweel. No Persian/Urdu letters (ی ک). Western digits.
- Placeholders (`%1`, `${e}`, `${what}`) are preserved exactly.

## Terms

| English | Arabic | Notes |
|---|---|---|
| Environment | البيئة / بيئة العمل | "بيئات العمل" in launcher text where "environment" alone would be ambiguous. Feminine. |
| Switch (environment) | التبديل | Not "تحويل". Button: تبديل. Progress: جارٍ التبديل إلى %1… |
| Go to this environment | الانتقال إلى هذه البيئة | Navigation, not a switch. Verbal noun. |
| Everyday | اليومية | Environment name, feminine to agree with البيئة. Was اليومي. |
| Gaming | الألعاب | |
| Development | التطوير | |
| Design | التصميم | |
| Media | الوسائط | |
| Security | الأمان | |
| Business | الأعمال | |
| Settings | الإعدادات | |
| Files | الملفات | |
| User | المستخدم | |
| Power | الطاقة | |
| Lock | قفل | |
| Log out | تسجيل الخروج | |
| Suspend | تعليق | Was إسبات, which means hibernate. |
| Restart | إعادة التشغيل | |
| Shut down | إيقاف التشغيل | |
| Back to desktop | العودة إلى سطح المكتب | |
| Search | بحث | |
| Pinned | المثبّتة | |
| Recent | الأخيرة | Also used for "recent projects" and "recent sessions". |
| Install / installation | تثبيت | |
| Installer | المثبّت | |
| Not installed | غير مثبّت | |
| Open source | مفتوح المصدر | |
| Proprietary | مغلق المصدر | |
| Terminal | الطرفية | |
| Shell (command shell) | الصدفة | Distinct from الطرفية (terminal). |
| Documents | المستندات | |
| Spreadsheets | الجداول الحسابية | |
| Presentations | العروض التقديمية | |
| Calendar | التقويم | |
| Mail | البريد | |
| Tools | الأدوات | |
| Utilities | الأدوات المساعدة | Kept apart from الأدوات. |
| Services | الخدمات | |
| Containers | الحاويات | |
| Repository | المستودع | |
| Library | المكتبة | |
| Status | الحالة | |
| Queue | طابور | قائمة means "list/menu", so it is not used for queues. |
| Tiles | مربعات | Not بلاطات. |
| Provider | المزود | |
| Orchestrator | المنسق | |
| Simulator / simulated | المحاكي / محاكاة | |
| Placeholder | عنصر نائب | |
| Not connected | غير متصل / غير متصلة | Agrees with the noun's grammatical gender. |
| Controller (game) | وحدة التحكم | |
| IDE | بيئة التطوير المتكاملة | Written out in full. |
| Digest (hash) | قيمة التجزئة | |
| Signed pack | حزمة موقّعة | |

## Open points for a native-speaker pass

- تعليق (suspend), الصدفة (shell) and الأدوات المساعدة (utilities) are
  defensible choices, but KDE and GNOME locales are not fully consistent here.
- الأرقام الرئيسية, لوحة تنفيذية and مربعات كبيرة are idiomatic guesses for
  design phrases that have no fixed Arabic equivalent.
- Calamares slideshow text is centred and the layout is mirrored for `ar`.
  Check the rendering on a real installer, since `Qt.locale()` reports the
  locale Calamares itself runs in.
- `branding.desc` holds only product names, versions and URLs, so it has no
  Arabic text. A comment there says so.
