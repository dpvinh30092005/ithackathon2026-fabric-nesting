// Sheet fit of one piece under rotation (docs/ALGO.md §14.14): the fallback angle for a piece that
// fits the sheet only at angles outside its rotation policy, and the proof that a piece fits the
// sheet in no orientation (then n = 0 and the solver stops at once).
#pragma once

#include <limits>

#include "geom/vec.hpp"

namespace geom {

// Width and height of the axis-aligned bounding box of Rot(theta) * pts.
void rotatedExtent(const Ring& pts, double theta, double& w, double& h);

// min(L - w, W - h) at theta: >= 0 exactly when Rot(theta) * pts fits an L x W sheet (a piece fits
// an axis-aligned rectangle iff its rotated bounding box does).
double fitSlack(const Ring& pts, double theta, double L, double W);

struct FitScan {
    double theta = 0.0;                                       // chosen angle, radians in [0, pi)
    double slack = -std::numeric_limits<double>::infinity();  // fitSlack at theta
    bool flat = false;                                        // theta is the "flat" choice (below)
    bool provenNoFit = false;                                 // fitSlack < -tol at every angle
};

// Scans theta over [0, pi) (bounding-box extents have period pi) on a 0.05-degree grid and refines
// around the chosen cell. Choice: the smallest height h among angles with W - h >= 0 and
// L - w >= xMargin (the piece lies as flat as the sheet length allows, like the mbr4 policy;
// a strip tilted to the slack-balancing angle would waste a bounding box of ~L x W), else the
// largest fitSlack (e.g. a strip that fits a square sheet only near its diagonal).
// When no angle with fitSlack >= -tol is found, it also tries to prove that none exists: every
// point moves at speed <= R (R = max distance from the bounding-box centre) under rotation, so on
// a cell of half-width hw around theta_k, w(theta) >= w(theta_k) - 2 R hw (same for h); a cell is
// excluded when that bound exceeds L + tol or W + tol, other cells are halved (to depth 24), and
// provenNoFit is set only when every cell is excluded. Pass the convex hull for speed (same extents).
FitScan scanFit(const Ring& pts, double L, double W, double xMargin, double tol = 1e-6);

}  // namespace geom
