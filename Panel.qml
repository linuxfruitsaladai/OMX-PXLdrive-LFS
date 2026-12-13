import QtQuick
import "modules/grid" as GridUI
import "modules/overview" as OverviewUI
import "modules/motion" as MotionUI
import Quickshell
import qs.Commons
import qs.Ui

BarWidget {
    id: root
    moduleName: "omx.pxldrive"
    implicitWidth: controls.implicitWidth
    implicitHeight: controls.implicitHeight
    Translations { id: strings; directory: Qt.resolvedUrl("i18n") }
    Row {
      id: controls
      anchors.centerIn: parent
      WidgetButton {
        id: button
        anchors.verticalCenter: parent.verticalCenter
        bar: root.bar
        text: "PXL"
        tooltipText: strings.t("tooltip")
        onPressed: function(mouseButton) {
            const action = mouseButton === Qt.RightButton ? "apps all" : "toggle all"
            Quickshell.execDetached(["hyprctl", "dispatch", 'hl.plugin.hyprdrive.overview("' + action + '")'])
        }
      }
      GridUI.Widget { bar: root.bar; anchors.verticalCenter: parent.verticalCenter }
      OverviewUI.OverviewButton { bar: root.bar; anchors.verticalCenter: parent.verticalCenter }
      MotionUI.TrickyTiles { bar: root.bar; anchors.verticalCenter: parent.verticalCenter }
    }
}
