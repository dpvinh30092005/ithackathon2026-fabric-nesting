#include "place/blf.hpp"

#include <algorithm>
#include <chrono>
#include <cmath>
#include <map>
#include <memory>
#include <numeric>
#include <utility>

#include "collide/grid.hpp"
#include "geom/polygon.hpp"
#ifdef D3_MOTIF
#ifdef D3_LOOKAHEAD
#error "Choose one research object"
#endif
#include "motif.hpp"
#endif
#ifdef D3_LOOKAHEAD
#include "lookahead.hpp"
#include <limits>
#include <stdexcept>
#endif

namespace place {

namespace {

constexpr double kTieTol = 1e-6;   // mm: criterion values closer than this tie (then lower y wins)

#if !defined(D3_LOOKAHEAD) && !defined(D3_MOTIF)
uint64_t splitmix(uint64_t& s) {
    uint64_t z = (s += 0x9E3779B97F4A7C15ULL);
    z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
    z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL;
    return z ^ (z >> 31);
}
double uniform01(uint64_t& s) { return static_cast<double>(splitmix(s) >> 11) * (1.0 / 9007199254740992.0); }
#endif

IBox boxOfPaths(const Paths64& ps) {
    IBox b{INT64_MAX, INT64_MAX, INT64_MIN, INT64_MIN};
    for (const Path64& p : ps)
        for (const Point64& q : p) {
            b.x0 = std::min(b.x0, q.x);
            b.y0 = std::min(b.y0, q.y);
            b.x1 = std::max(b.x1, q.x);
            b.y1 = std::max(b.y1, q.y);
        }
    if (b.x0 > b.x1) b = IBox{};
    return b;
}

collide::Shape translatedShape(const collide::Shape& s, geom::Vec2 d) {
    collide::Shape o;
    o.ring.resize(s.ring.size());
    for (size_t i = 0; i < s.ring.size(); ++i) o.ring[i] = s.ring[i] + d;
    o.box = {s.box.x0 + d.x, s.box.y0 + d.y, s.box.x1 + d.x, s.box.y1 + d.y};
    o.poles.resize(s.poles.size());
    for (size_t i = 0; i < s.poles.size(); ++i) o.poles[i] = {s.poles[i].c + d, s.poles[i].r};
    o.diam = s.diam;
    o.lam = s.lam;
    return o;
}

#if !defined(D3_LOOKAHEAD) && !defined(D3_MOTIF)
// Longest side of the minimum-area bounding rectangle (the mbr4 primary angle puts it on x).
double mbrLength(const io::PieceType& T) {
    if (T.isCircle) return 2 * T.radius;
    const double th = T.angles[static_cast<int>(geom::AnglePolicy::Mbr4)].empty()
                          ? 0.0 : T.angles[static_cast<int>(geom::AnglePolicy::Mbr4)][0];
    const geom::AABB b = geom::bounds(geom::rotated(T.orig, th));
    return std::fmax(b.x1 - b.x0, b.y1 - b.y0);
}
#endif

struct Part {
    const KindInfo* ki;   // global kind or an entry of `extra`
    int kind;             // global kind id, or -1 - (index into extra)
    int64_t px, py;       // reference point on the K grid (NFP translation)
    collide::Shape col;   // world colShape (exact double position)
};

class Blf {
public:
    Blf(const io::Problem& pr, NfpCache& cache, const BlfConfig& cfg, double x0, Deadline dl)
        : pr_(pr), cache_(cache), kinds_(cache.kinds()), cfg_(cfg), dl_(dl), x0_(x0),
          Lmax_(kStripFactor * pr.L), sw_(static_cast<int64_t>(std::llround(kStripWidth * kScale))),
          grid_(cellSize(pr), geom::AABB{0, 0, kStripFactor * pr.L, pr.W}),
          ptr_(static_cast<size_t>(kinds_.count()), -1), rc_(static_cast<size_t>(kinds_.count())) {}

    static double cellSize(const io::Problem& pr) {
        std::vector<double> d;
        for (const auto& t : pr.types) d.push_back(t.col.diam);
        std::sort(d.begin(), d.end());
        const double med = d.empty() ? 80.0 : d[d.size() / 2];
        return std::fmax(40.0, 0.5 * med);
    }

    void addFixed(const validate::Placement& pl) {
        int k = kinds_.find(pl.type, pl.theta);
        const KindInfo* ki;
        if (k >= 0) {
            ki = &kinds_[k];
        } else {
            extra_.push_back(std::make_unique<KindInfo>(makeKindInfo(pr_, pl.type, pl.theta)));
            k = -1 - static_cast<int>(extra_.size() - 1);
            ki = extra_.back().get();
        }
        commit(ki, k, std::llround(pl.p.x * kScale), std::llround(pl.p.y * kScale), pl.p);
    }

