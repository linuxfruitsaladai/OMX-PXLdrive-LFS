#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
python3 tests/install.py
python3 tests/switcher_settings.py
tests/qml.sh
omarchy-plugin-validate .
for file in config/hypr/*.lua config/hypr/hyprdrive/*.lua config/omalattice/*.lua; do luac -p "$file"; done
for f in Panel.qml modules/overview/{OverviewButton,Settings}.qml modules/grid/{Widget,Service}.qml modules/switcher/src/Fathom.qml modules/motion/TrickyTiles.qml; do /usr/lib/qt6/bin/qmlformat "$f" >/dev/null; done
(
    cd modules/grid
    export OMALATTICE_CONFIG=/nonexistent
    lua tests/omarchy_integration.lua
    lua tests/hyprland_adapter.lua
)
native=modules/overview
testbin=$(mktemp)
trap 'test ! -f "$testbin" || unlink "$testbin"' EXIT
g++ -std=c++23 -I"$native/src/overview" "$native/tests/unit/lattice_fit_test.cpp" -lhyprutils -o "$testbin"
"$testbin" <tests/lattice-boxes.tsv
