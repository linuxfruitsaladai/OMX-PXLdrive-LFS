#pragma once
#include "LatticeFit.hpp"
#include <hyprland/src/layout/supplementary/WorkspaceAlgoMatcher.hpp>

namespace Hyprdrive::Lattice {
    inline bool active(const PHLWORKSPACE& ws) {
        if (!ws || !ws->space() || !ws->space()->algorithm())
            return false;
        const auto& tiled = ws->space()->algorithm()->tiledAlgo();
        return tiled && tiled->layoutName() == "lua:omalattice";
    }
}
