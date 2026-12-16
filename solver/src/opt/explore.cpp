#include "opt/explore.hpp"

#include <algorithm>
#include <atomic>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <exception>
#include <limits>
#include <mutex>
#include <numeric>
#include <thread>

#include "clipper2/clipper.h"
#include "collide/grid.hpp"
#include "place/blf.hpp"

namespace opt {

namespace {

using Clock = std::chrono::steady_clock;
constexpr double kProgressFrac = 0.0005;   // stall rule: an improvement of >= 0.05 % of the length

double since(Clock::time_point t0) { return std::chrono::duration<double>(Clock::now() - t0).count(); }

// Disruption (ALGO §5.6): swap the positions of two large items of different types whose rotated
// orig boxes are similar. Returns false when no such pair exists.
bool disrupt(State& s, Rng& rng) {
    const int n = s.size();
    if (n < 2) return false;
    const io::Problem& pr = s.problem();
    std::vector<int> idx(n);
    std::iota(idx.begin(), idx.end(), 0);
    std::stable_sort(idx.begin(), idx.end(), [&](int a, int b) {
        return pr.types[s.item(a).rs.type].area > pr.types[s.item(b).rs.type].area;
    });
    const int large = std::max(2, n / 4);
    const int a = idx[rng.below(large)];
    const geom::AABB& ba = s.item(a).rs.obox;
    int b = -1;
    double bestD = std::numeric_limits<double>::infinity();
    for (int k = 0; k < 16; ++k) {
        const int c = idx[rng.below(large)];
        if (s.item(c).rs.type == s.item(a).rs.type) continue;
        const geom::AABB& bc = s.item(c).rs.obox;
        const double d = std::fabs((ba.x1 - ba.x0) - (bc.x1 - bc.x0)) + std::fabs((ba.y1 - ba.y0) - (bc.y1 - bc.y0));
        if (d < bestD) { bestD = d; b = c; }
    }
    if (b < 0) return false;
    const geom::Vec2 pa = s.item(a).p, pb = s.item(b).p;
    s.move(a, s.item(a).rs, s.clampIfp(s.item(a).rs, pb));
    s.move(b, s.item(b).rs, s.clampIfp(s.item(b).rs, pa));
    return true;
}

// splitMode 2 (ALGO §14.17): shrink the feasible layout `bestFeas` (the state's current poses, length lbest) by
// delta where it creates the least overlap: K random split positions x (State::splitCost of shrinkAt(x, delta))
// against the right-end clamp setLc(lbest - delta) (simulated). Leaves the state shrunk at the winner.
void shrinkSparse(State& s, double lbest, double delta, Rng& rng, int K, const std::vector<Pose>& bestFeas) {
    const double h = s.maxHalfWidth();
    const double x0 = h + delta, x1 = lbest - h - delta;
    double bestX = 0.0, bestC = std::numeric_limits<double>::infinity();
    if (x0 < x1) {
        s.setLc(lbest);
        for (int k = 0; k < K; ++k) {
            const double x = rng.uni(x0, x1);
            const double c = s.splitCost(x, delta, bestC);
            if (c < bestC) {
                bestC = c;
                bestX = x;
                if (!(c > 0.0)) break;
            }
        }
    }
    s.setLc(lbest - delta);
    if (!(bestC < s.overlap())) return;   // the clamp at the right end is no worse
    s.restore(bestFeas);
    s.setLc(lbest);
    s.shrinkAt(bestX, delta);
}

}  // namespace

double minFitLength(const State& s) {
    const io::Problem& pr = s.problem();
    std::vector<char> seen(pr.types.size(), 0);
    double lmin = 0.0;
    for (int i = 0; i < s.size(); ++i) {
        const int t = s.item(i).rs.type;
        if (seen[t]) continue;
        seen[t] = 1;
        double best = std::numeric_limits<double>::infinity();
        for (const RotShape& rs : s.angles(t)) {
            const geom::AABB& b = rs.obox;
            // State::ifp is non-empty iff Lc >= (x1 - x0) + 2 margins and W >= (y1 - y0) + 2 margins
            if (pr.W - (b.y1 - b.y0) - 2e-7 < 0.0) continue;
            best = std::min(best, (b.x1 - b.x0) + 2e-7);
        }
        lmin = std::max(lmin, best);
    }
    return lmin;
}

bool fitContainer(State& s) {
    geom::AABB b;
    for (int i = 0; i < s.size(); ++i) {
        if (s.ifp(s.item(i).rs, b)) continue;
        const int t = s.item(i).rs.type;
        const geom::Vec2 p = s.item(i).p;
        const RotShape* best = nullptr;
        geom::Vec2 bp;
        double bv = std::numeric_limits<double>::infinity();
        s.beginMove(i);
        for (const RotShape& rs : s.angles(t)) {
            if (!s.ifp(rs, b)) continue;
            const geom::Vec2 q = s.clampIfp(rs, p);
            const double v = s.eval(i, rs, q, bv);
            if (!best || v < bv) {
                best = &rs;
                bp = q;
                bv = v;
            }
        }
        s.endMove(i);
        if (!best) return false;
        s.move(i, *best, bp);
    }
    return true;
}

// ---- GeoNest-style failure-aware release-and-repack (ALGO §14.13; study prototype, Params::faMode) ----

namespace {

using Clipper2Lib::Path64;
using Clipper2Lib::Paths64;
using Clipper2Lib::Point64;
constexpr double kK = place::kScale;

collide::Shape shifted(const collide::Shape& s, geom::Vec2 d) {
    collide::Shape o;
    o.ring.resize(s.ring.size());
    for (size_t i = 0; i < s.ring.size(); ++i) o.ring[i] = {s.ring[i].x + d.x, s.ring[i].y + d.y};
    o.box = {s.box.x0 + d.x, s.box.y0 + d.y, s.box.x1 + d.x, s.box.y1 + d.y};
    o.poles.resize(s.poles.size());
    for (size_t i = 0; i < s.poles.size(); ++i) o.poles[i] = {{s.poles[i].c.x + d.x, s.poles[i].c.y + d.y}, s.poles[i].r};
    o.diam = s.diam;
    o.lam = s.lam;
    return o;
}

// NFP bottom-left insertion of single pieces among fixed obstacles, inside [xlo, xhi] ∩ [0, Lc] x [0, W]
// (same rule as place::blf: per policy angle the leftmost free reference point in strips of 200 mm, the angle
// with the smallest right edge wins, every candidate verified by the direct colShape test).
class Inserter {
public:
    Inserter(const State& s, place::NfpCache& cache, double xlo, double xhi, const place::Deadline& dl)
        : s_(s), pr_(s.problem()), cache_(cache), kinds_(cache.kinds()), dl_(dl),
          xlo_(std::fmax(0.0, xlo)), xhi_(std::fmin(s.Lc(), xhi)),
          grid_(cellOf(s.problem()), geom::AABB{0, 0, 3.0 * s.problem().L, s.problem().W}) {}

