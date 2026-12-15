#pragma once

#include "opt/gls.hpp"
#include "opt/joint_constraints.hpp"

#include <string>
#include <vector>

namespace joint {

using Layout = std::vector<validate::Placement>;
constexpr int groupLimit = 16;
constexpr double shiftLimit = 100.0;
constexpr int eventLimit = 500000;
constexpr double tick = 1e-7;

struct Work {
    int checks = 0, events = 0, ambiguous = 0;
};

// Safe component around zero for translation of B relative to A.
// A tangent can split the proxy domain even without a change in overlap.
struct Window {
    double negative = shiftLimit, positive = shiftLimit;
};
bool contacts(const collide::Shape& a, const collide::Shape& b, Window& w,
              Work& work, const opt::Control& control);

struct Result {
    std::string status;
    Layout accepted;
    std::vector<int> movable;
    std::vector<double> shifts, wallSlack;
    Work work;
    int pairs = 0, edges = 0, frozenLimits = 0, frontier = 0, covered = 0;
    double initial = 0, frozenRight = 0, movableRight = 0, lower = 0;
    double graphLength = 0, candidateLength = 0;
    double selectionMs = 0, geometryMs = 0, graphMs = 0, reconstructionMs = 0, validationMs = 0;
    bool graphVerified = false, originalChecked = false, originalValid = false;
    bool proxyChecked = false, proxyValid = false;
};

// The caller owns the clock (including preparation). The retained state is read only.
Result compact(const opt::State& retained, int target, const opt::Control& control);
bool validStrip(const io::Problem& pr, const Layout& layout, int target, double length);

}  // namespace joint
