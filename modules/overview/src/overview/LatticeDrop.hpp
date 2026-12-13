#pragma once
#include <algorithm>
#include <cmath>
#include <limits>
#include <cstdint>

namespace Hyprdrive::Lattice {
    // Pick each axis independently. The column and row can be supplied by
    // different windows, allowing a drop into an empty cell.
    struct Axis {
        uintptr_t anchor = 0;
        double distance = std::numeric_limits<double>::infinity();
        double low = distance, high = -distance;

        void consider(uintptr_t id, double centre, double extent, double pointer) {
            const double d = std::abs(pointer - centre);
            if (d < distance) {
                distance = d;
                anchor = id;
            }
            low = std::min(low, centre - extent / 2);
            high = std::max(high, centre + extent / 2);
        }

        int edge(double pointer) const {
            return pointer < low ? -1 : pointer > high ? 1 : 0;
        }
    };
}
