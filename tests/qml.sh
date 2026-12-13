#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
sandbox=$(mktemp -d)
trap 'rm -r -- "$sandbox"' EXIT
for dir in Commons Ui services; do ln -s "/usr/share/omarchy/shell/$dir" "$sandbox/$dir"; done
cat >"$sandbox/shell.qml" <<'QML'
import QtQuick
import Quickshell
ShellRoot {
    Component.onCompleted: {
        for (const name of ["Panel.qml", "modules/grid/Widget.qml", "modules/switcher/src/SwitcherSettings.qml", "modules/motion/hosts/StockHost.qml", "modules/overview/Settings.qml", "modules/grid/Service.qml", "modules/switcher/src/Fathom.qml"]) {
            const component = Qt.createComponent("file://" + Quickshell.env("PXL_ROOT") + "/" + name)
            if (component.status !== Component.Ready) {
                console.error(name, component.errorString())
                Qt.callLater(Qt.quit)
                return
            }
        }
        console.log("PXL QML ready")
        Qt.callLater(Qt.quit)
    }
}
QML
PXL_ROOT="${PXL_ROOT:-$PWD}" timeout 10 qs -p "$sandbox" >"$sandbox/log" 2>&1 || { cat "$sandbox/log"; exit 1; }
grep 'PXL QML ready' "$sandbox/log" || { cat "$sandbox/log"; exit 1; }
