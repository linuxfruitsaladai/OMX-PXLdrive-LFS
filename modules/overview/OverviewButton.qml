import "../motion" as MotionUI
import QtQuick
import QtQuick.Effects
import Quickshell
import Quickshell.Hyprland
import Quickshell.Io
import Quickshell.Services.UPower
import qs.Commons
import qs.Commons as Commons
import qs.Ui

// One bar icon owns the settings window. Keep the motion and power
// controllers alive across visits, unloading the panel after pending saves.
Panel {
  id: root
  moduleName: "omx.pxldrive"
  ipcTarget: "omx.pxldrive"
  manageIpc: false

  readonly property bool onBattery: UPower.onBattery === true
  // Kept loaded after a close long enough for the exit animation to finish;
  // KeyboardPanel's card fade is 140 ms, the content's own exit a little less.
  // Set by the `icons` IPC call; PXLdrivePanel takes it (and clears it).
  property string pendingIconApp: ""

  // The setting, read from the plugin: on until it says off, so a plugin
  // that is not loaded (or older than the setting) leaves the button there.
  property bool trayShown: true
  property bool menuOpen: false
  property string version: ""

  visible: trayShown
  implicitWidth: trayShown ? button.implicitWidth : 0
  implicitHeight: button.implicitHeight

  // Beside this file: bin/ is ui/bin in a marketplace checkout and bin/ in a
  // copied panel alike.
  function binPath(name) {
    return decodeURIComponent(String(Qt.resolvedUrl("bin/" + name)).replace(/^file:\/\//, ""))
  }

  // hdpanel reloads Hyprland when the setting changes (its KEY_META
  // reload=True), so a reload is when to look again.
  Process {
    id: trayRead
    command: ["hyprctl", "getoption", "plugin:hyprdrive:general:tray_icon", "-j"]
    stdout: StdioCollector {
      onStreamFinished: {
        try {
          var d = JSON.parse(text)
          var v = d.bool !== undefined ? d.bool : d.int
          if (v !== undefined) root.trayShown = v === true || v === 1
        } catch (e) {}
      }
    }
  }

  Process {
    id: versionRead
    command: [root.binPath("hyprdrive"), "version"]
    stdout: StdioCollector {
      onStreamFinished: {
        var v = text.trim()
        if (v !== "" && v !== "unknown") root.version = v
      }
    }
  }

  Component.onCompleted: {
    trayRead.running = true
    versionRead.running = true
  }

  Connections {
    target: Hyprland
    function onRawEvent(event) {
      if (event.name === "configreloaded" && !trayRead.running) trayRead.running = true
    }
  }

  MotionUI.TrickyTiles {
    bar: root.bar
    embeddedSlot: panelLoader.item ? panelLoader.item.motionSlot : null
    onOpenRequested: root.navigate("motion")
    onCloseRequested: root.close()
    onSwitchRequested: direction => root.switchPanel(direction)
  }

  function navigate(section) {
    root.open()
    if (panelLoader.item) panelLoader.item.goTo(section)
  }

  function menuAction(id) {
    root.menuOpen = false
    if (id === "settings") {
      root.open()
    } else if (id === "overview") {
      // What tapping Super does (OverviewGesture.cpp: "toggle all").
      Quickshell.execDetached(["hyprctl", "dispatch", "hl.plugin.hyprdrive.overview(\"toggle all\")"])
    } else if (id === "about") {
      root.navigate("about")
    } else if (id === "apps") {
      Quickshell.execDetached(["hyprctl", "dispatch", 'hl.plugin.hyprdrive.overview("apps all")'])
    } else if (id === "quit") {
      // Off for good, through the setting (40-panel.lua: a reload and a
      // relogin keep it off); hdpanel's reload tells the other monitors' bars.
      root.trayShown = false
      Quickshell.execDetached([root.binPath("hdpanel"), "set", "plugin:hyprdrive:general:tray_icon", "false"])
      Quickshell.execDetached(["notify-send", "-a", "PXLdrive", "Tray icon off",
                               "Turn it back on in PXLdrive Settings > General > Show tray icon (open them with: omarchy shell omx.pxldrive open)."])
    }
  }

  onOpenedChanged: {
    if (opened) {
      lingerTimer.stop()
      panelLoader.active = true
    } else {
      lingerTimer.restart()
    }
  }

  Timer {
    id: lingerTimer
    interval: 260
    onTriggered: {
      if (panelLoader.item && panelLoader.item.savingModule) restart()
      else if (!root.opened) panelLoader.active = false
    }
  }

  // Battery / AC profile auto-apply works with the panel closed. A flaky USB-C
  // source flips onBattery several times a second, and every applied profile
  // rewrites 40-panel.lua (a full Hyprland reload): apply once the power state
  // has held still. hdpanel reads the settled state and the mode itself, and
  // does nothing when the mode is forced or no profile is saved.
  onOnBatteryChanged: profileSettle.restart()

  Timer {
    id: profileSettle
    interval: 4000
    onTriggered: Quickshell.execDetached(["bash", "-lc",
      'c="$HOME/.config/omarchy/plugins/omx.pxldrive/modules/overview/bin/hdpanel"; ' +
      '[ -x "$c" ] || c="$HOME/.local/lib/hyprdrive/hdpanel"; ' +
      '[ -x "$c" ] && exec "$c" profile-auto'])
  }

  IpcHandler {
    target: root.ipcTarget
    function open(): void { root.open() }
    function close(): void { root.close() }
    function show(): void { root.open() }
    function hide(): void { root.close() }
    function toggle(): void { root.toggle() }
    // The dock's Get Info -> App Icon: open on Icons with this app chosen.
    function icons(appId: string): void { root.pendingIconApp = appId; root.open() }
  }

  // The bar icon is hyprdrive's own mark rather than a font glyph (user,
  // 2026-09-12). It ships as an alpha mask and is TINTED to the bar's colour
  // the way the tray tints symbolic icons, so light and dark themes and the
  // opened state all behave as the glyph they replace did.
  Translations { id: strings; directory: Qt.resolvedUrl("../../i18n") }
  BarIconButton {
    id: button
    anchors.fill: parent
    bar: root.bar
    tooltipText: strings.t("tooltip")
    active: root.opened || root.menuOpen
    onPressed: function(b) {
      if (b === Qt.RightButton) root.menuOpen = !root.menuOpen
      else { root.menuOpen = false; root.toggle() }
    }

    iconComponent: Component {
      Item {
        Image {
          id: mark
          anchors.fill: parent
          source: Qt.resolvedUrl("pxl.svg")
          sourceSize: Qt.size(128, 128)
          fillMode: Image.PreserveAspectFit
          smooth: true
          mipmap: true
          visible: false
        }

        MultiEffect {
          anchors.fill: mark
          source: mark
          colorization: 1.0
          colorizationColor: button.active && button.useActiveColor ? button.activeColor : button.foreground
        }
      }
    }
  }

  // The right-click menu: the Omarchy tray's menu card and rows (Tray.qml),
  // so it reads as one of the bar's own. Its owner closes only the menu
  // (PopupCard's close() calls owner.close(), which on root would be the
  // settings panel's).
  QtObject {
    id: menuOwner
    function close() { root.menuOpen = false }
  }

  readonly property color menuForeground: root.bar ? root.bar.foreground : Commons.Color.foreground
  readonly property string menuFont: root.bar ? root.bar.fontFamily : Style.font.family
  readonly property var menuRows: [
    { id: "settings", label: "Settings\u2026" },
    { id: "overview", label: "Open Overview" },
    { id: "apps", label: "Applications Only" },

    { sep: true },
    { id: "about", label: "About PXLdrive" },
    { sep: true },
    { id: "quit", label: "Quit Tray Icon" }
  ]

  PopupCard {
    id: trayMenu
    anchorItem: button
    owner: menuOwner
    bar: root.bar
    open: root.menuOpen && root.trayShown
    padding: Style.space(8)
    borderColor: Qt.rgba(root.menuForeground.r, root.menuForeground.g, root.menuForeground.b, 0.45)
    contentWidth: trayMenu.fittedContentWidth(Style.space(232))
    contentHeight: trayMenu.fittedContentHeight(menuColumn.implicitHeight, Style.space(420))

    Column {
      id: menuColumn
      anchors.left: parent.left
      anchors.right: parent.right
      spacing: 0

      Repeater {
        model: root.menuRows

        delegate: Item {
          id: menuRow
          required property var modelData
          width: menuColumn.width
          implicitHeight: modelData.sep ? Style.space(11) : Style.space(30)

          Rectangle {
            visible: menuRow.modelData.sep === true
            anchors.left: parent.left
            anchors.leftMargin: Style.space(10)
            anchors.right: parent.right
            anchors.rightMargin: Style.space(10)
            anchors.verticalCenter: parent.verticalCenter
            height: 1
            color: Commons.Color.popups.border
            opacity: 0.45
          }

          Rectangle {
            visible: menuRow.modelData.sep !== true
            anchors.fill: parent
            radius: Math.max(2, Style.cornerRadius)
            color: rowMouse.containsMouse ? Style.hoverFillFor(root.menuForeground, root.menuForeground) : "transparent"
          }

          Text {
            visible: menuRow.modelData.sep !== true
            anchors.verticalCenter: parent.verticalCenter
            anchors.left: parent.left
            anchors.leftMargin: Style.space(28)
            anchors.right: parent.right
            anchors.rightMargin: Style.space(8)
            textFormat: Text.PlainText
            text: menuRow.modelData.label || ""
            color: root.menuForeground
            font.family: root.menuFont
            font.pixelSize: Style.font.bodySmall
            elide: Text.ElideRight
          }

          MouseArea {
            id: rowMouse
            anchors.fill: parent
            hoverEnabled: true
            enabled: menuRow.modelData.sep !== true
            cursorShape: Qt.PointingHandCursor
            onClicked: root.menuAction(menuRow.modelData.id)
          }
        }
      }
    }
  }

  Loader {
    id: panelLoader
    active: false || (item && item.savingModule)
    source: Qt.resolvedUrl("Settings.qml")
    visible: false
    onLoaded: {
      item.host = root
      item.anchorItem = button
    }
  }
}