    // Place one piece of `type`; false when it does not fit before Lmax.
    bool place(int type, std::vector<validate::Placement>& out, BlfStats& st) {
        struct Best { bool ok = false; int kind = -1; int64_t px = 0, py = 0; double val = 0, ylow = 0; } best;
        for (int k : kinds_.policyKinds(type, cfg_.policy)) {
#ifdef D3_LOOKAHEAD
            if (onlyKind_ >= 0 && k != onlyKind_) continue;
#endif
            const KindInfo& ki = kinds_[k];
            const int64_t ix0 = static_cast<int64_t>(std::ceil((x0_ - ki.origBox.x0) * kScale)) + 1;
            const int64_t ix1 = static_cast<int64_t>(std::floor((Lmax_ - ki.origBox.x1) * kScale)) - 1;
            const int64_t iy0 = static_cast<int64_t>(std::ceil(-ki.origBox.y0 * kScale)) + 1;
            const int64_t iy1 = static_cast<int64_t>(std::floor((pr_.W - ki.origBox.y1) * kScale)) - 1;
            if (ix0 > ix1 || iy0 > iy1) continue;
            const double critOff = cfg_.critRight ? ki.origBox.x1 : ki.origBox.x0;
            int64_t s = ptr_[k] >= 0 ? ptr_[k] : ix0 / sw_;
            bool nonEmptySeen = false;
            for (;; ++s) {
                if (dl_.expired()) return false;   // abandon the run (blf() returns nullopt)
                const int64_t sx0 = std::max(ix0, s * sw_), sx1 = std::min(ix1, (s + 1) * sw_);
                if (sx0 > ix1) { if (!nonEmptySeen) ptr_[k] = s; break; }
                if (best.ok && sx0 / kScale + critOff > best.val + kTieTol) break;   // cannot win any more
                if (sx0 > sx1) { if (!nonEmptySeen) ptr_[k] = s + 1; continue; }
                const Paths64& reg = region(k, ki, s, sx0, sx1, iy0, iy1, st);
#ifdef D3_LOOKAHEAD
                if (dl_.expired()) return false;
#endif
                if (reg.empty()) { if (!nonEmptySeen) ptr_[k] = s + 1; continue; }
                if (!nonEmptySeen) { ptr_[k] = s; nonEmptySeen = true; }
                cand_.clear();
                for (const Path64& p : reg)
                    for (const Point64& q : p)
                        if (q.x >= sx0 && q.x <= sx1 && q.y >= iy0 && q.y <= iy1) cand_.push_back({q.x, q.y});
                std::sort(cand_.begin(), cand_.end());
                cand_.erase(std::unique(cand_.begin(), cand_.end()), cand_.end());
                bool found = false;
                for (const auto& c : cand_) {
#ifdef D3_LOOKAHEAD
                    if (dl_.expired()) return false;
#endif
                    if (!verify(ki, c.first, c.second)) { ++st.rejected; continue; }
                    const double val = c.first / kScale + critOff;
                    const double ylow = c.second / kScale + ki.origBox.y0;
                    const bool better = !best.ok || val < best.val - kTieTol ||
                                        (std::fabs(val - best.val) <= kTieTol && ylow < best.ylow - kTieTol);
                    if (better) best = {true, k, c.first, c.second, val, ylow};
                    found = true;
                    break;
                }
                if (found) break;
            }
        }
        if (!best.ok) return false;
#ifdef D3_LOOKAHEAD
        if (dl_.expired()) return false;
        if (capture_) {
            *capture_ = {best.kind, best.px, best.py, best.val, best.ylow};
            return true;
        }
#endif
        const KindInfo& ki = kinds_[best.kind];
        const geom::Vec2 p{best.px / kScale, best.py / kScale};
        commit(&ki, best.kind, best.px, best.py, p);
        out.push_back({type, ki.theta, p, 0});
        length_ = std::fmax(length_, p.x + ki.origBox.x1);
        ++st.placements;
        return true;
    }

    double length() const { return length_; }
    void noteLength(double l) { length_ = std::fmax(length_, l); }

private:
    void commit(const KindInfo* ki, int kind, int64_t px, int64_t py, geom::Vec2 p) {
        Part part{ki, kind, px, py, translatedShape(ki->col, p)};
        const int id = static_cast<int>(parts_.size());
        const geom::AABB nb{(ki->nfpBox.x0 + px) / kScale - 1e-3, (ki->nfpBox.y0 + py) / kScale - 1e-3,
                            (ki->nfpBox.x1 + px) / kScale + 1e-3, (ki->nfpBox.y1 + py) / kScale + 1e-3};
        parts_.push_back(std::move(part));
        grid_.insert(id, nb);
    }

