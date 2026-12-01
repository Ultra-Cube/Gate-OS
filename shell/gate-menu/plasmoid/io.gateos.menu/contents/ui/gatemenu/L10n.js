.pragma library

// Menu text objects carry {key, en, ar, ...extra locales}. Chrome strings (buttons the shell
// itself draws) live here because they are not part of any menu.json.

var chrome = {
    stillIn: {en: "You are still in %1", ar: "ما زلت في %1"},
    goto: {en: "Go to this environment", ar: "انتقل إلى هذه البيئة"},
    switchTitle: {en: "Switch to %1?", ar: "الانتقال إلى %1؟"},
    switchBody: {en: "The current environment stops and %1 starts.", ar: "ستتوقف البيئة الحالية وتبدأ %1."},
    switching: {en: "Switching to %1…", ar: "جارٍ الانتقال إلى %1…"},
    failed: {en: "Could not switch to %1. You are still in the previous environment.", ar: "تعذر الانتقال إلى %1. لا تزال في البيئة السابقة."},
    powerTitle: {en: "%1?", ar: "%1؟"},
    confirm: {en: "Confirm", ar: "تأكيد"},
    cancel: {en: "Cancel", ar: "إلغاء"},
    loadFailed: {en: "Could not load this menu", ar: "تعذر تحميل هذه القائمة"},
    notInstalled: {en: "Not installed", ar: "غير مثبّت"},
    proprietary: {en: "Proprietary, user-installed", ar: "مغلق المصدر، يثبّته المستخدم"},
    lock: {en: "Lock", ar: "قفل"},
    logout: {en: "Log out", ar: "تسجيل الخروج"},
    suspend: {en: "Suspend", ar: "إسبات"},
    reboot: {en: "Restart", ar: "إعادة التشغيل"},
    shutdown: {en: "Shut down", ar: "إيقاف التشغيل"}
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
