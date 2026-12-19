#include "geom/fit.hpp"

#include <algorithm>
#include <cmath>
#include <vector>

namespace geom {

namespace {

constexpr double kPi = 3.14159265358979323846;
constexpr int kCoarseCells = 3600;   // 0.05 degree over [0, pi)
constexpr int kRefineSamples = 400;  // around the best coarse cell
constexpr int kMaxDepth = 24;        // halvings of a coarse cell in the no-fit proof

double wrapPi(double t) {
    double a = std::fmod(t, kPi);
    if (a < 0) a += kPi;
    if (a >= kPi) a = 0.0;
    return a;
}

}  // namespace

void rotatedExtent(const Ring& pts, double theta, double& w, double& h) {
    const double c = std::cos(theta), s = std::sin(theta);
    double x0 = std::numeric_limits<double>::infinity(), x1 = -x0, y0 = x0, y1 = -x0;
    for (const Vec2& v : pts) {
        const double x = c * v.x - s * v.y, y = s * v.x + c * v.y;
        x0 = std::fmin(x0, x);
        x1 = std::fmax(x1, x);
        y0 = std::fmin(y0, y);
        y1 = std::fmax(y1, y);
    }
    w = pts.empty() ? 0.0 : x1 - x0;
    h = pts.empty() ? 0.0 : y1 - y0;
}

double fitSlack(const Ring& pts, double theta, double L, double W) {
    double w, h;
    rotatedExtent(pts, theta, w, h);
    return std::fmin(L - w, W - h);
}

FitScan scanFit(const Ring& in, double L, double W, double xMargin, double tol) {
    FitScan out;
    if (in.empty()) return out;
    // Extents do not depend on translation: centre the points on their bounding box (smaller R).
    double bx0 = in[0].x, bx1 = in[0].x, by0 = in[0].y, by1 = in[0].y;
    for (const Vec2& v : in) {
        bx0 = std::fmin(bx0, v.x); bx1 = std::fmax(bx1, v.x);
        by0 = std::fmin(by0, v.y); by1 = std::fmax(by1, v.y);
    }
    const Vec2 ctr{0.5 * (bx0 + bx1), 0.5 * (by0 + by1)};
    Ring pts(in.size());
    double R = 0.0;
    for (size_t i = 0; i < in.size(); ++i) {
        pts[i] = in[i] - ctr;
        R = std::fmax(R, norm(pts[i]));
    }
    const double rate = 2.0 * R * (1.0 + 1e-9) + 1e-12;   // bound on |dw/dtheta|, |dh/dtheta|

    constexpr double kInf = std::numeric_limits<double>::infinity();
    double maxAbs = -kInf, absTheta = 0.0;   // largest fitSlack seen and its angle
    double minH = kInf, flatTheta = 0.0;     // smallest h with W - h >= 0 and L - w >= xMargin
    auto consider = [&](double th, double w, double h) {
        const double ab = std::fmin(L - w, W - h);
        if (ab > maxAbs) { maxAbs = ab; absTheta = th; }
        if (W - h >= 0.0 && L - w >= xMargin && h < minH) { minH = h; flatTheta = th; }
    };
    auto choose = [&]() {
        out.flat = minH < kInf;
        out.theta = wrapPi(out.flat ? flatTheta : absTheta);
        out.slack = fitSlack(pts, out.theta, L, W);
    };
    struct Cell { double c, hw; int depth; };
    std::vector<Cell> open;   // cells not excluded by the bound
    auto visit = [&](double th, double hw, int depth) {
        double w, h;
        rotatedExtent(pts, th, w, h);
        consider(th, w, h);
        if (w - rate * hw > L + tol || h - rate * hw > W + tol) return;   // no angle of the cell fits
        open.push_back({th, hw, depth});
    };
    const double step = kPi / kCoarseCells;
    for (int k = 0; k < kCoarseCells; ++k) visit((k + 0.5) * step, 0.5 * step, 0);

    // refine the chosen angle (local samples within one coarse step on each side)
    choose();
    const double t0 = out.theta;
    for (int k = 0; k <= kRefineSamples; ++k) {
        const double th = t0 - step + 2.0 * step * k / kRefineSamples;
        double w, h;
        rotatedExtent(pts, th, w, h);
        consider(th, w, h);
    }
    choose();
    if (maxAbs >= -tol) return out;   // fits (within tol) somewhere: nothing to prove

    // no-fit proof: halve the open cells until each is excluded (or give up)
    while (!open.empty()) {
        const Cell c = open.back();
        open.pop_back();
        if (c.depth >= kMaxDepth || maxAbs >= -tol) { choose(); return out; }   // cannot prove
        const double hw = 0.5 * c.hw;
        visit(c.c - hw, hw, c.depth + 1);
        visit(c.c + hw, hw, c.depth + 1);
    }
    choose();
    out.provenNoFit = maxAbs < -tol;
    return out;
}

}  // namespace geom