    const Nfp& nfpOf(const Part& j, int moving) {
        if (j.kind >= 0) return cache_.nfp(j.kind, moving);
        const auto key = std::make_pair(j.kind, moving);
        auto it = extraNfp_.find(key);
        if (it == extraNfp_.end()) it = extraNfp_.emplace(key, computeNfp(j.ki->nfp, kinds_[moving].nfp)).first;
        return it->second;
    }

    // Free region of kind k in strip s: (rect [sx0,sx1] x [iy0,iy1]) minus the union of
    // NFP(part j, k) + p_j. Cached per (kind, strip) and updated incrementally: free space only
    // shrinks, so later calls subtract only the NFPs of parts committed since the last call.
    const Paths64& region(int k, const KindInfo& ki, int64_t s, int64_t sx0, int64_t sx1, int64_t iy0, int64_t iy1,
                          BlfStats& st) {
        std::vector<StripRegion>& ent = rc_[k];
        // strips left of the pointer are known empty: drop their entries
        ent.erase(std::remove_if(ent.begin(), ent.end(), [&](const StripRegion& e) { return e.strip < ptr_[k]; }),
                  ent.end());
        StripRegion* e = nullptr;
        bool scratch = false;
        for (StripRegion& x : ent)
            if (x.strip == s) { e = &x; break; }
        clips_.clear();
        if (!e) {
            ent.push_back(StripRegion{s, {}, 0});
            e = &ent.back();
            const IBox& b = ki.nfpBox;
            const geom::AABB q{(sx0 + b.x0) / kScale - 2e-3, (iy0 + b.y0) / kScale - 2e-3,
                               (sx1 + b.x1) / kScale + 2e-3, (iy1 + b.y1) / kScale + 2e-3};
            grid_.query(q, near_);
            std::sort(near_.begin(), near_.end());   // deterministic clip order
            for (int id : near_) addClips(id, k, sx0, sx1, iy0, iy1);
            e->region = {Path64{Point64(sx0, iy0), Point64(sx1, iy0), Point64(sx1, iy1), Point64(sx0, iy1)}};
            scratch = true;
        } else {
            // only NFPs that meet the current region's bounding box can change it
            const IBox rb = boxOfPaths(e->region);
            if (rb.x0 <= rb.x1)
                for (int id = e->done; id < static_cast<int>(parts_.size()); ++id) addClips(id, k, rb.x0, rb.x1, rb.y0, rb.y1);
        }
        e->done = static_cast<int>(parts_.size());
#ifdef D3_LOOKAHEAD
        // A cancelled constructor is discarded in full. Never resume a partial region.
        if (dl_.expired()) return e->region;
#endif
        if (clips_.empty() || e->region.empty()) return e->region;
        ++st.regions;
        const auto tc = std::chrono::steady_clock::now();
        if (scratch) {
            // Cut the clip loops to the strip rectangle (plus a margin) first: RectClip is linear
            // and keeps each loop's orientation (holes stay negative), so the NonZero winding
            // inside the rectangle is unchanged and the Difference sees far fewer edges.
            const Clipper2Lib::Rect64 r(sx0 - 16, iy0 - 16, sx1 + 16, iy1 + 16);
            clips_ = Clipper2Lib::RectClip(r, clips_);
        }
        Clipper2Lib::Clipper64 c;
        c.AddSubject(e->region);
        c.AddClip(clips_);
        Paths64 sol;
        c.Execute(Clipper2Lib::ClipType::Difference, Clipper2Lib::FillRule::NonZero, sol);
        e->region = std::move(sol);
        const double dt = std::chrono::duration<double>(std::chrono::steady_clock::now() - tc).count();
        st.clipSeconds += dt;
        if (scratch) { st.scratchSeconds += dt; ++st.scratchRegions; }
        size_t nv = 0;
        for (const Path64& p : e->region) nv += p.size();
        st.regionVertices += static_cast<long long>(nv);
        for (const Path64& p : clips_) st.clipVertices += static_cast<long long>(p.size());
        return e->region;
    }

