// One-sided capacity bounds for the written rigid-geometry contract. See docs/S2-bounds.md.
#pragma once

#include <algorithm>
#include <cmath>
#include <limits>

#include "io/problem.hpp"

namespace io::capacity {

static_assert(std::numeric_limits<double>::is_iec559 && std::numeric_limits<double>::digits == 53);
#ifdef __FAST_MATH__
#error "Capacity enclosures require IEEE arithmetic without fast-math"
#endif

inline double up(double x) { return std::nextafter(x, std::numeric_limits<double>::infinity()); }
inline double down(double x) { return std::nextafter(x, -std::numeric_limits<double>::infinity()); }

struct Interval {
    double lo, hi;
};

// Include one ulp on either side of each parsed coordinate before translating.
inline Interval difference(double x, double origin) {
    return {down(down(x) - up(origin)), up(up(x) - down(origin))};
}

inline Interval product(Interval a, Interval b) {
    const double products[] = {a.lo*b.lo, a.lo*b.hi, a.hi*b.lo, a.hi*b.hi};
    const auto extrema = std::minmax_element(products, products + 4);
    return {down(*extrema.first), up(*extrema.second)};
}

// Signed fan triangles also work for nonconvex simple rings. A straddling
// interval, overflow or uncertain sign gives no positive area credit.
inline Interval polygonArea(const geom::Ring& p) {
    Interval twice{0, 0};
    for (size_t i = 2; i < p.size(); ++i) {
        const auto a = product(difference(p[i-1].x, p[0].x), difference(p[i].y, p[0].y));
        const auto b = product(difference(p[i-1].y, p[0].y), difference(p[i].x, p[0].x));
        twice = {down(twice.lo + down(a.lo - b.hi)), up(twice.hi + up(a.hi - b.lo))};
        if (!std::isfinite(twice.lo) || !std::isfinite(twice.hi))
            return {0, std::numeric_limits<double>::infinity()};
    }
    return {std::max(0.0, down(0.5 * std::max(twice.lo, -twice.hi))),
            up(0.5 * std::max(twice.hi, -twice.lo))};
}

inline double rootLower(double x) {
    const double r = std::nextafter(std::sqrt(x), 0.0);
    return up(r*r) <= x ? r : 0.0;
}

// An unavailable or unrepresentable capacity cannot tighten another bound.
inline long long ceilingCount(double sheet, double consumed) {
    constexpr auto unlimited = std::numeric_limits<long long>::max();
    if (!(consumed > 0) || !std::isfinite(consumed)) return unlimited;
    const double ratio = up(sheet / consumed);
    if (!(ratio >= 0 && ratio < 0x1p63)) return unlimited;
    return static_cast<long long>(std::floor(ratio));
}

inline void setBounds(Problem& pr, double estimatedOffsetSum) {
    constexpr double piLower = 3.14159265358979;
    const double eps = up(1e-6);
    const double r = down((1.0 - eps) * 0.5);
    const double diskRoot = down(r * rootLower(piLower));
    double area = 0, expanded = 0;
    for (const auto& t : pr.types) {
        const double a = t.isCircle ? down(down(piLower * t.radius) * t.radius) : polygonArea(t.P).lo;
        const double lower = std::isfinite(a) ? std::max(0.0, a) : 0.0;
        // Brunn-Minkowski: sqrt(|P + disk|) >= sqrt(|P|) + r sqrt(pi).
        // Even an uncertain nonempty piece consumes at least the disk.
        const double root = down(rootLower(lower) + diskRoot);
        area = std::max(0.0, down(area + down(lower * t.quantity)));
        expanded = down(expanded + down(down(root * root) * t.quantity));
    }
    const double l = up(pr.L + 2*eps), w = up(pr.W + 2*eps);
    pr.ub = ceilingCount(up(l*w), area);
    const double sheet = up(up(l + 2*r) * up(w + 2*r));
    pr.ubGap = std::min(pr.ub, ceilingCount(sheet, expanded));

    // Preserve the old BLF starting estimate, never its stopping decision.
    const double nominal = pr.L * pr.W / pr.setArea;
    const double estimate = estimatedOffsetSum > 0 ? (pr.L + 1) * (pr.W + 1) / estimatedOffsetSum : nominal;
    const double hint = std::min(nominal, estimate);
    pr.targetHint = std::min(pr.ubGap, hint >= 1 && hint < 0x1p63 ? static_cast<long long>(hint) : 1LL);
}
}  // namespace io::capacity
