#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
sha256sum manifest.json Panel.qml i18n/en.json LICENSE CREDITS.md CONTRIBUTING.md README.md AUDIT.md CHANGELOG.md \
    config/hypr/*.lua config/hypr/hyprdrive/*.lua config/hyprdrive/{dock-apps,dock-folders,panel.json,stacks} \
    config/omalattice/{config.lua,workspaces} config/tricky-tiles.json \
    runtime/{agent-run,hd-layout-cycle,hdpanel,hyprdrive,hyprdrive-ime,hyprdrive.so,scratchpad-symbolic.svg} \
    modules/{grid,motion,switcher,overview}/LICENSE modules/overview/{NOTICE.md,LICENSE.BSD} \
    modules/grid/*.qml modules/grid/{layout,integration}/*.lua \
    modules/overview/{OverviewButton.qml,Settings.qml,Schema.js,Model.js,pxl.svg} \
    modules/overview/bin/{hd-layout-cycle,hdicons,hdpanel,hyprdrive} \
    modules/motion/{TrickyTiles.qml,hosts/StockHost.qml,hosts/GlassHost.qml,helpers/control.py,lib/spring.js,hypr/module.lua} \
    modules/switcher/settings.py modules/switcher/src/*.{qml,js} modules/switcher/hypr/fathom.lua >PAYLOAD.sha256