    void addClips(int id, int k, int64_t sx0, int64_t sx1, int64_t iy0, int64_t iy1) {
#ifdef D3_LOOKAHEAD
        if (dl_.expired()) return;
#endif
        const Part& j = parts_[id];
        const Nfp& f = nfpOf(j, k);
        if (f.box.x0 + j.px > sx1 || f.box.x1 + j.px < sx0 || f.box.y0 + j.py > iy1 || f.box.y1 + j.py < iy0) return;
        for (const Path64& loop : f.loops) {
            Path64 t(loop.size());
            for (size_t i = 0; i < loop.size(); ++i) t[i] = Point64(loop[i].x + j.px, loop[i].y + j.py);
            clips_.push_back(std::move(t));
        }
    }

    // Direct colShape test against grid neighbours (safety net against Clipper artefacts).
    bool verify(const KindInfo& ki, int64_t px, int64_t py) {
        const collide::Shape s = translatedShape(ki.col, {px / kScale, py / kScale});
        grid_.query(s.box, near_);
        for (int id : near_)
            if (collide::collide(parts_[id].col, s)) return false;
        return true;
    }

    const io::Problem& pr_;
    NfpCache& cache_;
    const Kinds& kinds_;
    BlfConfig cfg_;
    Deadline dl_;
    double x0_, Lmax_;
    int64_t sw_;
    collide::Grid grid_;
    std::vector<int64_t> ptr_;
    struct StripRegion {
        int64_t strip;
        Paths64 region;   // current free region of the strip rectangle
        int done;         // parts_[0, done) already subtracted
    };
    std::vector<std::vector<StripRegion>> rc_;   // per kind
    std::vector<Part> parts_;
    std::vector<std::unique_ptr<KindInfo>> extra_;
    std::map<std::pair<int, int>, Nfp> extraNfp_;
    std::vector<int> near_;
    Paths64 clips_;
    std::vector<std::pair<int64_t, int64_t>> cand_;
    double length_ = 0.0;
#ifdef D3_LOOKAHEAD
    l0::Pick* capture_ = nullptr;
    int onlyKind_ = -1;

    // Only global KindInfo pointers can be shared. Grid and all nested containers
    // have value semantics. Transient query buffers start empty.
    Blf(const Blf& b)
        : pr_(b.pr_), cache_(b.cache_), kinds_(b.kinds_), cfg_(b.cfg_), dl_(b.dl_), x0_(b.x0_),
          Lmax_(b.Lmax_), sw_(b.sw_), grid_(b.grid_), ptr_(b.ptr_), rc_(b.rc_),
          parts_(b.parts_), length_(b.length_) {
        if (!b.extra_.empty() || !b.extraNfp_.empty() || b.capture_)
            throw std::logic_error("unsupported scratch prefix");
    }

    // Exact local cyclic vertex match under a signed axis permutation.
    // Uncertain symmetries are kept. A common bounding box is insufficient.
    bool sameShape(const l0::Pick& a, const l0::Pick& b) const {
        if (a.kind == b.kind) return true;
        const auto& ka = kinds_[a.kind];
        const auto& kb = kinds_[b.kind];
        if (ka.type != kb.type) return false;
        const auto& t = pr_.types[ka.type];
        if (t.isCircle) return true;
        const double quarter = std::acos(-1.0) / 2;
        const int turns = static_cast<int>(std::lround((kb.theta - ka.theta) / quarter));
        if (kb.theta - ka.theta != turns * quarter) return false;
        auto turn = [turns](geom::Vec2 v) {
            for (int i = 0; i < (turns + 4) % 4; ++i) v = {-v.y, v.x};
            return v;
        };
        const auto& ring = t.orig;
        auto first = std::find(ring.begin(), ring.end(), turn(ring.front()));
        if (first == ring.end()) return false;
        size_t j = first - ring.begin();
        for (auto v : ring) {
            if (turn(v) != ring[j]) return false;
            j = (j + 1) % ring.size();
        }
        return true;
    }

    l0::Status scan(int type, int only, l0::Pick& pick, BlfStats& st) {
        std::vector<validate::Placement> unused;
        capture_ = &pick;
        onlyKind_ = only;
        const bool ok = place(type, unused, st);
        capture_ = nullptr;
        onlyKind_ = -1;
        if (dl_.expired()) return l0::Status::cancelled;
        return ok ? l0::Status::complete : l0::Status::exhausted;
    }

public:
    template<class Work>
    void scratch(const Layout& parent, l0::Copies& counts, Work work) const {
        const auto start = Deadline::Clock::now();
        Blf trial(*this);
        Layout layout = parent;
        ++counts.count;
        counts.seconds += std::chrono::duration<double>(Deadline::Clock::now() - start).count();
        // Measurable payload lower bound. Grid internals and allocation overhead excluded.
        counts.payloadBytes += parts_.size() * sizeof(Part) + parent.items.size() * sizeof(validate::Placement)
                             + ptr_.size() * sizeof(int64_t);
        for (const auto& p : parts_)
            counts.payloadBytes += p.col.ring.size() * sizeof(geom::Vec2) + p.col.poles.size() * sizeof(geom::Circle);
        for (const auto& row : rc_)
            for (const auto& e : row)
                for (const auto& path : e.region) counts.payloadBytes += path.size() * sizeof(Point64);
        work(trial, layout);
    }

