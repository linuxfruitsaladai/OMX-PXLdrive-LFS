import QtQuick
import qs.Ui
import "modules/overview" as OverviewUI

BarWidget {
    id: root
    moduleName: "omx.pxldrive"
    implicitWidth: unified.implicitWidth
    implicitHeight: unified.implicitHeight

    OverviewUI.OverviewButton {
        id: unified
        anchors.fill: parent
        bar: root.bar
    }
}
