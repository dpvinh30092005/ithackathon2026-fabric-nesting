#include "opt/gls.hpp"

#include <algorithm>
#include <cmath>
#include <limits>

#include "place/nfp.hpp"

namespace opt {

namespace {
constexpr double kInf = std::numeric_limits<double>::infinity();
constexpr double kDeg = M_PI / 180.0;

// Project p to the part of segment [a,b] inside the moving piece's inner-fit rectangle.
bool projectClipped(geom::Vec2 a, geom::Vec2 b, geom::Vec2 p, const geom::AABB& box, geom::Vec2& q) {
    const geom::Vec2 d = b - a;
    double lo = 0.0, hi = 1.0;
    const double origin[2] = {a.x, a.y}, delta[2] = {d.x, d.y};
    const double lower[2] = {box.x0, box.y0}, upper[2] = {box.x1, box.y1};
    for (int axis = 0; axis < 2; ++axis) {
        if (std::fabs(delta[axis]) < 1e-12) {
            if (origin[axis] < lower[axis] || origin[axis] > upper[axis]) return false;
        } else {
            double t0 = (lower[axis] - origin[axis]) / delta[axis];
            double t1 = (upper[axis] - origin[axis]) / delta[axis];
            if (t0 > t1) std::swap(t0, t1);
            lo = std::max(lo, t0);
            hi = std::min(hi, t1);
            if (lo > hi) return false;
        }
    }
    const double d2 = geom::norm2(d);
    const double t = d2 > 0 ? std::clamp(geom::dot(p - a, d) / d2, lo, hi) : lo;
    q = a + d * t;
    return true;
}
}  // namespace

bool Searcher::sampleContacts(int i, double diam) {
    place::NfpCache* cache = s_.nfpCache();
    if (!cache || P_.contactSamples <= 0) return false;
    const auto& kinds = cache->kinds();
    const Item& item = s_.item(i);
    s_.collidingNeighbours(i, contacts_);
    // Only local obstacles are relevant; avoid a quadratic expansion on a badly overlapped start.
    const int neighbours = std::min(4, static_cast<int>(contacts_.size()));
    const auto& angles = s_.angles(item.rs.type);
    for (int angle = -1; angle < static_cast<int>(angles.size()); ++angle) {
        const RotShape& rs = angle < 0 ? item.rs : angles[angle];
        if (angle >= 0 && rs.theta == item.rs.theta) continue;
        const int moving = kinds.find(rs.type, rs.theta);
        geom::AABB ifp;
        if (moving < 0 || !s_.ifp(rs, ifp)) continue;
        for (int n = 0; n < neighbours; ++n) {
            const Item& other = s_.item(contacts_[n]);
            const int fixed = kinds.find(other.rs.type, other.rs.theta);
            if (fixed < 0) continue;
            projections_.clear();
            for (const auto& loop : cache->nfp(fixed, moving).loops) {
                for (size_t edge = 0; edge < loop.size(); ++edge) {
                    const auto& va = loop[edge];
                    const auto& vb = loop[(edge + 1) % loop.size()];
                    const geom::Vec2 a = other.p + geom::Vec2{va.x / place::kScale, va.y / place::kScale};
                    const geom::Vec2 b = other.p + geom::Vec2{vb.x / place::kScale, vb.y / place::kScale};
                    geom::Vec2 q;
                    if (projectClipped(a, b, item.p, ifp, q))
                        projections_.push_back({geom::norm2(q - item.p), q});
                }
            }
            std::sort(projections_.begin(), projections_.end(), [](const auto& a, const auto& b) {
                return a.first < b.first;
            });
            int offered = 0;
            geom::Vec2 previous{1e300, 1e300};
            for (const auto& candidate : projections_) {
                if (geom::norm2(candidate.second - previous) < 1e-8) continue;
                previous = candidate.second;
                const geom::Vec2 q = s_.clampIfp(rs, candidate.second);
                const double ub = worstTop();
                const double value = s_.eval(i, rs, q, ub);
                if (value < ub) offer({value, &rs, q}, diam);
                if (!(value > 0.0)) return true;
                if (++offered >= std::min(P_.contactSamples, 8)) break;
            }
        }
    }
    return false;
}

double Searcher::worstTop() const {
    const int cap = std::min(std::max(P_.nRefine, 1), 8);
    return nTop_ < cap ? kInf : top_[nTop_ - 1].v;
}

void Searcher::offer(const Cand& c, double diam) {
    const int cap = std::min(std::max(P_.nRefine, 1), 8);
    const double near2 = (0.1 * diam) * (0.1 * diam);
    int k = -1;
    for (int m = 0; m < nTop_; ++m)
        if (top_[m].rs->theta == c.rs->theta && geom::norm2(top_[m].p - c.p) <= near2) { k = m; break; }
    if (k >= 0) {
        if (!(c.v < top_[k].v)) return;
        top_[k] = c;
    } else if (nTop_ < cap) {
        k = nTop_++;
        top_[k] = c;
    } else {
        if (!(c.v < top_[nTop_ - 1].v)) return;
        k = nTop_ - 1;
        top_[k] = c;
    }
    // keep sorted by value (insertion step)
    while (k > 0 && top_[k].v < top_[k - 1].v) {
        std::swap(top_[k], top_[k - 1]);
        --k;
    }
    while (k + 1 < nTop_ && top_[k + 1].v < top_[k].v) {
        std::swap(top_[k], top_[k + 1]);
        ++k;
    }
}

void Searcher::refine(int i, Cand& c) {
    if (!(c.v > 0.0)) return;
    const double diam = c.rs->local.diam;
    const double cap = 0.5 * diam;
    double step[3] = {P_.cdStep0 * diam, P_.cdStep0 * diam, P_.freeRot ? 1.0 * kDeg : 0.0};
    const double minStep[3] = {P_.cdMinStep, P_.cdMinStep, 0.02 * kDeg};
    const int nd = P_.freeRot ? 6 : 4;
    int mine = -1;                          // rot_ slot that c.rs points to (free rotation)
    const int slot0 = 2 * static_cast<int>(&c - top_);
    int evals = 0;
    int dirs[6];
    while (evals < P_.cdMaxEval && c.v > 0.0) {
        bool any = false;
        for (int a = 0; a < (P_.freeRot ? 3 : 2); ++a) any = any || step[a] >= minStep[a];
        if (!any) break;
        for (int d = 0; d < nd; ++d) dirs[d] = d;
        for (int d = nd - 1; d > 0; --d) std::swap(dirs[d], dirs[rng_.below(d + 1)]);
        bool improved = false;
        for (int k = 0; k < nd && evals < P_.cdMaxEval; ++k) {
            const int d = dirs[k], axis = d / 2;
            const double sg = (d % 2 == 0) ? 1.0 : -1.0;
            if (step[axis] < minStep[axis]) continue;
            const RotShape* rs = c.rs;
            geom::Vec2 q = c.p;
            int trial = -1;
            if (axis < 2) {
                if (axis == 0) q.x += sg * step[0]; else q.y += sg * step[1];
                q = s_.clampIfp(*rs, q);
                if (q == c.p) continue;
            } else {
                trial = (mine == slot0) ? slot0 + 1 : slot0;
                makeRot(s_.problem(), c.rs->type, c.rs->theta + sg * step[2], rot_[trial]);
                rs = &rot_[trial];
                geom::AABB b;
                if (!s_.ifp(*rs, b)) continue;
                q = s_.clampIfp(*rs, q);
            }
            const double v = s_.eval(i, *rs, q, c.v);
            ++evals;
            if (v < c.v) {
                c = {v, rs, q};
                if (trial >= 0) mine = trial;
                step[axis] = std::fmin(axis < 2 ? cap : 1.0 * kDeg, 1.5 * step[axis]);
                improved = true;
                break;
            }
        }
        if (!improved)
            for (double& s : step) s *= 0.5;
    }
}

void Searcher::searchPosition(int i) {
    const Item& it = s_.item(i);
    const int t = it.rs.type;
    const double diam = it.rs.local.diam;
    const std::vector<RotShape>& R = s_.angles(t);
    const int nr = static_cast<int>(R.size());
    s_.beginMove(i);
    nTop_ = 0;
    Cand cur{s_.eval(i, it.rs, it.p, kInf), &it.rs, it.p};
    offer(cur, diam);
    bool zero = !(cur.v > 0.0);
    if (!zero && P_.contactSamples > 0) zero = sampleContacts(i, diam);
    geom::AABB b;
    for (int k = 0; k < P_.nDiv && !zero; ++k) {
        const RotShape& rs = R[rng_.below(nr)];
        if (!s_.ifp(rs, b)) continue;
        const geom::Vec2 p{rng_.uni(b.x0, b.x1), rng_.uni(b.y0, b.y1)};
        const double ub = worstTop();
        const double v = s_.eval(i, rs, p, ub);
        if (v < ub) offer({v, &rs, p}, diam);
        if (!(v > 0.0)) zero = true;
    }
    const double f = P_.focusFrac * diam;
    for (int k = 0; k < P_.nFoc && !zero; ++k) {
        const RotShape& rs = (nr <= 1 || rng_.uni() < 0.8) ? it.rs : R[rng_.below(nr)];
        if (!s_.ifp(rs, b)) continue;
        const double dx = rng_.uni(-f, f), dy = rng_.uni(-f, f);
        const geom::Vec2 p = s_.clampIfp(rs, {it.p.x + dx, it.p.y + dy});
        const double ub = worstTop();
        const double v = s_.eval(i, rs, p, ub);
        if (v < ub) offer({v, &rs, p}, diam);
        if (!(v > 0.0)) zero = true;
    }
    if (!zero)
        for (int k = 0; k < nTop_; ++k) refine(i, top_[k]);
    int bi = 0;
    for (int k = 1; k < nTop_; ++k)
        if (top_[k].v < top_[bi].v) bi = k;
    const Cand& best = top_[bi];
    if (best.rs != &it.rs || best.p != it.p) {
        if (best.v < cur.v) s_.move(i, *best.rs, best.p);
    }
    s_.endMove(i);
}

SepResult Searcher::separate(int nMax, Control& ctl, SepStats* st) {
    s_.clearWeights();
    if (st) ++st->calls;
    if (s_.pairCount() == 0) {
        if (st) ++st->feasible;
        return SepResult::Feasible;
    }
    s_.poses(best_);
    double zbest = s_.overlap();
    int strikes = 0;
    long long total = 0;
    while (strikes < P_.kMax) {
        int noImp = 0;
        bool improved = false;
        while (noImp < nMax) {
            s_.collidingItems(order_);
            if (order_.empty()) {
                if (st) ++st->feasible;
                return SepResult::Feasible;
            }
            for (int k = static_cast<int>(order_.size()) - 1; k > 0; --k) std::swap(order_[k], order_[rng_.below(k + 1)]);
            for (int i : order_) {
                if (ctl.stop()) {
                    s_.restore(best_);
                    return SepResult::Stopped;
                }
                if (!s_.colliding(i)) continue;
                searchPosition(i);
                if (st) ++st->moves;
            }
            s_.updateWeights(P_.mL, P_.mU, P_.mD);
            if (st) ++st->iters;
            if (ctl.iters) --*ctl.iters;
            if (s_.pairCount() == 0) {
                if (st) ++st->feasible;
                return SepResult::Feasible;
            }
            const double z = s_.overlap();
            if (z < zbest) {
                // the best state is always kept; only a clear improvement resets the counter
                const bool clear = z < zbest * (1.0 - P_.impFrac);
                s_.poses(best_);
                zbest = z;
                if (clear) {
                    noImp = 0;
                    improved = true;
                } else {
                    ++noImp;
                }
            } else {
                ++noImp;
            }
            if (P_.maxSepIters > 0 && ++total >= P_.maxSepIters) {
                s_.restore(best_);
                return SepResult::Infeasible;
            }
            if (ctl.preempt && ctl.preempt()) {   // share mode: a better layout is waiting
                s_.restore(best_);
                return SepResult::Stopped;
            }
        }
        strikes = improved ? 0 : strikes + 1;
        s_.restore(best_);
    }
    return SepResult::Infeasible;
}

}  // namespace opt
