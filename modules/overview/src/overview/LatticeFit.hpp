#pragma once
#include <hyprutils/math/Box.hpp>
#include <algorithm>
#include <cmath>
#include <optional>
#include <vector>

namespace Hyprdrive::Lattice {
    using Hyprutils::Math::CBox;

    // Preserve the actual layout (including holes and unequal size presets).
    // A common translation of every goal by the pan camera cancels out.
    struct Bounds {
        double left = 0, top = 0, right = 0, bottom = 0;
        bool valid = false;

        bool add(const CBox& box) {
            if (!(box.w > 0 && box.h > 0) || !std::isfinite(box.x + box.y + box.w + box.h))
                return false;
            left = valid ? std::min(left, box.x) : box.x;
            right = valid ? std::max(right, box.x + box.w) : box.x + box.w;
            top = valid ? std::min(top, box.y) : box.y;
            bottom = valid ? std::max(bottom, box.y + box.h) : box.y + box.h;
            valid = true;
            return true;
        }

        CBox project(const CBox& box, const CBox& area, double gap = 0) const {
            if (!valid || area.w <= 0 || area.h <= 0)
                return {};
            const double scale = std::min(area.w / (right - left), area.h / (bottom - top));
            const double x = area.x + (area.w - (right - left) * scale) / 2 + (box.x - left) * scale;
            const double y = area.y + (area.h - (bottom - top) * scale) / 2 + (box.y - top) * scale;
            const double w = box.w * scale, h = box.h * scale;
            const double shrink = std::min(0.15, std::max(0.0, gap) / std::min(w,h));
            return {x + w * shrink / 2, y + h * shrink / 2, w * (1-shrink), h * (1-shrink)};
        }
    };
}
