#pragma once

#include <cstdint>
#include <vector>

namespace joint {

// Nonnegative displacement ticks. Round geometric slack down before adding it.
using Tick = std::int64_t;
struct Edge {
    int from;
    int to;
    Tick slack; // displacement[to] <= displacement[from] + slack
};

// The implicit zero source has an arc to each variable with cost cap[i].
// Throws on a malformed system or an unverified solution.
std::vector<Tick> greatestShifts(const std::vector<Tick>& cap, const std::vector<Edge>& edges);

}  // namespace joint