    l0::Status choices(int type, const Layout& out, l0::Choices& picks, BlfStats& st, l0::Copies& copies) {
        // The normal pass alone advances the parent region cache. Each further
        // pass sees exactly one policy kind, so no incumbent can prune that kind.
        auto status = scan(type, -1, picks.greedy, st);
        if (status != l0::Status::complete) return status;
        scratch(out, copies, [&](Blf& search, Layout&) {
            for (int k : kinds_.policyKinds(type, cfg_.policy)) {
                if (dl_.expired()) return;
                if (k == picks.greedy.kind) continue;
                ++picks.orientations;
                l0::Pick p;
                if (search.scan(type, k, p, st) != l0::Status::complete) continue;
                const auto dx = std::abs(p.x - picks.greedy.x), dy = std::abs(p.y - picks.greedy.y);
                if (dx <= 1 && dy <= 1 && sameShape(picks.greedy, p)) {
                    // Quarter-turn trig followed by ceil can shift a symmetric pose by one
                    // grid step. Suppress that redundant probe, never reuse its feasibility.
                    if (!dx && !dy) ++picks.equivalent;
                    else ++picks.adjacent;
                    continue;
                }
                auto& alt = picks.other;
                if (alt.kind < 0 || p.criterion < alt.criterion - kTieTol ||
                    (std::fabs(p.criterion - alt.criterion) <= kTieTol && p.bottom < alt.bottom - kTieTol))
                    alt = p;
            }
        });
        return dl_.expired() ? l0::Status::cancelled : l0::Status::complete;
    }

    void apply(const l0::Pick& pick, Layout& out, BlfStats& st) {
        const KindInfo& ki = kinds_[pick.kind];
        const geom::Vec2 p{pick.x / kScale, pick.y / kScale};
        commit(&ki, pick.kind, pick.x, pick.y, p);
        out.items.push_back({ki.type, ki.theta, p, 0});
        noteLength(p.x + ki.origBox.x1);
        ++st.placements;
    }

