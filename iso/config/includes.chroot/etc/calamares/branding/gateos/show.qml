// ╔══════════════════════════════════════════════════════════════════════════╗
// ║                                                                          ║
// ║   ██████╗  █████╗ ████████╗███████╗     ██████╗ ███████╗                 ║
// ║  ██╔════╝ ██╔══██╗╚══██╔══╝██╔════╝    ██╔═══██╗██╔════╝                 ║
// ║  ██║  ███╗███████║   ██║   █████╗      ██║   ██║███████╗                 ║
// ║  ██║   ██║██╔══██║   ██║   ██╔══╝      ██║   ██║╚════██║                 ║
// ║  ╚██████╔╝██║  ██║   ██║   ███████╗    ╚██████╔╝███████║                 ║
// ║   ╚═════╝ ╚═╝  ╚═╝   ╚═╝   ╚══════╝     ╚═════╝ ╚══════╝                 ║
// ║                                                                          ║
// ║ Project   : Gate OS — Modular Operating System                           ║
// ║ Developer : Ultra Cube Tech — ucubetech.com                              ║
// ║ Team      : Ultra Zone Team — ultra-zone.ucubetech.com                   ║
// ║ GitHub Org: github.com/Ultra-Cube                                        ║
// ║ Repository: github.com/Ultra-Cube/Gate-OS                                ║
// ║ Copyright : (c) Ultra Cube Tech — All rights reserved                    ║
// ║ [UCUBETECH-COPYRIGHT]                                                    ║
// ║                                                                          ║
// ╚══════════════════════════════════════════════════════════════════════════╝

/* Gate-OS installer slideshow.
 *
 * Deliberately plain: text about what is actually being installed, not
 * marketing for features that do not exist yet. Every claim here is one the
 * image can back up — the environments ship as signed packs after install,
 * and that is what it says.
 *
 * Text is English, with an Arabic variant shown when the installer locale
 * starts with "ar" (Qt.locale() is the locale Calamares runs in). Arabic
 * slides mirror their layout so the text reads right to left.
 */
import QtQuick 2.5;
import calamares.slideshow 1.0;
Presentation {
    id: presentation
    property bool isArabic: Qt.locale().name.indexOf("ar") === 0
    Timer {
        interval: 9000
        running: presentation.activatedInCalamares
        repeat: true
        onTriggered: presentation.goToNextSlide()
    }
    Slide {
        Rectangle {
            anchors.fill: parent
            color: "#17202a"
            Column {
                anchors.centerIn: parent
                spacing: 18
                width: parent.width * 0.8
                LayoutMirroring.enabled: presentation.isArabic
                LayoutMirroring.childrenInherit: true
                Text {
                    text: presentation.isArabic
                        ? "تثبيت واحد وبيئات عمل متعددة"
                        : "One install, many workstations"
                    color: "#f4f1ea"
                    font.pixelSize: 26
                    font.bold: true
                    horizontalAlignment: Text.AlignHCenter
                    width: parent.width
                }
                Text {
                    text: presentation.isArabic
                        ? "يتيح Gate-OS التبديل بين بيئات العمل: اليومية والألعاب "
                            + "والتطوير والتصميم والوسائط والأمان والأعمال، "
                            + "دون إعادة التشغيل ودون تثبيت ثانٍ."
                        : "Gate-OS switches between work environments — everyday, "
                            + "gaming, development, design, media, security, business — "
                            + "without rebooting and without a second installation."
                    color: "#d8d0c3"
                    font.pixelSize: 16
                    wrapMode: Text.WordWrap
                    horizontalAlignment: Text.AlignHCenter
                    width: parent.width
                }
            }
        }
    }
    Slide {
        Rectangle {
            anchors.fill: parent
            color: "#17202a"
            Column {
                anchors.centerIn: parent
                spacing: 18
                width: parent.width * 0.8
                LayoutMirroring.enabled: presentation.isArabic
                LayoutMirroring.childrenInherit: true
                Text {
                    text: presentation.isArabic
                        ? "تصل البيئات بعد التثبيت"
                        : "Environments arrive after install"
                    color: "#f4f1ea"
                    font.pixelSize: 26
                    font.bold: true
                    horizontalAlignment: Text.AlignHCenter
                    width: parent.width
                }
                Text {
                    text: presentation.isArabic
                        ? "تحتوي هذه الصورة على النظام الأساسي ومدير Gate-OS. "
                            + "تُنزَّل كل بيئة عند الطلب على شكل حزمة موقّعة "
                            + "ومثبّتة بقيمة تجزئة، فيبقى التثبيت صغيراً "
                            + "ولا تنزّل إلا ما تستخدمه."
                        : "This image carries the base system and the Gate-OS "
                            + "manager. Each environment is downloaded on demand as a "
                            + "signed, digest-pinned pack, so the installation stays "
                            + "small and you only fetch what you use."
                    color: "#d8d0c3"
                    font.pixelSize: 16
                    wrapMode: Text.WordWrap
                    horizontalAlignment: Text.AlignHCenter
                    width: parent.width
                }
            }
        }
    }
    Slide {
        Rectangle {
            anchors.fill: parent
            color: "#17202a"
            Column {
                anchors.centerIn: parent
                spacing: 18
                width: parent.width * 0.8
                LayoutMirroring.enabled: presentation.isArabic
                LayoutMirroring.childrenInherit: true
                Text {
                    text: presentation.isArabic
                        ? "حر ومفتوح المصدر"
                        : "Free and open source"
                    color: "#f4f1ea"
                    font.pixelSize: 26
                    font.bold: true
                    horizontalAlignment: Text.AlignHCenter
                    width: parent.width
                }
                Text {
                    text: presentation.isArabic
                        ? "طوّرت Ultra Cube نظام Gate-OS، وهو ينتمي إلى مجتمع "
                            + "Ultra Zone. كل ما في هذه الصورة مفتوح المصدر، "
                            + "وأي برنامج مغلق المصدر تختار تثبيته بنفسك ولا "
                            + "يُعاد توزيعه هنا."
                        : "Gate-OS is built by Ultra Cube and belongs to the Ultra "
                            + "Zone community. Everything in this image is open source; "
                            + "anything proprietary is something you choose to install "
                            + "yourself, never something redistributed here."
                    color: "#d8d0c3"
                    font.pixelSize: 16
                    wrapMode: Text.WordWrap
                    horizontalAlignment: Text.AlignHCenter
                    width: parent.width
                }
                Text {
                    text: "ultra-zone.ucubetech.com"
                    color: "#d9583f"
                    font.pixelSize: 14
                    horizontalAlignment: Text.AlignHCenter
                    width: parent.width
                }
            }
        }
    }
    function onActivate() {
        presentation.currentSlide = 0;
    }
    function onLeave() {
    }
}
