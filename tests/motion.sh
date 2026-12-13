#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
node --test modules/motion/tests/*.cjs modules/switcher/tests/logic.test.js
bash modules/switcher/tests/qml/run.sh
(
  cd modules/grid
  export OMALATTICE_CONFIG=/nonexistent
  for test in run hover pan_direction pan_lifecycle persist settings; do lua "tests/$test.lua"; done
  QT_QPA_PLATFORM=offscreen /usr/lib/qt6/bin/qmltestrunner -input tests/tst_minimap_drag.qml
)
cd modules/overview
out=$(mktemp -d)
trap 'rm -r -- "$out"' EXIT
includes=()
for folder in src/*/; do includes+=("-I$folder"); done
for suite in motion_math motion_spacing strip_layout grid_solve grid_reflow preview_grid strip_scrolling; do
  g++ -std=c++23 -O2 "${includes[@]}" "tests/unit/${suite}_test.cpp" -lhyprutils -o "$out/$suite"
  "$out/$suite"
done
