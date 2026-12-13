import QtQuick
import Quickshell.Io
import qs.Ui
import qs.Commons
import qs.Commons as Commons
import "../../grid" as GridUI

Column {
  id: root
  spacing: Style.space(12)
  readonly property bool saving: writer.running
  property bool failed: false
  Appearance { id: prefs }

  function save(key, value) {
    if (saving) return
    failed = false
    const script = decodeURIComponent(Qt.resolvedUrl("../settings.py").toString().replace(/^(file|qs):\/\//, ""))
    writer.command = ["/usr/bin/python3", script, key, String(value)]
    writer.running = true
  }
  Process {
    id: writer
    onExited: (code, status) => root.failed = code !== 0 || status !== 0
  }

  Repeater {
    model: [
      {key:"layout", label:"Arrange cards in a row", note:"Turn off for a depth stack.", field:"rowLayout", choices:["stack","row"]},
      {key:"card-fit", label:"Match each window’s shape", note:"Turn off to use the screen’s aspect ratio.", field:"cardFitsWindow", choices:["screen","window"]},
      {key:"card-background", label:"Show card backgrounds", field:"cardBackground"},
      {key:"show-scratchpads", label:"Include scratchpads", field:"showScratchpads"},
      {key:"open-on-single", label:"Open with one window", field:"openOnSingle"},
      {key:"corner-radius", label:"Corner radius", field:"cornerRadius", size:true},
      {key:"border-width", label:"Border width", field:"borderWidth", size:true},
      {key:"card-padding", label:"Card padding", field:"cardPadding", size:true}
    ]
    delegate: GridUI.SettingRow {
      required property var modelData
      readonly property var current: prefs[modelData.field]
      width: root.width
      enabled: !root.saving
      label: modelData.label
      note: current === -1 ? "Automatic padding follows screen size." : modelData.note || ""
      foreground: Commons.Color.popups.text
      isToggle: !modelData.size
      checked: current === true
      value: modelData.size ? Math.max(0, current) : 0
      suffix: " px"
      to: 512
      onEdited: next => root.save(modelData.key, modelData.choices ? modelData.choices[Number(next)] : next)
    }
  }
  Button {
    text: "Restore theme settings"
    enabled: !root.saving
    onClicked: root.save("reset", "")
  }
  Text {
    visible: root.failed
    width: parent.width
    wrapMode: Text.WordWrap
    color: Commons.Color.urgent
    text: "Could not save. Check permissions and TOML syntax in ~/.config/omarchy/shell.toml."
  }
}