    bool separateFrom(const Blf& parent) const {
        if (parts_.size() <= parent.parts_.size() || !grid_.contains(static_cast<int>(parent.parts_.size())) ||
            parent.grid_.contains(static_cast<int>(parent.parts_.size())) || ptr_.data() == parent.ptr_.data())
            return false;
        for (size_t i = 0; i < rc_.size(); ++i)
            if (!rc_[i].empty() && rc_[i].data() == parent.rc_[i].data()) return false;
        return true;
    }
#endif
};

}  // namespace
#ifdef D3_LOOKAHEAD
namespace l0 {
namespace {
struct Probe {
    Status status = Status::error;
    double pair = std::numeric_limits<double>::infinity();
    validate::Placement next;
};

Probe probe(const Blf& b, const Layout& out, const Pick& pick, int nextType,
            const io::Problem& pr, Deadline dl, Result& result, Hook hook) {
    auto& s = result.stats;
    if (s.attempts >= maxProbes) throw std::logic_error("probe limit");
    ++s.attempts;
    Probe p;
    try {
        b.scratch(out, s.copies, [&](Blf& trial, Layout& copy) {
            if (dl.expired()) return;
            trial.apply(pick, copy, result.work);
            if (hook) hook(Phase::trial, s.attempts);
            if (dl.expired()) return;
            if (!trial.place(nextType, copy.items, result.work)) {
                p.status = Status::exhausted;
                return;
            }
            p.next = copy.items.back();
            p.pair = usedLength(pr, {copy.items[out.items.size()], p.next});
            if (!std::isfinite(p.pair)) throw std::runtime_error("nonfinite extent");
            p.status = Status::complete;
        });
    } catch (...) {
        ++s.errors;
        throw;
    }
    if (dl.expired()) { p.status = Status::cancelled; ++s.cancelled; }
    else if (p.status == Status::complete) ++s.successful;
    else if (p.status == Status::exhausted) ++s.failed;
    else throw std::logic_error("unfinished trial");
    return p;
}

Status build(const io::Problem& pr, NfpCache& cache, int sets, BlfConfig cfg, Deadline dl,
             Result& result, Hook hook) {
    if (sets <= 0 || cfg.policy < 0 || cfg.policy >= 4) throw std::invalid_argument("invalid L0 configuration");
    if (dl.expired()) return Status::cancelled;
    const auto order = itemOrder(pr, sets, cfg);
    Blf b(pr, cache, cfg, 0, dl);
    Layout out;
    auto& s = result.stats;
    auto& st = result.work;
    for (size_t i = 0; i < order.size(); ++i) {
        if (dl.expired()) return Status::cancelled;
        if (i + 1 == order.size() || order[i] == order[i+1] || s.transitions == maxTransitions) {
            if (!b.place(order[i], out.items, st)) return dl.expired() ? Status::cancelled : Status::exhausted;
            continue;
        }
        ++s.transitions;
        Choices c;
        const auto state = b.choices(order[i], out, c, st, s.copies);
        s.orientations += c.orientations;
        s.equivalent += c.equivalent;
        s.adjacent += c.adjacent;
        if (state != Status::complete) return state;
        if (c.other.kind < 0) {
            if (dl.expired()) return Status::cancelled;
            b.apply(c.greedy, out, st);
            continue;
        }
        ++s.alternatives;
        const int next = order[i+1];
        const Probe g = probe(b, out, c.greedy, next, pr, dl, result, hook);
        if (g.status == Status::cancelled || dl.expired()) return Status::cancelled;
        const Probe a = probe(b, out, c.other, next, pr, dl, result, hook);
        if (a.status == Status::cancelled || dl.expired()) return Status::cancelled;
        if (g.status == Status::exhausted && a.status == Status::exhausted) return Status::exhausted;
        const double prefix = b.length();
        const double greedy = std::max(prefix, g.pair), alt = std::max(prefix, a.pair);
        const bool change = greedy - alt > kTieTol;
        if (g.status == Status::complete && a.status == Status::complete) {
            ++s.comparable;
            if (change) ++s.strict;
            if (std::fabs(greedy - alt) <= kTieTol) {
                ++s.ties;
                if (std::fabs(g.pair - a.pair) > kTieTol) ++s.plateaus;
            }
        } else if (change) ++s.rescued;

        if (hook) hook(Phase::beforeCommit, s.attempts);
        if (dl.expired()) return Status::cancelled;
        b.apply(change ? c.other : c.greedy, out, st);
        // The next occurrence is consumed here, without recursively branching on it.
        if (hook) hook(Phase::replay, s.attempts);
        if (dl.expired()) return Status::cancelled;
        const bool ok = b.place(next, out.items, st);
        if (dl.expired()) return Status::cancelled;
        const auto& predicted = (change ? a : g).next;
        const auto& actual = out.items.back();
        if (!ok || predicted.type != actual.type || predicted.p != actual.p || predicted.theta != actual.theta)
            throw std::logic_error("successor replay mismatch");
        ++s.replayed;
        ++s.decisions;
        if (change) ++s.accepted;
        if (i + 2 < order.size() && next != order[i+2]) ++s.skipped;
        ++i;
    }
    if (out.items.size() != order.size()) throw std::logic_error("lost occurrence");
    out.length = b.length();
    assignSets(pr, out.items);
    if (dl.expired()) return Status::cancelled;
    result.layout = std::move(out);
    return Status::complete;
}
}  // namespace

Result construct(const io::Problem& pr, NfpCache& cache, int sets, BlfConfig cfg, Deadline dl, Hook hook) {
    const auto start = Deadline::Clock::now();
    Result r;
    try {
        r.status = build(pr, cache, sets, cfg, dl, r, hook);
        if (dl.expired()) { r.status = Status::cancelled; r.layout = {}; }
    } catch (const std::exception& ex) { r.error = ex.what(); }
    catch (...) { r.error = "unknown construction error"; }
    r.work.seconds = std::chrono::duration<double>(Deadline::Clock::now() - start).count();
    return r;
}

Audit audit(const io::Problem& pr, NfpCache& cache, int sets, BlfConfig cfg, size_t index,
            Deadline dl, bool injectUnsupported, std::atomic<bool>* cancelAfterCopy) {
    Blf b(pr, cache, cfg, 0, dl);
    BlfStats st;
    Audit a;
    if (injectUnsupported) {
        b.addFixed({0, 0.123456789, {50, 50}, 0});
        b.scratch(a.resumed, a.copies, [](Blf&, Layout&) {});
        throw std::runtime_error("unsupported state was accepted");
    }
    const auto order = itemOrder(pr, sets, cfg);
    if (index >= order.size()) throw std::invalid_argument("invalid audit position");
    for (size_t i = 0; i < order.size(); ++i) {
        if (i == index) {
            a.status = b.choices(order[i], a.resumed, a.choices, st, a.copies);
            if (a.status != Status::complete) return a;
            b.scratch(a.resumed, a.copies, [&](Blf& trial, Layout& copy) {
                if (cancelAfterCopy) *cancelAfterCopy = true;
                if (dl.expired()) return;
                trial.apply(a.choices.other.kind < 0 ? a.choices.greedy : a.choices.other, copy, st);
                for (size_t j = i + 1; j < order.size() && j <= i + 3; ++j)
                    if (!trial.place(order[j], copy.items, st)) break;
                a.isolated = trial.separateFrom(b) && copy.items.size() > a.resumed.items.size();
            });
            if (dl.expired()) { a.status = Status::cancelled; return a; }
            b.apply(a.choices.greedy, a.resumed, st);
        } else if (!b.place(order[i], a.resumed.items, st)) {
            a.status = dl.expired() ? Status::cancelled : Status::exhausted;
            return a;
        }
    }
    a.resumed.length = b.length();
    assignSets(pr, a.resumed.items);
    a.status = dl.expired() ? Status::cancelled : Status::complete;
    return a;
}
}  // namespace l0
#elif defined(D3_MOTIF)
namespace motif {
collide::Shape proxy(const KindInfo& k, geom::Vec2 p) { return translatedShape(k.col, p); }
namespace {
// A check is bound to an exact integer pose in an immutable selection made
// by discover() on this call. Never accept a caller-supplied fixed prefix.
void insertContact(Blf& engine, const Kinds& kinds, int policy, const Selection& s,
                   const Sequence& order, Layout& out, BlfStats& stats, Metrics& m) {
    if (!s.checks.accepted() || out.items.size() != 1 || m.commits != 0 ||
        !(order.at(1) == s.b.token) || !(order.at(2) == s.r.token) ||
        !(gridPose(kinds, policy, order[0], out.items[0]) == s.a)) throw Status::error;
    const auto pl = world(kinds, policy, s.b);
    if (!(gridPose(kinds, policy, order[1], pl) == s.b)) throw Status::error;
    engine.addFixed(pl);
    out.items.push_back(pl);
    engine.noteLength(pl.p.x + kinds[s.b.kind].origBox.x1);
    ++stats.placements;
    ++m.commits;
}

Certified build(const io::Problem& pr, NfpCache& cache, int n, BlfConfig cfg, Run run, Result& result) {
    run.poll(Stage::start);
    auto& order = result.sequence;
    order = tokens(pr, n, cfg);
    auto engine = std::make_unique<Blf>(pr, cache, cfg, 0, run.deadline);
    Certified candidate;
    auto& out = candidate.layout;
    auto& stats = result.stats;
    auto ordinary = [&](Token token) {
        run.poll(Stage::place);
        const bool ok = engine->place(token.type, out.items, stats);
        run.poll(Stage::placed);
        if (!ok) throw Status::exhausted;
    };

    if (run.mode != Mode::ordinary && order.size() >= 2) {
        const auto& kinds = cache.kinds();
        ordinary(order[0]);
        ordinary(order[1]);  // tentative R. Promote it in place only on completed fallback.
        const Pose a = gridPose(kinds, cfg.policy, order[0], out.items[0]);
        const Pose r = gridPose(kinds, cfg.policy, order[1], out.items[1]);
        result.discovery = Discovery::searching;
        result.selected = discover(pr, cache, n, cfg, order, a, r, result.metrics, run);
        result.discovery = result.selected ? Discovery::selected : Discovery::none;
        if (result.selected) {
            const auto& s = *result.selected;
            if (s.index < 3 || !(order.at(s.index) == s.b.token)) throw Status::error;
            std::rotate(order.begin()+1, order.begin()+s.index, order.begin()+s.index+1);
            run.poll(Stage::replay);
            engine.reset();
            out = {};
            result.preview = stats;
            stats = {};
            engine = std::make_unique<Blf>(pr, cache, cfg, 0, run.deadline);
            ordinary(order[0]);
            if (!(gridPose(kinds, cfg.policy, order[0], out.items[0]) == a)) throw Status::error;
            run.poll(Stage::insert);
            if (run.mode == Mode::orderOnly) ordinary(order[1]);
            else insertContact(*engine, kinds, cfg.policy, s, order, out, stats, result.metrics);
            run.poll(Stage::inserted);
            ordinary(order[2]);
            result.reproduced = gridPose(kinds, cfg.policy, order[2], out.items[2]) == r;
        }
    }
    run.poll(Stage::residual);
    // The output size is the committed prefix. The next token is tentative
    // only inside a placement. A failed attempt discards the entire engine.
    while (out.items.size() < order.size()) ordinary(order[out.items.size()]);
    out.length = engine->length();
    if (!permutation(pr, n, order) || out.items.size() != order.size() ||
        stats.placements != static_cast<long long>(order.size()))
        throw Status::error;
    for (size_t i = 0; i < order.size(); ++i)
        if (out.items[i].type != order[i].type) throw Status::error;
    assignSets(pr, out.items);
    run.poll(Stage::certify);
    certify(pr, n, candidate, run);
    run.poll(Stage::finish);
    return candidate;
}
}  // namespace

Result construct(const io::Problem& pr, NfpCache& cache, int n, BlfConfig cfg, Run run) {
    Result result;
    const auto start = Deadline::Clock::now();
    try {
        result.saved = build(pr, cache, n, cfg, run, result);
        result.status = Status::complete;
    } catch (Status failure) {
        result.status = failure;
    } catch (...) {
        result.status = Status::error;
    }
    result.stats.seconds = std::chrono::duration<double>(Deadline::Clock::now() - start).count();
    return result;
}
}  // namespace motif
#else

double usedLength(const io::Problem& pr, const std::vector<validate::Placement>& items) {
    double l = 0.0;
    for (const auto& it : items) {
        const io::PieceType& T = pr.types[it.type];
        double mx;
        if (T.isCircle) {
            mx = T.radius;
        } else {
            const double c = std::cos(it.theta), s = std::sin(it.theta);
            mx = -1e300;
            for (const geom::Vec2& v : T.orig) mx = std::fmax(mx, c * v.x - s * v.y);
        }
        l = std::fmax(l, it.p.x + mx);
    }
    return l;
}

void assignSets(const io::Problem& pr, std::vector<validate::Placement>& items) {
    std::vector<std::vector<int>> byType(pr.types.size());
    for (size_t i = 0; i < items.size(); ++i) byType[items[i].type].push_back(static_cast<int>(i));
    for (size_t t = 0; t < byType.size(); ++t) {
        auto& v = byType[t];
        std::sort(v.begin(), v.end(), [&](int a, int b) {
            if (items[a].p.x != items[b].p.x) return items[a].p.x < items[b].p.x;
            if (items[a].p.y != items[b].p.y) return items[a].p.y < items[b].p.y;
            return a < b;
        });
        const int q = std::max(1, pr.types[t].quantity);
        for (size_t k = 0; k < v.size(); ++k) items[v[k]].setId = static_cast<int>(k) / q + 1;
    }
}

std::vector<int> itemOrder(const io::Problem& pr, int N, const BlfConfig& cfg) {
    const int nt = static_cast<int>(pr.types.size());
    std::vector<double> key(nt);
    for (int t = 0; t < nt; ++t) key[t] = cfg.order == kOrderLength ? mbrLength(pr.types[t]) : pr.types[t].area;
    std::vector<int> tidx(nt);
    std::iota(tidx.begin(), tidx.end(), 0);
    std::stable_sort(tidx.begin(), tidx.end(), [&](int a, int b) { return key[a] > key[b]; });
    std::vector<int> items;
    for (int t : tidx)
        for (long long k = 0; k < static_cast<long long>(pr.types[t].quantity) * N; ++k) items.push_back(t);
    if (cfg.seed) {
        uint64_t s = cfg.seed;
        for (size_t i = 0; i + 1 < items.size(); ++i)
            if (uniform01(s) < 0.15 && items[i] != items[i + 1]) std::swap(items[i], items[i + 1]);
    }
    return items;
}

std::optional<Layout> blf(const io::Problem& pr, NfpCache& cache, int N, const BlfConfig& cfg, const Layout* fixed,
                          double x0, Deadline dl, BlfStats* stats) {
    const auto t0 = std::chrono::steady_clock::now();
    BlfStats st;
    Blf b(pr, cache, cfg, x0, dl);
    Layout out;
    if (fixed) {
        for (const auto& pl : fixed->items) b.addFixed(pl);
        out.items = fixed->items;
        b.noteLength(usedLength(pr, fixed->items));
    }
    bool ok = true;
    for (int t : itemOrder(pr, N, cfg)) {
        if (dl.expired() || !b.place(t, out.items, st)) { ok = false; break; }
    }
    st.seconds = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
    if (stats) stats->add(st);
    if (!ok) return std::nullopt;
    out.length = b.length();
    assignSets(pr, out.items);
    return out;
}
#endif

}  // namespace place