    static double cellOf(const io::Problem& pr) {
        std::vector<double> d;
        for (const auto& t : pr.types) d.push_back(t.col.diam);
        std::sort(d.begin(), d.end());
        return std::fmax(40.0, 0.5 * (d.empty() ? 80.0 : d[d.size() / 2]));
    }

    // False when (type, theta) is not a kind (free rotation): the repair is then skipped.
    bool addFixed(int type, double theta, geom::Vec2 p) {
        const int k = kinds_.find(type, theta);
        if (k < 0) return false;
        commit(k, std::llround(p.x * kK), std::llround(p.y * kK), p);
        return true;
    }

    bool place(int type, validate::Placement& out) {
        struct Best { bool ok = false; int kind = -1; int64_t px = 0, py = 0; double val = 0, ylow = 0; } best;
        const int64_t sw = static_cast<int64_t>(200.0 * kK);
        for (int k : kinds_.policyKinds(type, s_.policy())) {
            const place::KindInfo& ki = kinds_[k];
            const int64_t ix0 = static_cast<int64_t>(std::ceil((xlo_ - ki.origBox.x0) * kK)) + 1;
            const int64_t ix1 = static_cast<int64_t>(std::floor((xhi_ - ki.origBox.x1) * kK)) - 1;
            const int64_t iy0 = static_cast<int64_t>(std::ceil(-ki.origBox.y0 * kK)) + 1;
            const int64_t iy1 = static_cast<int64_t>(std::floor((pr_.W - ki.origBox.y1) * kK)) - 1;
            if (ix0 > ix1 || iy0 > iy1) continue;
            for (int64_t sx0 = ix0; sx0 <= ix1;) {
                if (dl_.expired()) return false;
                const int64_t sx1 = std::min(ix1, sx0 + sw);
                if (best.ok && sx0 / kK + ki.origBox.x1 > best.val + 1e-6) break;
                region(k, ki, sx0, sx1, iy0, iy1);
                cand_.clear();
                for (const Path64& p : reg_)
                    for (const Point64& q : p)
                        if (q.x >= sx0 && q.x <= sx1 && q.y >= iy0 && q.y <= iy1) cand_.push_back({q.x, q.y});
                std::sort(cand_.begin(), cand_.end());
                cand_.erase(std::unique(cand_.begin(), cand_.end()), cand_.end());
                bool found = false;
                for (const auto& c : cand_) {
                    if (!verify(ki, c.first, c.second)) continue;
                    const double val = c.first / kK + ki.origBox.x1, ylow = c.second / kK + ki.origBox.y0;
                    if (!best.ok || val < best.val - 1e-6 || (std::fabs(val - best.val) <= 1e-6 && ylow < best.ylow - 1e-6))
                        best = {true, k, c.first, c.second, val, ylow};
                    found = true;
                    break;
                }
                if (found) break;
                if (sx1 >= ix1) break;
                sx0 = sx1;
            }
        }
        if (!best.ok) return false;
        const geom::Vec2 p{best.px / kK, best.py / kK};
        commit(best.kind, best.px, best.py, p);
        out = {type, kinds_[best.kind].theta, p, 0};
        return true;
    }

private:
    struct Obs { int kind; int64_t px, py; collide::Shape col; };

    void commit(int k, int64_t px, int64_t py, geom::Vec2 p) {
        const place::KindInfo& ki = kinds_[k];
        const geom::AABB nb{(ki.nfpBox.x0 + px) / kK - 1e-3, (ki.nfpBox.y0 + py) / kK - 1e-3,
                            (ki.nfpBox.x1 + px) / kK + 1e-3, (ki.nfpBox.y1 + py) / kK + 1e-3};
        obs_.push_back({k, px, py, shifted(ki.col, p)});
        grid_.insert(static_cast<int>(obs_.size()) - 1, nb);
    }

    void region(int k, const place::KindInfo& ki, int64_t sx0, int64_t sx1, int64_t iy0, int64_t iy1) {
        clips_.clear();
        const place::IBox& b = ki.nfpBox;
        const geom::AABB q{(sx0 + b.x0) / kK - 2e-3, (iy0 + b.y0) / kK - 2e-3, (sx1 + b.x1) / kK + 2e-3,
                           (iy1 + b.y1) / kK + 2e-3};
        grid_.query(q, near_);
        std::sort(near_.begin(), near_.end());
        for (int id : near_) {
            const Obs& o = obs_[id];
            const place::Nfp& f = cache_.nfp(o.kind, k);
            if (f.box.x0 + o.px > sx1 || f.box.x1 + o.px < sx0 || f.box.y0 + o.py > iy1 || f.box.y1 + o.py < iy0) continue;
            for (const Path64& loop : f.loops) {
                Path64 t(loop.size());
                for (size_t i = 0; i < loop.size(); ++i) t[i] = Point64(loop[i].x + o.px, loop[i].y + o.py);
                clips_.push_back(std::move(t));
            }
        }
        reg_ = {Path64{Point64(sx0, iy0), Point64(sx1, iy0), Point64(sx1, iy1), Point64(sx0, iy1)}};
        if (clips_.empty()) return;
        clips_ = Clipper2Lib::RectClip(Clipper2Lib::Rect64(sx0 - 16, iy0 - 16, sx1 + 16, iy1 + 16), clips_);
        reg_ = Clipper2Lib::Difference(reg_, clips_, Clipper2Lib::FillRule::NonZero);
    }

    bool verify(const place::KindInfo& ki, int64_t px, int64_t py) {
        const collide::Shape sh = shifted(ki.col, {px / kK, py / kK});
        grid_.query(sh.box, near_);
        for (int id : near_)
            if (collide::collide(obs_[id].col, sh)) return false;
        return true;
    }

