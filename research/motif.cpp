#include "motif.hpp"
#include "io/layout.hpp"
#include <algorithm>
#include <climits>
#include <cmath>
#include <set>
#include <tuple>

namespace place::motif {
namespace {
// End offsets in type order. BLF, grid and validator index parts with int.
std::vector<int> demand(const io::Problem& p, int n) {
    if (n <= 0 || p.types.empty() || p.types.size() > 30 ||
        !(p.L > 0 && p.W > 0 && p.L < 1e9 && p.W < 1e9)) throw Status::error;
    std::vector<int> offsets{0};
    for (const auto& t : p.types) {
        if (t.quantity <= 0 || t.quantity > (INT_MAX - offsets.back()) / n ||
            !(t.area > 0 && std::isfinite(t.area)) || t.col.ring.empty() || t.nfpShape.empty())
            throw Status::error;
        if (t.isCircle) {
            if (!(t.radius > 0 && t.radius < 1e9)) throw Status::error;
        } else {
            if (t.P.size() < 3 || t.P.size() > 256 || t.P.size() != t.orig.size()) throw Status::error;
            for (auto v : t.P)
                if (!(std::abs(v.x) < 1e9 && std::abs(v.y) < 1e9)) throw Status::error;
            for (auto v : t.orig)
                if (!(std::abs(v.x) < 2e9 && std::abs(v.y) < 2e9)) throw Status::error;
            if (!geom::isSimple(t.orig)) throw Status::error;
        }
        offsets.push_back(offsets.back() + n * t.quantity);
    }
    const size_t total = offsets.back();
    if (total > Sequence().max_size() || total > std::vector<validate::Placement>().max_size() ||
        total > std::vector<int>().max_size() || total > std::vector<bool>().max_size())
        throw Status::error;
    return offsets;
}
}  // namespace

Sequence tokens(const io::Problem& p, int n, BlfConfig cfg) {
    const auto offsets = demand(p, n);
    if (cfg.policy < 0 || cfg.policy >= 4 || (cfg.order != kOrderArea && cfg.order != kOrderLength))
        throw Status::error;
    std::vector<int> next(p.types.size());
    Sequence order;
    order.reserve(offsets.back());
    for (int t : itemOrder(p, n, cfg)) order.push_back({t, next.at(t)++});
    if (!permutation(p, n, order)) throw Status::error;
#ifdef D3_MOTIF_BENCH
    bench::initial(p, cfg, order);
#endif
    return order;
}

bool permutation(const io::Problem& p, int n, const Sequence& order) {
    const auto offsets = demand(p, n);
    if (order.size() != static_cast<size_t>(offsets.back())) return false;
    std::vector<bool> seen(order.size());
    std::vector<int> counts(p.types.size());
    for (auto [t, k] : order) {
        if (t < 0 || size_t(t) >= counts.size() || k < 0 || k >= offsets[t+1] - offsets[t])
            return false;
        const int id = offsets[t] + k;
        if (seen[id]) return false;
        seen[id] = true;
        ++counts[t];
    }
    for (size_t t = 0; t < counts.size(); ++t)
        if (counts[t] != offsets[t+1] - offsets[t]) return false;
    return true;
}

void certify(const io::Problem& p, int n, Certified& c, Run run) {
    // The validator needs the actual strip domain. No construction uses this copy.
    auto strip = p;
    strip.L = c.layout.length;
    const auto& items = c.layout.items;
    if (!(strip.L > 0 && strip.L <= kStripFactor * p.L) ||
        std::abs(strip.L - usedLength(p, items)) > validate::kBoundsTol)
        throw Status::certification;
    auto valid = [&](const auto& v) {
        const auto report = validate::check(strip, v);
        return report.ok && report.sets == n;
    };
    if (!valid(items)) throw Status::certification;
    auto bytes = io::layoutJson(p, items);
    run.poll(Stage::serialized);
    const auto parsed = io::parseLayout(p, bytes);
    if (!parsed.errors.empty() || parsed.placements.size() != items.size() || !valid(parsed.placements))
        throw Status::certification;
    for (size_t i = 0; i < items.size(); ++i)
        if (parsed.placements[i].type != items[i].type || parsed.placements[i].setId != items[i].setId ||
            items[i].setId < 1 || items[i].setId > n) throw Status::certification;
    c.bytes = std::move(bytes);
}
namespace {
constexpr int64_t gridLimit = int64_t{1} << 50;
int64_t grid(double x) {
    if (!(std::abs(x * kScale) <= gridLimit)) throw Status::error;
    return std::llround(x * kScale);
}
int64_t translated(int64_t a, int64_t delta) {
    if (delta < -gridLimit || delta > gridLimit) throw Status::error;
    const int64_t v = a + delta;  // a is a checked gridPose
    if (v < -gridLimit || v > gridLimit) throw Status::error;
    return v;
}
using Box = geom::AABB;
Box box(const Kinds& ks, Pose p) {
    const auto& b = ks[p.kind].origBox;
    const auto x = p.x / kScale, y = p.y / kScale;
    return {x+b.x0, y+b.y0, x+b.x1, y+b.y1};
}
bool inside(const io::Problem& p, Box b) {
    return b.x0 >= 0 && b.y0 >= 0 && b.x1 <= kStripFactor*p.L && b.y1 <= p.W &&
           b.x1 > b.x0 && b.y1 > b.y0;
}
struct Score {
    double area;
    int overlap;
    int64_t height;
    size_t index, ordinal;
    Pose b;
    auto key() const { return std::make_tuple(-area, -overlap, height, index, ordinal, b.x, b.y); }
};
std::optional<Score> screen(const io::Problem& p, const Kinds& ks, Pose a, Pose b,
                            size_t index, size_t ordinal) {
    const auto x = box(ks, a), y = box(ks, b), local = ks[b.kind].origBox;
    if (!inside(p, y) || y.x1 > x.x1 ||
        b.x < std::ceil(-local.x0*kScale)+1 || b.y < std::ceil(-local.y0*kScale)+1 ||
        b.x > std::floor((kStripFactor*p.L-local.x1)*kScale)-1 ||
        b.y > std::floor((p.W-local.y1)*kScale)-1) return {};
    const auto z = geom::intersection(x, y);
    const double u = std::max(0., z.x1-z.x0)*std::max(0., z.y1-z.y0)/((y.x1-y.x0)*(y.y1-y.y0));
    if (!(u >= 0.25 && u <= 1)) return {};
    return Score{p.types[b.token.type].area, int(std::lround(u*1e6)),
                 grid(std::max(x.y1,y.y1)-std::min(x.y0,y.y0)), index, ordinal, b};
}

struct Shape {
    bool disk;
    geom::Ring vertices;
    geom::Circle circle;
    Box bounds;
    collide::Shape inflated;
};
Shape shape(const io::Problem& pr, const Kinds& ks, int policy, Pose pose) {
    const auto pl = world(ks, policy, pose);
    const auto& t = pr.types.at(pl.type);
    auto v = io::outputVertices(t, pl.theta, pl.p);
    for (auto q : v)
        if (!std::isfinite(q.x) || !std::isfinite(q.y)) throw Status::error;
    const auto c = v.at(0);
    const auto r = t.radius;
    const Box bb = t.isCircle ? Box{c.x-r, c.y-r, c.x+r, c.y+r} : geom::bounds(v);
    if (!t.isCircle && !(validate::fitRigid(t.P, v).dev <= validate::kRigidTol)) throw Status::error;
    return {t.isCircle, std::move(v), {c,r}, bb, proxy(ks[pose.kind], pl.p)};
}
bool clear(const Shape& a, const Shape& b) {
    double d;
    if (a.disk && b.disk) d = geom::circleCircleDistance(a.circle, b.circle);
    else if (a.disk) d = geom::circlePolygonDistance(a.circle, b.vertices);
    else if (b.disk) d = geom::circlePolygonDistance(b.circle, a.vertices);
    else d = geom::polygonDistance(a.vertices, b.vertices);
    return std::isfinite(d) && d >= validate::kGapReq;
}
}  // namespace

validate::Placement world(const Kinds& ks, int policy, Pose pose) {
    const auto [t, k] = pose.token;
    if (policy < 0 || policy >= 4 || pose.kind < 0 || pose.kind >= ks.count() || k < 0 ||
        ks[pose.kind].type != t || !std::isfinite(ks[pose.kind].theta)) throw Status::error;
    const auto& ids = ks.policyKinds(t, policy);
    if (std::find(ids.begin(), ids.end(), pose.kind) == ids.end() ||
        ks.find(t, ks[pose.kind].theta) != pose.kind) throw Status::error;
    const geom::Vec2 p{pose.x/kScale, pose.y/kScale};
    if (grid(p.x) != pose.x || grid(p.y) != pose.y) throw Status::error;
    return {t, ks[pose.kind].theta, p, 0};
}

Pose gridPose(const Kinds& ks, int policy, Token token, validate::Placement pl) {
    if (pl.type != token.type || !std::isfinite(pl.theta)) throw Status::error;
    // Resolve by exact registered angle, including for the replayed anchor.
    for (int id = 0; id < ks.count(); ++id) {
        if (ks[id].type != token.type || ks[id].theta != pl.theta) continue;
        Pose result{token, id, grid(pl.p.x), grid(pl.p.y)};
        if (world(ks, policy, result).p != pl.p) throw Status::error;
        return result;
    }
    throw Status::error;
}

Checks inspect(const io::Problem& p, const Kinds& ks, int policy, Pose a, Pose r, Pose b) {
    if (a.token == r.token || b.token.type == a.token.type || b.token.type == r.token.type)
        throw Status::error;
    const auto A = shape(p, ks, policy, a), R = shape(p, ks, policy, r), B = shape(p, ks, policy, b);
    Checks c;
    c.filter = screen(p, ks, a, b, 0, 0).has_value();
    c.anchorOriginal = inside(p, A.bounds) && inside(p, B.bounds) && clear(A,B);
    c.anchorProxy = !collide::collide(A.inflated, B.inflated);
    c.witnessOriginal = inside(p, R.bounds) && clear(A,R) && clear(R,B);
    c.witnessProxy = !collide::collide(A.inflated, R.inflated) && !collide::collide(R.inflated, B.inflated);
    return c;
}

namespace {
std::vector<size_t> shortlist(const io::Problem& p, BlfConfig cfg, const Sequence& seq, Metrics& m) {
    cfg.seed = 0;
    std::vector<int> rank(p.types.size(), -1);
    int next = 0;
    for (int t : itemOrder(p, 1, cfg))
        if (rank[t] < 0) rank[t] = next++;
    std::vector<size_t> eligible;
    for (size_t i = 3; i < seq.size(); ++i) {
        const auto [t, serial] = seq[i];
        if (serial == 0 && t != seq[1].type && rank[t] >= rank[seq[0].type]+2)
            eligible.push_back(i);
    }
    std::sort(eligible.begin(), eligible.end(), [&](size_t i, size_t j) {
        int u = seq[i].type, v = seq[j].type;
        if (p.types[u].area != p.types[v].area) return p.types[u].area > p.types[v].area;
        return u < v;
    });
#ifdef D3_MOTIF_BENCH
    bench::eligible(eligible);
#endif
    if (eligible.size() > 4) {
        const auto last = eligible.size()-1;
        m.omittedTypes = int(eligible.size()-4);
        eligible = {eligible[0], eligible[last/3], eligible[2*last/3], eligible[last]};
    }
    m.types = int(eligible.size());
#ifdef D3_MOTIF_BENCH
    bench::bounded(eligible);
#endif
    return eligible;
}

std::vector<Score> sample(const io::Problem& p, NfpCache& cache, Pose a, Pose b,
                          size_t index, size_t ordinal, Metrics& m, Run run) {
    run.poll(Stage::nfp);
    const auto misses = cache.computed();
    const auto seconds = cache.computeSeconds();
    ++m.requests;
    const auto& loops = cache.nfp(a.kind, b.kind).loops;
    m.misses += cache.computed()-misses;
    m.nfpSeconds += cache.computeSeconds()-seconds;
#ifdef D3_MOTIF_BENCH
    bench::request(a.kind, b.kind, cache.computed() != misses, loops.size());
#endif
    run.poll(Stage::sampled);
    std::vector<Score> best;
    std::set<std::pair<int64_t,int64_t>> seen;  // fixed tokens and kinds in this call
    sampleOffsets(loops, m, run, [&](const Point64& q) {
        b.x = translated(a.x, q.x);
        b.y = translated(a.y, q.y);
        if (!seen.emplace(b.x, b.y).second) { ++m.duplicates; return; }
        auto s = screen(p, cache.kinds(), a, b, index, ordinal);
        if (!s) { ++m.filtered; return; }
        auto at = std::lower_bound(best.begin(), best.end(), *s,
            [](const Score& x, const Score& y) { return x.key() < y.key(); });
        best.insert(at, *s);
        if (best.size() > 4) { best.pop_back(); ++m.trimmed; }
    });
    m.maxShortlist = std::max(m.maxShortlist, int(best.size()));
    return best;
}
struct Timer {
    double& total;
    Deadline::Clock::time_point start = Deadline::Clock::now();
    ~Timer() { total += std::chrono::duration<double>(Deadline::Clock::now()-start).count(); }
};
}  // namespace

std::optional<Selection> discover(const io::Problem& p, NfpCache& cache, int n, BlfConfig cfg,
                                  const Sequence& seq, Pose a, Pose r, Metrics& m, Run run) {
    Timer timer{m.discoverySeconds};
    run.poll(Stage::discovery);
    const auto& ks = cache.kinds();
    if (seq.size() < 2 || !(a.token == seq[0]) || !(r.token == seq[1]) ||
        !permutation(p, n, seq)) throw Status::error;
    world(ks, cfg.policy, a);
    world(ks, cfg.policy, r);
#ifdef D3_MOTIF_BENCH
    bench::prefix(a, r);
#endif
    std::optional<Score> winner;
    std::optional<Selection> selected;
    for (size_t index : shortlist(p, cfg, seq, m)) {
        std::vector<int> used;
        for (int kind : ks.policyKinds(seq[index].type, cfg.policy)) {
            if (used.size() == 4 || std::find(used.begin(), used.end(), kind) != used.end()) {
                ++m.omittedKinds;
                continue;
            }
            used.push_back(kind);
            for (auto& s : sample(p, cache, a, {seq[index], kind}, index, used.size()-1, m, run)) {
                run.poll(Stage::check);
                Timer geometry{m.geometrySeconds};
                ++m.verified;
                const Checks c = inspect(p, ks, cfg.policy, a, r, s.b);
#ifdef D3_MOTIF_BENCH
                bench::checked(s.b, c);
#endif
                if (!c.accepted()) {
                    ++m.rejected;
                    if (c.filter && c.anchorOriginal && c.anchorProxy && !c.witnessOriginal) {
                        ++m.witnessBlocked;
                        if (!m.firstBlocked) m.firstBlocked = s.b;
                    }
                    continue;
                }
                if (!winner || s.key() < winner->key()) {
                    winner = s;
                    selected = Selection{a, r, s.b, index, c};
                }
            }
        }
    }
    run.poll(Stage::discovery);
    return selected;
}
#ifdef D3_MOTIF_BENCH
std::vector<size_t> bench::pool(const io::Problem& p, BlfConfig cfg, const Sequence& seq, Metrics& m) {
    return shortlist(p, cfg, seq, m);
}
#endif
}  // namespace place::motif
