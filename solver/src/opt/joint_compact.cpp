#include "opt/joint_compact.hpp"

#include <algorithm>
#include <cmath>
#include <limits>
#include <tuple>
#include "place/blf.hpp"

namespace joint {
namespace {
using Clock = place::Deadline::Clock;
double elapsed(Clock::time_point start) {
    return std::chrono::duration<double, std::milli>(Clock::now() - start).count();
}

constexpr double guard = 1e-7; // mm inside the first proxy contact, not an extra physical offset
Tick ticks(double x) {
    return Tick(std::floor(std::max(0.0, std::min(shiftLimit, x)) / tick));
}
bool interrupted(const opt::Control& c) {
    return c.stop() || (c.preempt && c.preempt());
}

// t translates B to the right relative to A. A boundary event (including
// isolated tangency) is conservatively closed. Keep only the component
// containing t=0. Taking minima makes duplicate/shared vertices idempotent.
void exclude(Window& w, long double lo, long double hi, Work& work) {
    ++work.events;
    if (lo > 0) w.positive = std::min(w.positive, std::max(0.0, double(lo) - guard));
    else if (hi < 0) w.negative = std::min(w.negative, std::max(0.0, double(-hi) - guard));
    else {
        ++work.ambiguous;
        w.positive = w.negative = 0;
    }
}

bool scan(const geom::Ring& vertices, const geom::Ring& ring, int sign, Window& w,
          Work& work, const opt::Control& control) {
    for (auto v : vertices) {
        auto a = ring.back();
        for (auto b : ring) {
            if (work.checks >= eventLimit || (!(work.checks % 256) && interrupted(control))) return false;
            ++work.checks;
            if (v.y >= std::min(a.y,b.y) - guard && v.y <= std::max(a.y,b.y) + guard) {
                // Bracket the entire x range for y within the numerical guard.
                // Horizontal edges and nearly flat edges can give intervals.
                const long double dy = (long double)b.y - a.y;
                long double u = 0, z = 1;
                if (dy != 0) {
                    const long double y = (long double)v.y - a.y;
                    u = (y - guard) / dy;
                    z = (y + guard) / dy;
                    if (u > z) std::swap(u, z);
                    u = std::clamp(u, 0.L, 1.L);
                    z = std::clamp(z, 0.L, 1.L);
                }
                const long double dx = (long double)b.x - a.x;
                long double lo = sign * (((long double)v.x - a.x) - dx * u);
                long double hi = sign * (((long double)v.x - a.x) - dx * z);
                if (lo > hi) std::swap(lo, hi);
                exclude(w, lo, hi, work);
            }
            a = b;
        }
    }
    return true;
}

double right(const opt::Item& i) { return i.p.x + i.rs.obox.x1; }
double available(const opt::Item& i) {
    return std::clamp(i.p.x + i.rs.obox.x0, 0., shiftLimit);
}

// Grow from every frontier item toward tight left obstacles. The AABB
// score is used only for selection. Frozen neighbours still get constraints.
bool choose(const opt::State& s, Result& r, const opt::Control& c, std::vector<int>& index) {
    const int n = s.size();
    std::vector<int> queue;
    for (int i = 0; i < n; ++i)
        if (right(s.item(i)) >= r.initial - 1.) queue.push_back(i);
    std::sort(queue.begin(), queue.end(), [&](int i, int j){
        double a = right(s.item(i)), b = right(s.item(j));
        return a != b ? a > b : i < j;
    });
    r.frontier = int(queue.size());
    auto take = [&](int i) {
        index[i] = int(r.movable.size());
        r.movable.push_back(i);
    };
    for (int i : queue) if (int(r.movable.size()) < groupLimit) take(i);
    r.covered = int(r.movable.size());
    while (int(r.movable.size()) < groupLimit) {
        if (interrupted(c)) return false;
        std::tuple<double,double,int> best{shiftLimit + 1,0,-1};
        for (int i : r.movable) {
            auto a = s.item(i).world.box;
            for (int j = 0; j < n; ++j) {
                if (index[j] >= 0) continue;
                auto b = s.item(j).world.box;
                if (b.y1 < a.y0 || b.y0 > a.y1 || b.x0 > a.x1 || b.x1 < a.x0 - shiftLimit) continue;
                best = std::min(best, std::make_tuple(std::max(0.,a.x0-b.x1),
                                                       std::abs(a.x0-b.x1), j));
            }
        }
        if (std::get<2>(best) < 0) break;
        take(std::get<2>(best));
    }
    for (int i = 0; i < n; ++i) {
        const auto& it = s.item(i);
        if (index[i] < 0) r.frozenRight = std::max(r.frozenRight, right(it));
        else {
            r.movableRight = std::max(r.movableRight, right(it));
            r.lower = std::max(r.lower, right(it) - available(it));
        }
    }
    r.lower = std::max(r.lower,r.frozenRight);
    for (int i : r.movable)
        r.wallSlack.push_back(std::max(0.,s.item(i).p.x+s.item(i).rs.obox.x0));
    return true;
}
}  // namespace

bool contacts(const collide::Shape& a, const collide::Shape& b, Window& w,
              Work& work, const opt::Control& c) {
    w = {};
    // Includes containment without an edge crossing. A non-clear start
    // cannot establish which free component to retain.
    if (a.ring.empty() || b.ring.empty() || collide::collide(a,b)) return false;
    return scan(a.ring,b.ring,1,w,work,c) && scan(b.ring,a.ring,-1,w,work,c);
}

bool validStrip(const io::Problem& pr, const Layout& layout, int target, double length) {
    if (target < 1 || !(length > 0 && length <= 3*pr.L) ||
        pr.perSet * target != static_cast<long long>(layout.size())) return false;
    for (const auto& p : layout)
        if (p.type < 0 || size_t(p.type) >= pr.types.size() || !std::isfinite(p.theta) ||
            !std::isfinite(p.p.x) || !std::isfinite(p.p.y)) return false;
    auto domain = pr;
    domain.L = length;
    const auto report = validate::check(domain,layout);
    return report.ok && report.sets == target;
}

Result compact(const opt::State& s, int target, const opt::Control& c) {
    Result r;
    auto finish = [&](const char* status) {
        r.status = status;
        return std::move(r);
    };
    if (interrupted(c)) return finish("cancelled");
    if (s.size() == 0 || s.problem().perSet * target != s.size()) return finish("bad_count");
    if (s.pairCount()) return finish("proxy_start_conflict");
    auto t = Clock::now();
    r.initial = s.usedLength();
    std::vector<int> index(s.size(),-1);
    if (!choose(s,r,c,index)) return finish("selection_interrupted");
    r.selectionMs = elapsed(t);
    if (r.initial - r.lower < 0.01) return finish("neighborhood_limited");

    t = Clock::now();
    std::vector<Tick> cap;
    std::vector<Edge> edges;
    for (int i : r.movable) {
        const int u = index[i];
        const auto& a = s.item(i);
        cap.push_back(ticks(available(a)));
        auto box = geom::grown(a.world.box,guard);
        box.x0 -= available(a);
        for (int j=0; j<s.size(); ++j) {
            const int v = index[j];
            if (v >= 0 && v <= u) continue;
            auto other = geom::grown(s.item(j).world.box,guard);
            if (v >= 0) other.x0 -= available(s.item(j));
            if (!geom::overlaps(box,other)) continue;
            Window w;
            ++r.pairs;
            if (!contacts(a.world,s.item(j).world,w,r.work,c)) {
                r.edges = int(edges.size());
                r.geometryMs = elapsed(t);
                if (interrupted(c)) return finish("geometry_interrupted");
                return finish(r.work.checks >= eventLimit ? "event_limit" : "uncertain_start");
            }
            // t = shift_i - shift_j. Frozen j has shift zero.
            if (v < 0) {
                if (w.positive < shiftLimit) ++r.frozenLimits;
                cap[u] = std::min(cap[u],ticks(w.positive));
            } else {
                edges.push_back({u,v,ticks(w.negative)});
                edges.push_back({v,u,ticks(w.positive)});
            }
        }
    }
    r.edges = int(edges.size());
    r.geometryMs = elapsed(t);
    if (interrupted(c)) return finish("geometry_interrupted");
    t = Clock::now();
    const auto d = greatestShifts(cap,edges);
    r.graphVerified = true;
    r.graphMs = elapsed(t);
    t = Clock::now();
    auto candidate = s.placements();
    for (size_t u = 0; u < d.size(); ++u) {
        const double dx = double(d[u]) * tick;
        r.shifts.push_back(dx);
        candidate[r.movable[u]].p.x -= dx;
    }
    for (int i=0; i<s.size(); ++i) {
        const auto& p = candidate[i];
        const auto& base = s.item(i);
        if (p.type != base.rs.type || p.theta != base.rs.theta || p.p.y != base.p.y ||
            (index[i] < 0 && p.p.x != base.p.x) || p.p.x > base.p.x ||
            base.p.x - p.p.x > shiftLimit + guard) return finish("identity_error");
    }
    place::assignSets(s.problem(),candidate);
    r.graphLength = place::usedLength(s.problem(),candidate);
    r.reconstructionMs = elapsed(t);
    if (interrupted(c)) return finish("reconstruction_interrupted");
    if (r.initial-r.graphLength < 0.01) return finish("insufficient_shift");
    if (c.dl.remaining() < 0.005) return finish("validation_reserve");
    t = Clock::now();
    r.originalValid = validStrip(s.problem(),candidate,target,r.graphLength);
    r.originalChecked = true;
    r.validationMs = elapsed(t);
    if (interrupted(c)) return finish("validation_interrupted");
    if (!r.originalValid) return finish("original_invalid");
    opt::State scratch(s.problem(),s.policy());
    scratch.load(candidate,3*s.problem().L);
    r.proxyChecked = true;
    r.proxyValid = !scratch.pairCount();
    r.validationMs = elapsed(t);
    if (interrupted(c)) return finish("validation_interrupted");
    if (!r.proxyValid) return finish("proxy_rejection");
    r.candidateLength = scratch.usedLength();
    if (std::abs(r.graphLength-r.candidateLength)>guard ||
        r.initial-r.candidateLength < 0.01) return finish("length_mismatch");
    r.accepted = std::move(candidate);
    return finish("accepted");
}

}  // namespace joint
