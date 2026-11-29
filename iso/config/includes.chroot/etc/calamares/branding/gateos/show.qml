/* Gate-OS installer slideshow.
 *
 * Deliberately plain: text about what is actually being installed, not
 * marketing for features that do not exist yet. Every claim here is one the
 * image can back up — the environments ship as signed packs after install,
 * and that is what it says.
 */
import QtQuick 2.5;
import calamares.slideshow 1.0;

Presentation {
    id: presentation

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

                Text {
                    text: "One install, many workstations"
                    color: "#f4f1ea"
                    font.pixelSize: 26
                    font.bold: true
                    horizontalAlignment: Text.AlignHCenter
                    width: parent.width
                }
                Text {
                    text: "Gate-OS switches between work environments — everyday, "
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

                Text {
                    text: "Environments arrive after install"
                    color: "#f4f1ea"
                    font.pixelSize: 26
                    font.bold: true
                    horizontalAlignment: Text.AlignHCenter
                    width: parent.width
                }
                Text {
                    text: "This image carries the base system and the Gate-OS "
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

                Text {
                    text: "Free and open source"
                    color: "#f4f1ea"
                    font.pixelSize: 26
                    font.bold: true
                    horizontalAlignment: Text.AlignHCenter
                    width: parent.width
                }
                Text {
                    text: "Gate-OS is built by Ultra Cube and belongs to the Ultra "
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