    const State& s_;
    const io::Problem& pr_;
    place::NfpCache& cache_;
    const place::Kinds& kinds_;
    place::Deadline dl_;
    double xlo_, xhi_;
    collide::Grid grid_;
    std::vector<Obs> obs_;
    std::vector<int> near_;
    Paths64 clips_, reg_;
    std::vector<std::pair<int64_t, int64_t>> cand_;
};

struct Pocket {
    double area = 0.0;   // mm^2, closed free component grown back by faDelta (approx.)
    geom::AABB box{};    // grown back by faDelta
    double score = 0.0;
};

// Free space of [0, Lc] x [0, W] minus every colShape, closed by `delta` (channels narrower than 2 delta
// are cut), split into connected components.
void findPockets(const State& s, double delta, std::vector<Pocket>& out) {
    out.clear();
    Paths64 obs;
    obs.reserve(s.size());
    for (int i = 0; i < s.size(); ++i) {
        const geom::Ring& r = s.item(i).world.ring;
        Path64 p;
        p.reserve(r.size());
        for (const geom::Vec2& v : r) p.push_back(Point64(std::llround(v.x * kK), std::llround(v.y * kK)));
        obs.push_back(std::move(p));
    }
    Paths64 u = Clipper2Lib::Union(obs, Clipper2Lib::FillRule::NonZero);
    if (delta > 0)
        u = Clipper2Lib::InflatePaths(u, delta * kK, Clipper2Lib::JoinType::Miter, Clipper2Lib::EndType::Polygon, 2.0);
    const int64_t X = std::llround(s.Lc() * kK), Y = std::llround(s.problem().W * kK);
    const int64_t Z = 0;
    const Paths64 rect{Path64{Point64(Z, Z), Point64(X, Z), Point64(X, Y), Point64(Z, Y)}};
    const Paths64 fr = Clipper2Lib::Difference(rect, u, Clipper2Lib::FillRule::NonZero);
    for (const Path64& p : fr) {
        const double a = Clipper2Lib::Area(p) / (kK * kK);
        if (!(a > 0.0)) continue;   // hole of a component (an island): ignored
        geom::AABB b{1e300, 1e300, -1e300, -1e300};
        double per = 0.0;
        for (size_t i = 0; i < p.size(); ++i) {
            const Point64& q = p[i];
            const Point64& n = p[(i + 1) % p.size()];
            b.x0 = std::fmin(b.x0, q.x / kK);
            b.y0 = std::fmin(b.y0, q.y / kK);
            b.x1 = std::fmax(b.x1, q.x / kK);
            b.y1 = std::fmax(b.y1, q.y / kK);
            per += std::hypot(static_cast<double>(n.x - q.x), static_cast<double>(n.y - q.y)) / kK;
        }
        out.push_back({a + delta * per, geom::grown(b, delta), 0.0});
    }
}

// Fixed pocket score (GeoNest rho(f, p)): area ratio x best axis-aligned box fit (original or 90-swapped).
double pocketScore(const Pocket& P, double areaF, double wf, double hf) {
    const double ar = std::fmin(1.0, P.area / areaF);
    const double wp = P.box.x1 - P.box.x0, hp = P.box.y1 - P.box.y0;
    const double f1 = std::fmin(1.0, wp / wf) * std::fmin(1.0, hp / hf);
    const double f2 = std::fmin(1.0, wp / hf) * std::fmin(1.0, hp / wf);
    return ar * std::fmax(f1, f2);
}

struct FaPose {
    double v = 0.0;               // unweighted overlap proxy at the pose
    const RotShape* rs = nullptr;
    geom::Vec2 p;
    double rel = 0.0;             // released area
    std::vector<int> R;           // release set, area descending
};

// Least-overlap pose of item f with its rotated box anchored in pocket P (centre and four corners per
// policy angle), refined by coordinate descent on the unweighted proxy.
bool explanatoryPose(State& s, int f, const Pocket& P, Rng& rng, FaPose& out) {
    const int t = s.item(f).rs.type;
    const double diam = s.item(f).rs.local.diam;
    double bestV = std::numeric_limits<double>::infinity();
    const RotShape* bestRs = nullptr;
    geom::Vec2 bestP;
    geom::AABB ifp;
    for (const RotShape& rs : s.angles(t)) {
        if (!s.ifp(rs, ifp)) continue;
        const geom::AABB& ob = rs.obox;
        const geom::Vec2 anchors[5] = {
            {0.5 * (P.box.x0 + P.box.x1) - 0.5 * (ob.x0 + ob.x1), 0.5 * (P.box.y0 + P.box.y1) - 0.5 * (ob.y0 + ob.y1)},
            {P.box.x0 - ob.x0, P.box.y0 - ob.y0},
            {P.box.x1 - ob.x1, P.box.y0 - ob.y0},
            {P.box.x0 - ob.x0, P.box.y1 - ob.y1},
            {P.box.x1 - ob.x1, P.box.y1 - ob.y1}};
        for (const geom::Vec2& a : anchors) {
            const geom::Vec2 q = s.clampIfp(rs, a);
            const double v = s.eval(f, rs, q, bestV);
            if (v < bestV) { bestV = v; bestRs = &rs; bestP = q; }
        }
    }
    if (!bestRs) return false;
    double step = 0.1 * diam;
    int evals = 0;
    while (bestV > 0.0 && step > 0.05 && evals < 40) {
        bool imp = false;
        const int d0 = rng.below(4);
        for (int dd = 0; dd < 4; ++dd) {
            const int d = (d0 + dd) % 4;
            geom::Vec2 q = bestP;
            if (d == 0) q.x += step; else if (d == 1) q.x -= step; else if (d == 2) q.y += step; else q.y -= step;
            q = s.clampIfp(*bestRs, q);
            if (q == bestP) continue;
            const double v = s.eval(f, *bestRs, q, bestV);
            ++evals;
            if (v < bestV) { bestV = v; bestP = q; imp = true; break; }
        }
        if (!imp) step *= 0.5;
    }
    out.v = bestV;
    out.rs = bestRs;
    out.p = bestP;
    return true;
}

// Move ids[k] to pls[k]; reverts and returns false unless every moved item is collision-free.
bool commitMoves(State& s, const std::vector<int>& ids, const std::vector<validate::Placement>& pls) {
    std::vector<Pose> old(ids.size());
    for (size_t k = 0; k < ids.size(); ++k) old[k] = {s.item(ids[k]).rs.theta, s.item(ids[k]).p};
    RotShape tmp;
    for (size_t k = 0; k < ids.size(); ++k) s.move(ids[k], s.rot(pls[k].type, pls[k].theta, tmp), pls[k].p);
    bool ok = true;
    for (int id : ids) ok = ok && !s.colliding(id);
    if (ok) return true;
    for (size_t k = 0; k < ids.size(); ++k) s.move(ids[k], s.rot(pls[k].type, old[k].theta, tmp), old[k].p);
    return false;
}

}  // namespace

int faRepair(State& s, place::NfpCache& cache, const Params& P, Rng& rng, const Control& ctl, FaStats* st) {
    FaStats local;
    FaStats& S = st ? *st : local;
    const auto t0 = Clock::now();
    ++S.calls;
    const io::Problem& pr = s.problem();
    std::vector<int> targets;
    s.collidingItems(targets);
    std::stable_sort(targets.begin(), targets.end(), [&](int a, int b) {
        return pr.types[s.item(a).rs.type].area < pr.types[s.item(b).rs.type].area;
    });
    std::vector<Pocket> pockets;
    bool pocketsValid = false;
    int repaired = 0;
    std::vector<validate::Placement> fixed;
    std::vector<char> skip(s.size(), 0);
    auto budgetLeft = [&]() {
        return std::chrono::duration<double>(Clock::now() - t0).count() < P.faBudget && !ctl.stop();
    };
    for (int f : targets) {
        if (!budgetLeft()) break;
        if (!s.colliding(f)) continue;   // resolved by an earlier repair
        ++S.targets;
        const int t = s.item(f).rs.type;
        // (0) insertion of the target into a hole, nothing released
        {
            const auto td = Clock::now();
            struct Acc { double& a; Clock::time_point t; ~Acc() { a += since(t); } } acc{S.tDirect, td};
            Inserter ins(s, cache, 0.0, s.Lc(), ctl.dl);
            bool ok = true;
            for (int j = 0; j < s.size() && ok; ++j)
                if (j != f) ok = ins.addFixed(s.item(j).rs.type, s.item(j).rs.theta, s.item(j).p);
            if (!ok) break;   // off-table angles (free rotation): no NFPs
            validate::Placement pl;
            if (ins.place(t, pl) && commitMoves(s, {f}, {pl})) {
                ++S.direct;
                ++repaired;
                pocketsValid = false;
                continue;
            }
        }
        if (!P.faRelease) continue;
        if (!budgetLeft()) break;
        // (1) pockets and explanatory poses
        if (!pocketsValid) {
            const auto tp = Clock::now();
            findPockets(s, P.faDelta, pockets);
            S.tPockets += since(tp);
            pocketsValid = true;
        }
        const double areaF = pr.types[t].area;
        const geom::AABB& fb = s.item(f).rs.obox;
        std::vector<int> elig;
        for (int k = 0; k < static_cast<int>(pockets.size()); ++k) {
            if (pockets[k].area < P.faMinPocket * areaF) continue;
            pockets[k].score = pocketScore(pockets[k], areaF, fb.x1 - fb.x0, fb.y1 - fb.y0);
            elig.push_back(k);
        }
        S.pockets += static_cast<long long>(elig.size());
        if (P.faRandom) {
            for (int k = static_cast<int>(elig.size()) - 1; k > 0; --k) std::swap(elig[k], elig[rng.below(k + 1)]);
        } else {
            std::stable_sort(elig.begin(), elig.end(), [&](int a, int b) { return pockets[a].score > pockets[b].score; });
        }
        if (static_cast<int>(elig.size()) > P.faPockets) elig.resize(P.faPockets);
        static const bool fadbg = std::getenv("NEST_FADEBUG") != nullptr;
        if (fadbg) {
            std::fprintf(stderr, "fadbg target %d type %d area %.0f box %.0fx%.0f at (%.0f,%.0f); pockets %zu\n", f, t, areaF,
                         fb.x1 - fb.x0, fb.y1 - fb.y0, s.item(f).p.x, s.item(f).p.y, pockets.size());
            for (int k : elig)
                std::fprintf(stderr, "fadbg   pocket area %.0f box [%.0f,%.0f]x[%.0f,%.0f] score %.3f\n", pockets[k].area,
                             pockets[k].box.x0, pockets[k].box.x1, pockets[k].box.y0, pockets[k].box.y1, pockets[k].score);
        }
        std::vector<FaPose> cands;
        bool done = false;
        for (int k : elig) {
            FaPose c;
            if (!explanatoryPose(s, f, pockets[k], rng, c)) continue;
            s.collidersAt(f, *c.rs, c.p, c.R);
            if (c.R.empty()) {   // the pocket takes the target as it is
                if (commitMoves(s, {f}, {{t, c.rs->theta, c.p, 0}})) {
                    ++S.zeroPose;
                    ++repaired;
                    pocketsValid = false;
                    done = true;
                    break;
                }
                continue;
            }
            if (static_cast<int>(c.R.size()) > P.faMaxRelease) continue;
            if (P.faLocal > 0) {   // local mode: also release the items next to the target pose
                const geom::AABB box = geom::grown(shifted(c.rs->local, c.p).box, P.faLocal);
                for (int j = 0; j < s.size(); ++j) {
                    if (j == f || std::find(c.R.begin(), c.R.end(), j) != c.R.end()) continue;
                    if (geom::overlaps(box, s.item(j).world.box)) c.R.push_back(j);
                }
                if (static_cast<int>(c.R.size()) > 2 * P.faMaxRelease) continue;
            }
            std::stable_sort(c.R.begin(), c.R.end(), [&](int a, int b) {
                return pr.types[s.item(a).rs.type].area > pr.types[s.item(b).rs.type].area;
            });
            for (int j : c.R) c.rel += pr.types[s.item(j).rs.type].area;
            cands.push_back(std::move(c));
        }
        if (done) continue;
        if (cands.empty()) { ++S.noPose; continue; }
        if (!P.faRandom)
            std::stable_sort(cands.begin(), cands.end(), [](const FaPose& a, const FaPose& b) {
                return a.rel < b.rel || (a.rel == b.rel && a.v < b.v);
            });
        // (2) release and repack: the target at its explanatory pose, the released items re-placed by NFP
        // insertion in a window around them, everything else fixed
        int tries = 0;
        for (const FaPose& c : cands) {
            if (tries++ >= P.faTries || !budgetLeft()) break;
            ++S.tries;
            struct Acc { double& a; Clock::time_point t; ~Acc() { a += since(t); } } acc{S.tTries, Clock::now()};
            geom::AABB win = shifted(c.rs->local, c.p).box;
            for (int j : c.R) {
                const geom::AABB& b = s.item(j).world.box;
                win = {std::fmin(win.x0, b.x0), std::fmin(win.y0, b.y0), std::fmax(win.x1, b.x1), std::fmax(win.y1, b.y1)};
            }
            Inserter ins(s, cache, win.x0 - P.faWin, win.x1 + P.faWin, ctl.dl);
            for (int j : c.R) skip[j] = 1;
            bool ok = true;
            for (int j = 0; j < s.size() && ok; ++j)
                if (j != f && !skip[j]) ok = ins.addFixed(s.item(j).rs.type, s.item(j).rs.theta, s.item(j).p);
            for (int j : c.R) skip[j] = 0;
            ok = ok && ins.addFixed(t, c.rs->theta, c.p);
            std::vector<int> ids{f};
            std::vector<validate::Placement> pls{{t, c.rs->theta, c.p, 0}};
            for (int j : c.R) {
                if (!ok) break;
                validate::Placement pl;
                ok = ins.place(s.item(j).rs.type, pl);
                ids.push_back(j);
                pls.push_back(pl);
            }
            if (fadbg)
                std::fprintf(stderr, "fadbg   try pose v=%.3g at (%.0f,%.0f) R=%zu rel=%.0f placed %zu of %zu -> %s\n", c.v, c.p.x,
                             c.p.y, c.R.size(), c.rel, pls.size() - 1 - (ok ? 0 : 1), c.R.size(), ok ? "ok" : "fail");
            if (ok && commitMoves(s, ids, pls)) {
                ++S.released;
                ++repaired;
                pocketsValid = false;
                break;
            }
        }
    }
    if (s.pairCount() == 0) ++S.solved;
    S.seconds += std::chrono::duration<double>(Clock::now() - t0).count();
    return repaired;
}

bool faKick(State& s, const Params& P, Rng& rng, FaStats* st) {
    std::vector<int> targets;
    s.collidingItems(targets);
    if (targets.empty()) return false;
    const int f = targets[rng.below(static_cast<int>(targets.size()))];
    const io::Problem& pr = s.problem();
    std::vector<Pocket> pockets;
    findPockets(s, P.faDelta, pockets);
    const int t = s.item(f).rs.type;
    const double areaF = pr.types[t].area;
    const geom::AABB& fb = s.item(f).rs.obox;
    std::vector<int> elig;
    for (int k = 0; k < static_cast<int>(pockets.size()); ++k) {
        if (pockets[k].area < P.faMinPocket * areaF) continue;
        pockets[k].score = pocketScore(pockets[k], areaF, fb.x1 - fb.x0, fb.y1 - fb.y0);
        elig.push_back(k);
    }
    if (elig.empty()) return false;
    int k = elig[0];
    if (P.faRandom) k = elig[rng.below(static_cast<int>(elig.size()))];
    else
        for (int e : elig)
            if (pockets[e].score > pockets[k].score) k = e;
    FaPose c;
    if (!explanatoryPose(s, f, pockets[k], rng, c)) return false;
    s.move(f, *c.rs, c.p);
    if (st) ++st->kicks;
    return true;
}

std::optional<std::vector<validate::Placement>> explore(State& s, const std::vector<validate::Placement>& start,
                                                         const Params& P, Rng& rng, Control& ctl,
                                                         const ExploreHooks& hooks, ExploreStats* st) {
    ExploreStats local;
    ExploreStats& S = st ? *st : local;
    const double L = s.problem().L;
    Searcher srch(s, P, rng);
    if ((P.faMode & 8) && hooks.cache) {   // ALGO §14.13: repair the last few failed targets inside separate()
        ctl.repair = [&s, &hooks, &P, &rng, &ctl, &S]() { faRepair(s, *hooks.cache, P, rng, ctl, &S.fa); };
        ctl.repairPairs = P.faMaxPairs;
    }
    struct ResetRepair { Control& c; ~ResetRepair() { c.repair = nullptr; } } resetRepair{ctl};
    s.load(start, 3.0 * L);
    // Step 0 (ALGO §14.17): an item that fits [0, L] x [0, W] at no policy angle makes N unreachable. Without
    // this check its empty IFP left it outside every shrunk container, separate() reported success at once and
    // the length never dropped: explore() spun on no-op separations until the deadline.
    if (minFitLength(s) > L) {
        ++S.unreachable;
        return std::nullopt;
    }
    if (s.pairCount() > 0) {
        // Not expected for BLF layouts; make the start feasible inside the strip first.
        const SepResult r = srch.separate(P.nMaxExplore, ctl, &S.sep);
        if (r != SepResult::Feasible) return std::nullopt;
    }
    std::vector<Pose> bestFeas;
    s.poses(bestFeas);
    double lbest = s.usedLength();
    if (hooks.onFeasible) hooks.onFeasible(s, lbest);
    double r = P.r0;
    double rMaxN = P.rMax;    // rCapFail (ALGO §14.17): lowered to rCapFail after the first failed separation
    int fails = 0;
    int contFails = 0;        // failMode 1: consecutive failed separations at ltry from the kept infeasible state
    double lcont = 0.0;       // failMode 1: length of the kept infeasible state
    double jumpGap = P.rJump > 0.0 ? P.rJump * lbest : -1.0;   // rJump: try L directly once lbest - L <= jumpGap
    while (true) {
        if (lbest <= L) {
            s.restore(bestFeas);
            return s.placements();
        }
        if (ctl.stop()) return std::nullopt;
        if (hooks.adopt) {
            // share mode: switch to a clearly shorter feasible layout found by another worker
            std::vector<validate::Placement> lay;
            int pol = s.policy();
            double len = lbest;
            if (hooks.adopt(lay, pol, len) && len < lbest) {
                if (pol != s.policy()) s.setPolicy(pol);
                s.load(lay, 3.0 * L);
                if (s.pairCount() == 0) {
                    s.poses(bestFeas);
                    lbest = s.usedLength();
                    if (P.adoptR == 0) r = P.r0;   // adoptR 1: keep this worker's step (ALGO §14.17)
                    fails = 0;
                    contFails = 0;
                    ++S.adopted;
                    continue;
                }
                s.restore(bestFeas);   // not expected: keep our own layout
            }
        }
        double ltry;
        const double re = r * hooks.rScale;   // this worker's step (stepDiv); == r by default
        if (contFails > 0) {
            // failMode 1 (sparrow-style): keep the best infeasible state of the failed attempt at the
            // same length, disrupt it and separate again instead of falling back to bestFeas.
            ltry = lcont;
            ++S.disrupts;
            if (!((P.faMode & 4) && faKick(s, P, rng, &S.fa))) disrupt(s, rng);
        } else {
            double rs = re;
            if (jumpGap >= 0.0 && lbest - L <= jumpGap) {
                rs = 1.0 - L / lbest;              // rJump: straight to L; the next direct try needs half the gap
                jumpGap = 0.5 * (lbest - L);
            }
            ltry = std::max(L, lbest * (1.0 - rs));
            s.restore(bestFeas);
            const int split = (P.splitMode > 0 && rs <= P.splitBelow) ? P.splitMode : 0;
            if (split == 2) {
                shrinkSparse(s, lbest, lbest - ltry, rng, P.splitK, bestFeas);
            } else if (P.shrinkMode == 1 || split == 1) {
                s.setLc(lbest);
                s.shrinkAt(rng.uni(0.0, lbest), lbest - ltry);
            } else {
                s.setLc(ltry);
            }
            // step 0: items whose angle no longer fits the shorter container take a fitting policy angle
            if (!fitContainer(s)) {
                ++S.unreachable;
                return std::nullopt;
            }
            if ((P.faMode & 2) && hooks.cache && s.pairCount() > 0 && s.pairCount() <= P.faMaxPairs) {
                const long long p0 = s.pairCount();
                faRepair(s, *hooks.cache, P, rng, ctl, &S.fa);
                if (hooks.debug >= 0)
                    std::fprintf(stderr, "dbg w%d fa-tail ltry=%.1f pairs %lld -> %lld\n", hooks.debug, ltry, p0, s.pairCount());
            }
        }
        const int nMax = ltry <= L ? P.nMaxFinal : (P.nMaxSmall > 0 && re <= P.splitBelow) ? P.nMaxSmall : P.nMaxExplore;
        const long long it0 = S.sep.iters, mv0 = S.sep.moves, ev0 = s.evals;
        const auto tc = Clock::now();
        SepResult res = srch.separate(nMax, ctl, &S.sep);
        if (hooks.debug >= 0)
            std::fprintf(stderr, "dbg w%d sep ltry=%.1f (lbest %.1f r=%.4f cont=%d) -> %s in %.3f s, %lld iters, %lld moves, %lld evals, pairs=%lld z=%.4g\n",
                         hooks.debug, ltry, lbest, r, contFails,
                         res == SepResult::Feasible ? "OK" : res == SepResult::Stopped ? "stop" : "fail",
                         std::chrono::duration<double>(Clock::now() - tc).count(), S.sep.iters - it0, S.sep.moves - mv0,
                         s.evals - ev0, s.pairCount(), s.overlap());
        if (res == SepResult::Infeasible && (P.faMode & 1) && hooks.cache && s.pairCount() <= P.faMaxPairs) {
            // GeoNest-style repair of the failed targets left by GLS (ALGO §14.13)
            const long long p0 = s.pairCount();
            const auto tf = Clock::now();
            const int nrep = faRepair(s, *hooks.cache, P, rng, ctl, &S.fa);
            if (s.pairCount() == 0) res = SepResult::Feasible;
            if (hooks.debug >= 0)
                std::fprintf(stderr, "dbg w%d fa ltry=%.1f pairs %lld -> %lld (%d repaired) in %.3f s\n", hooks.debug, ltry,
                             p0, s.pairCount(), nrep, std::chrono::duration<double>(Clock::now() - tf).count());
        }
        if (res == SepResult::Feasible) {
            s.poses(bestFeas);
            lbest = s.usedLength();
            r = std::min(rMaxN, 1.5 * r);
            fails = 0;
            contFails = 0;
            ++S.shrinkOk;
            if (hooks.onFeasible) hooks.onFeasible(s, lbest);
            continue;
        }
        if (res == SepResult::Stopped) {
            if (ctl.stop()) return std::nullopt;
            contFails = 0;   // preempted (share mode): adopt the better layout at the top of the loop
            continue;
        }
        ++S.shrinkFail;
        if (P.rCapFail > 0.0 && P.rCapFail < rMaxN) rMaxN = P.rCapFail;
        if (P.failMode == 1) {
            if (++contFails <= P.maxContFails) {
                lcont = ltry;
                continue;
            }
            contFails = 0;
            r = std::min(rMaxN, std::max(P.rMin, 0.5 * r));
            continue;
        }
        r = std::max(P.rMin, 0.5 * r);
        if (r <= P.rMin) ++fails;
        if (fails >= 3) {
            fails = 0;
            s.restore(bestFeas);
            s.setLc(lbest);
            ++S.disrupts;
            if (!disrupt(s, rng)) continue;
            const SepResult d = srch.separate(P.nMaxExplore, ctl, &S.sep);
            if (d == SepResult::Feasible) {
                s.poses(bestFeas);
                lbest = s.usedLength();
                ++S.disruptOk;
                if (hooks.onFeasible) hooks.onFeasible(s, lbest);
            } else if (d == SepResult::Stopped && ctl.stop()) {
                return std::nullopt;
            }
        }
    }
}

namespace {

struct Shared {
    std::mutex m;                                  // guards inc*, gains, progress, bestLen, publishing
    std::atomic<int> solvedN{0};
    std::atomic<bool> stop{false};
    std::atomic<long long> lastProgressNs{0};      // since t0
    std::vector<validate::Placement> inc;          // published layout of solvedN sets
    int incPolicy = 0;
    double bestLen = std::numeric_limits<double>::infinity();   // best feasible length for solvedN + 1
    int shareN = -1;                               // share mode: N of shareLay (the layout of bestLen)
    std::vector<validate::Placement> shareLay;
    int sharePolicy = 0;
    std::vector<std::pair<double, int>> gains;
    std::vector<double> progress;
    bool stalled = false;
    std::string error;
    // restartStall (study prototype, ALGO §14): epoch counter; every worker restarts when it changes
    std::atomic<int> epoch{0};
    std::atomic<long long> epochStartNs{0};
};

long long nsSince(Clock::time_point t0) {
    return std::chrono::duration_cast<std::chrono::nanoseconds>(Clock::now() - t0).count();
}

}  // namespace

ImproveResult improve(const io::Problem& pr, place::NfpCache& cache, const place::PortfolioResult& p1,
                      const ImproveConfig& cfg, const PublishFn& publish) {
    ImproveResult out;
    out.tStart = since(cfg.t0);
    out.n = p1.n;
    Shared sh;
    sh.solvedN = p1.n;
    sh.inc = p1.best.items;
    sh.incPolicy = p1.bestVariant >= 0 ? p1.variants[p1.bestVariant].cfg.policy : 0;
    sh.lastProgressNs = nsSince(cfg.t0);
    sh.progress.push_back(out.tStart);
    const int n0 = p1.n;
    const int T = std::max(1, cfg.threads);
    out.workers = T;
    if (pr.ubGap <= n0) {
        out.tEnd = since(cfg.t0);
        return out;
    }

    struct WorkerStats {
        long long evals = 0;
        ExploreStats ex;
        double seconds = 0.0;
    };
    std::vector<WorkerStats> ws(T);
    std::vector<int> ranked;   // variants with a phase-1 strip of n0 + 1 sets, by length (startSort)
    for (int v = 0; v < static_cast<int>(p1.variants.size()); ++v)
        if (p1.variants[v].res.strips.count(n0 + 1)) ranked.push_back(v);
    std::stable_sort(ranked.begin(), ranked.end(), [&](int a, int b) {
        return p1.variants[a].res.strips.at(n0 + 1).length < p1.variants[b].res.strips.at(n0 + 1).length;
    });

    auto stallCheck = [&]() {
        if (!(cfg.stall > 0.0)) return false;
        const long long now = nsSince(cfg.t0);
        if (static_cast<double>(now - sh.lastProgressNs.load()) * 1e-9 >= cfg.stall) {
            if (!sh.stop.exchange(true)) {
                std::lock_guard<std::mutex> lk(sh.m);
                sh.stalled = true;
            }
            return true;
        }
        return false;
    };

    // restartStall: true when this worker's epoch is over (another worker started a new one, or the
    // best length of N has not improved for restartStall s, and this call starts the new epoch).
    auto restartCheck = [&](int myEpoch, int N) {
        if (!(cfg.params.restartStall > 0.0)) return false;
        if (sh.epoch.load(std::memory_order_relaxed) != myEpoch) return true;
        const long long now = nsSince(cfg.t0);
        const long long ref = std::max(sh.lastProgressNs.load(), sh.epochStartNs.load());
        if (static_cast<double>(now - ref) * 1e-9 < cfg.params.restartStall) return false;
        int e = myEpoch;
        if (sh.epoch.compare_exchange_strong(e, myEpoch + 1)) {
            sh.epochStartNs = now;
            std::lock_guard<std::mutex> lk(sh.m);
            sh.bestLen = std::numeric_limits<double>::infinity();
            sh.shareN = -1;
            if (cfg.verbose)
                std::fprintf(stderr, "nest: phase2 restart epoch=%d N=%d at t=%.3f\n", myEpoch + 1, N, 1e-9 * now);
        }
        return true;
    };

    auto worker = [&](int k) {
        const auto tw = Clock::now();
        WorkerStats& W = ws[k];
        State st(pr, sh.incPolicy);
        long long itersLeft = cfg.iters;
        int lastN = -1, attempt = 0;   // a repeated N (validator rejection) gets a fresh seed
        try {
            while (!sh.stop.load() && !cfg.dl.expired()) {
                const int N = sh.solvedN.load() + 1;
                attempt = N == lastN ? attempt + 1 : 0;
                lastN = N;
                if (N > pr.ubGap) { sh.stop = true; break; }
                // start layout
                std::vector<validate::Placement> start;
                int policy = 0;
                int v = k % place::kNumVariants;
                bool fromStrip = false;
                const int myEpoch = sh.epoch.load();   // > 0 only with restartStall (study prototype)
                if (cfg.params.startSort && N == n0 + 1) {
                    // phase-1 strips of n0 + 1 sets, shortest first; worker k takes rank k (or k mod startTop)
                    const int m = static_cast<int>(ranked.size());
                    const int S = cfg.params.startTop > 0 ? std::min(m, cfg.params.startTop) : m;
                    if (S > 0 && (cfg.params.startTop > 0 || k < m)) v = ranked[k % S];
                    else v = -1;
                }
                if (myEpoch > 0) {
                    // restart: mode 0 takes the next unused phase-1 strips of n0 + 1 (by length), else appends
                    const int idx = myEpoch * T + k;
                    v = (cfg.params.restartMode == 0 && idx < static_cast<int>(ranked.size())) ? ranked[idx] : -1;
                    if (cfg.params.restartMode == 1) {
                        place::BlfConfig bc = place::variantConfig((k + myEpoch * T) % place::kNumVariants, cfg.seed);
                        bc.seed = mixSeed(cfg.seed, static_cast<uint64_t>(k) + 7919ULL * myEpoch, static_cast<uint64_t>(N));
                        std::optional<place::Layout> G = place::blf(pr, cache, N, bc, nullptr, 0.0, cfg.dl);
                        if (!G) break;   // deadline
                        start = std::move(G->items);
                        policy = bc.policy;
                        fromStrip = true;
                    }
                }
                if (cfg.params.appendStart > 0 && k >= T - cfg.params.appendStart) v = -1;   // study: append instead
                if (!fromStrip && N == n0 + 1 && v >= 0 && v < static_cast<int>(p1.variants.size())) {
                    const auto& strips = p1.variants[v].res.strips;
                    auto it = strips.find(N);
                    if (it != strips.end()) {
                        start = it->second.items;
                        policy = p1.variants[v].cfg.policy;
                        fromStrip = true;
                    }
                }
                if (!fromStrip) {
                    place::Layout F;
                    {
                        std::lock_guard<std::mutex> lk(sh.m);
                        if (sh.solvedN.load() + 1 != N) continue;
                        F.items = sh.inc;
                        policy = sh.incPolicy;
                    }
                    F.length = place::usedLength(pr, F.items);
                    place::BlfConfig bc = place::variantConfig((k + myEpoch * T) % place::kNumVariants, cfg.seed);
                    bc.policy = policy;
                    bc.seed = k == 0 && myEpoch == 0
                                  ? 0
                                  : mixSeed(cfg.seed, static_cast<uint64_t>(k) + 7919ULL * myEpoch, static_cast<uint64_t>(N));
                    const double x0 = cfg.params.appendBack < 0 ? (F.items.empty() ? 0.0 : F.length + 1.002)
                                                                : std::max(0.0, F.length - cfg.params.appendBack);
                    std::optional<place::Layout> G = place::blf(pr, cache, 1, bc, &F, x0, cfg.dl);
                    if (!G) break;   // deadline (a single set always fits in the 3L strip)
                    start = std::move(G->items);
                }
                if (st.policy() != policy) st.setPolicy(policy);
                Rng rng(mixSeed(cfg.seed, static_cast<uint64_t>(k), static_cast<uint64_t>(N) + 1000003ULL * attempt));
                Control ctl;
                ctl.dl = cfg.dl;
                ctl.iters = cfg.iters > 0 ? &itersLeft : nullptr;
                ctl.abort = [&]() {
                    return sh.stop.load(std::memory_order_relaxed) || sh.solvedN.load() >= N || stallCheck() ||
                           restartCheck(myEpoch, N);
                };
                ExploreHooks hooks;
                hooks.debug = std::getenv("NEST_DEBUG") ? k : -1;
                hooks.cache = &cache;
                if (cfg.params.stepDiv > 1.0) hooks.rScale = std::pow(cfg.params.stepDiv, -static_cast<double>(k % 4));
                double myBest = std::numeric_limits<double>::infinity();   // this worker's best length for N
                hooks.onFeasible = [&](const State& cur, double len) {
                    myBest = std::min(myBest, len);
                    std::lock_guard<std::mutex> lk(sh.m);
                    if (sh.solvedN.load() + 1 != N || sh.epoch.load() != myEpoch) return;
                    if (len < sh.bestLen && cfg.params.shareTol > 0) {
                        sh.shareN = N;
                        sh.shareLay = cur.placements();
                        sh.sharePolicy = cur.policy();
                    }
                    if (len < sh.bestLen * (1.0 - kProgressFrac)) {
                        sh.bestLen = len;
                        sh.lastProgressNs = nsSince(cfg.t0);
                        sh.progress.push_back(since(cfg.t0));
                        if (cfg.verbose)
                            std::fprintf(stderr, "nest: phase2 N=%d len=%.1f (worker %d) t=%.3f\n", N, len, k,
                                         sh.progress.back());
                    } else if (len < sh.bestLen) {
                        sh.bestLen = len;
                    }
                };
                if (cfg.params.shareTol > 0)
                    ctl.preempt = [&]() {
                        std::lock_guard<std::mutex> lk(sh.m);
                        return sh.shareN == N && sh.bestLen < myBest * (1.0 - cfg.params.shareTol);
                    };
                if (cfg.params.shareTol > 0)
                    hooks.adopt = [&](std::vector<validate::Placement>& lay, int& pol, double& len) {
                        std::lock_guard<std::mutex> lk(sh.m);
                        if (sh.shareN != N || sh.epoch.load() != myEpoch ||
                            !(sh.bestLen < len * (1.0 - cfg.params.shareTol)))
                            return false;
                        lay = sh.shareLay;
                        pol = sh.sharePolicy;
                        len = sh.bestLen;
                        myBest = len;
                        return true;
                    };
                const long long unreach0 = W.ex.unreachable;
                std::optional<std::vector<validate::Placement>> lay = explore(st, start, cfg.params, rng, ctl, hooks, &W.ex);
                W.evals = st.evals;
                if (!lay) {
                    if (cfg.iters > 0 && itersLeft <= 0) break;
                    if (W.ex.unreachable > unreach0) {   // step 0: N cannot be reached with this policy; stop
                        if (cfg.verbose)
                            std::fprintf(stderr, "nest: phase2 worker %d: N=%d unreachable (a piece fits no policy angle)\n",
                                         k, N);
                        break;
                    }
                    continue;   // aborted: another worker solved N, or time is up (loop condition)
                }
                std::lock_guard<std::mutex> lk(sh.m);
                if (sh.solvedN.load() >= N) continue;
                if (publish(*lay, N)) {
                    sh.inc = *lay;
                    sh.incPolicy = st.policy();
                    sh.solvedN = N;
                    sh.bestLen = std::numeric_limits<double>::infinity();
                    const double t = since(cfg.t0);
                    sh.gains.push_back({t, N});
                    sh.progress.push_back(t);
                    sh.lastProgressNs = nsSince(cfg.t0);
                    if (cfg.verbose)
                        std::fprintf(stderr, "nest: phase2 N=%d by worker %d (policy %d, %s) at t=%.3f s\n", N, k,
                                     st.policy(), fromStrip ? "strip" : "append", t);
                    if (N >= pr.ubGap) sh.stop = true;
                } else {
                    std::fprintf(stderr, "nest: phase2 N=%d from worker %d was rejected by the validator\n", N, k);
                }
            }
        } catch (const std::exception& e) {
            std::lock_guard<std::mutex> lk(sh.m);
            if (sh.error.empty()) sh.error = e.what();
        } catch (...) {
            std::lock_guard<std::mutex> lk(sh.m);
            if (sh.error.empty()) sh.error = "unknown exception";
        }
        W.evals = st.evals;
        W.seconds = std::chrono::duration<double>(Clock::now() - tw).count();
    };

    if (T == 1) {
        worker(0);
    } else {
        std::vector<std::thread> pool;
        for (int k = 0; k < T; ++k) pool.emplace_back(worker, k);
        for (auto& th : pool) th.join();
    }
    out.tEnd = since(cfg.t0);
    out.n = sh.solvedN.load();
    for (const WorkerStats& w : ws) {
        out.evals += w.evals;
        out.iters += w.ex.sep.iters;
        out.moves += w.ex.sep.moves;
        out.sepCalls += w.ex.sep.calls;
        out.sepFeasible += w.ex.sep.feasible;
        out.disrupts += w.ex.disrupts;
        out.workerSeconds += w.seconds;
        out.fa.add(w.ex.fa);
    }
    if (cfg.params.faMode && cfg.verbose)
        std::fprintf(stderr,
                     "nest: phase2 fa calls=%lld targets=%lld direct=%lld zero=%lld released=%lld tries=%lld pockets=%lld "
                     "nopose=%lld solved=%lld kicks=%lld time=%.3f s (direct %.3f, pockets %.3f, tries %.3f)\n",
                     out.fa.calls, out.fa.targets, out.fa.direct, out.fa.zeroPose, out.fa.released, out.fa.tries,
                     out.fa.pockets, out.fa.noPose, out.fa.solved, out.fa.kicks, out.fa.seconds, out.fa.tDirect,
                     out.fa.tPockets, out.fa.tTries);
    out.gains = sh.gains;
    out.progress = sh.progress;
    out.stalled = sh.stalled;
    out.error = sh.error;
    return out;
}

}  // namespace opt
