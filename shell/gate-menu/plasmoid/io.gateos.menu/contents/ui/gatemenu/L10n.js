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

.pragma library

// Menu text objects carry {key, en, ar, ...extra locales}. Chrome strings (buttons the shell
// itself draws) live here because they are not part of any menu.json.

var chrome = {
    stillIn: {en: "You are still in %1", ar: "ما زلت في %1"},
    goto: {en: "Go to this environment", ar: "الانتقال إلى هذه البيئة"},
    switchTitle: {en: "Switch to %1?", ar: "التبديل إلى %1؟"},
    switchBody: {en: "The current environment stops and %1 starts.", ar: "ستتوقف البيئة الحالية وتبدأ %1."},
    switching: {en: "Switching to %1…", ar: "جارٍ التبديل إلى %1…"},
    failed: {en: "Could not switch to %1. You are still in the previous environment.", ar: "تعذر التبديل إلى %1. ما زلت في البيئة السابقة."},
    powerTitle: {en: "%1?", ar: "%1؟"},
    confirm: {en: "Confirm", ar: "تأكيد"},
    cancel: {en: "Cancel", ar: "إلغاء"},
    loadFailed: {en: "Could not load this menu", ar: "تعذر تحميل هذه القائمة"},
    notInstalled: {en: "Not installed", ar: "غير مثبّت"},
    proprietary: {en: "Proprietary, user-installed", ar: "مغلق المصدر، يثبّته المستخدم"},
    lock: {en: "Lock", ar: "قفل"},
    logout: {en: "Log out", ar: "تسجيل الخروج"},
    suspend: {en: "Suspend", ar: "تعليق"},
    reboot: {en: "Restart", ar: "إعادة التشغيل"},
    shutdown: {en: "Shut down", ar: "إيقاف التشغيل"},
    enterActive: {en: "You're in %1", ar: "أنت في %1"},
    enterRetry: {en: "Retry", ar: "إعادة المحاولة"},
    enterUnavailable: {en: "Unavailable", ar: "غير متاح"},
    enterDetails: {en: "Details", ar: "التفاصيل"},
    searchPlaceholder: {en: "Search apps, files, settings…", ar: "ابحث في التطبيقات والملفات والإعدادات…"},
    viewPinned: {en: "Pinned", ar: "المثبتة"},
    viewAllApps: {en: "All apps", ar: "كل التطبيقات"},
    viewWidgets: {en: "Widgets", ar: "الودجات"},
    confirmStarts: {en: "Starts: %1", ar: "يبدأ: %1"},
    confirmPauses: {en: "Pauses: %1", ar: "يوقف مؤقتاً: %1"},
    confirmStops: {en: "Stops: %1", ar: "يوقف: %1"},
    rollbackNote: {en: "If the switch fails, everything is rolled back automatically.", ar: "إذا فشل التبديل، يُستعاد كل شيء تلقائياً."},
    backToDesktop: {en: "Back to main desktop", ar: "العودة إلى سطح المكتب الرئيسي"},
    loading: {en: "Loading…", ar: "جارٍ التحميل…"},
    searchEmpty: {en: "No matches", ar: "لا توجد نتائج"},
    searchResults: {en: "Results", ar: "النتائج"},
    close: {en: "Close", ar: "إغلاق"},
    edit: {en: "Edit", ar: "تخصيص"},
    editSave: {en: "Save", ar: "حفظ"},
    editSaving: {en: "Saving…", ar: "جارٍ الحفظ…"},
    editCancel: {en: "Cancel edit", ar: "إلغاء التخصيص"},
    editHint: {en: "Editing — tap a tile or group title to change it. Changes preview live; Save keeps them.", ar: "وضع التخصيص — المس بلاطة أو عنوان مجموعة لتغييرها. تُعرض التغييرات مباشرة؛ الحفظ يُبقيها."},
    editHidden: {en: "Hidden (%1) — tap to restore", ar: "مخفية (%1) — المس للاستعادة"},
    editFailed: {en: "Could not update the menu preview", ar: "تعذر تحديث معاينة القائمة"},
    pinTaskbar: {en: "Pin to taskbar", ar: "تثبيت في شريط المهام"},
    unpinTaskbar: {en: "Unpin from taskbar", ar: "إزالة من شريط المهام"},
    hideTile: {en: "Hide", ar: "إخفاء"},
    unhideTile: {en: "Show again", ar: "إظهار مجدداً"},
    moveEarlier: {en: "Move earlier", ar: "نقل إلى الأمام"},
    moveLater: {en: "Move later", ar: "نقل إلى الخلف"},
    collapseGroup: {en: "Collapse group", ar: "طي المجموعة"},
    expandGroup: {en: "Expand group", ar: "توسيع المجموعة"},
    rename: {en: "Rename", ar: "إعادة تسمية"},
    newName: {en: "New name", ar: "الاسم الجديد"},
    resizeTile: {en: "Resize tile", ar: "تغيير حجم البلاطة"},
    resetToDefault: {en: "Reset to default", ar: "استعادة الافتراضي"},
    // Arabic for updateAvailable/updateAvailableVersion is a machine draft: native review pending.
    updateAvailable: {en: "Update available", ar: "يتوفر تحديث"},
    updateAvailableVersion: {en: "Update available: %1", ar: "يتوفر تحديث: %1"},
    providerConsent: {en: "Tap to allow access", ar: "المس للسماح بالوصول"}
}

function isArabic(localeName) {
    return String(localeName).indexOf("ar") === 0
}

// Resolve a menu text object for a localeName such as "ar_SA" or "en_US".
function text(t, localeName) {
    if (!t)
        return ""
    if (isArabic(localeName))
        return t.ar || t.en || ""
    var lang = String(localeName).split("_")[0]
    return t[lang] || t.en || ""
}

function chromeText(name, localeName, arg) {
    var entry = chrome[name]
    if (!entry)
        return name
    var s = isArabic(localeName) ? entry.ar : entry.en
    return arg === undefined ? s : s.replace("%1", arg)
}
