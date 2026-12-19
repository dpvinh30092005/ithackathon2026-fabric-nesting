#include "place/portfolio.hpp"

#include <algorithm>
#include <atomic>
#include <chrono>
#include <cmath>
#include <exception>
#include <limits>
#include <optional>
#include <thread>

#include "geom/polygon.hpp"

namespace place {

namespace {

uint64_t mix64(uint64_t z) {
    z += 0x9E3779B97F4A7C15ULL;
    z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
    z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL;
    return z ^ (z >> 31);
}

}  // namespace

VariantResult searchN(const io::Problem& pr, NfpCache& cache, const BlfConfig& cfg, Deadline dl, BlfStats* stats) {
    VariantResult r;
    const long long ubg = pr.ubGap;
    if (ubg < 1) return r;
    const int top = static_cast<int>(std::min<long long>(ubg, 1000000));
    const auto start = pr.targetHint > 0 ? std::min<long long>(top, pr.targetHint) : top;
    int N = static_cast<int>(std::llround(kStartFrac * static_cast<double>(start)));
    N = std::max(1, std::min(N, top));
    std::map<int, double> len;   // N -> used length (+inf: did not fit in the 3L strip)
    while (true) {
        const int cap = r.n > 0 ? kMaxRuns : kMaxRunsNoFeasible;
        if (r.runs >= cap) break;
        if (dl.expired()) { r.cut = true; break; }
        std::optional<Layout> lay = blf(pr, cache, N, cfg, nullptr, 0.0, dl, stats);
        if (!lay && dl.expired()) { r.cut = true; break; }
        ++r.runs;
        const double ell = lay ? lay->length : std::numeric_limits<double>::infinity();
        len[N] = ell;
        if (lay) r.strips.emplace(N, *lay);
        // Clip before integer conversion, including a tiny positive used length.
        const auto proportional = [&] {
            const double x = ell > 0 ? N * pr.L / ell : static_cast<double>(top);
            if (!(x >= 1)) return 1;
            return x >= top ? top : static_cast<int>(x);
        };
        int next;
        if (ell <= pr.L) {
            if (N > r.n) { r.n = N; r.feasible = *lay; }
            if (N >= top || len.count(N + 1)) break;
            next = std::max(N + 1, proportional());
            next = std::min(next, top);
            if (len.count(next)) next = N + 1;
        } else {
            if (N <= 1 || len.count(N - 1)) break;
            next = std::isfinite(ell) ? std::min(N - 1, proportional()) : N - 1;
            next = std::max(next, 1);
            if (len.count(next)) next = N - 1;
        }
        N = next;
    }
    return r;
}

BlfConfig variantConfig(int k, uint64_t seed) {
    using P = geom::AnglePolicy;
    const int In4 = static_cast<int>(P::In4), In2 = static_cast<int>(P::In2), Hull4 = static_cast<int>(P::Hull4),
              Mbr4 = static_cast<int>(P::Mbr4);
    static const BlfConfig base[8] = {
        {In4, kOrderArea, true, 0},   {In4, kOrderLength, true, 0}, {In2, kOrderArea, true, 0},
        {In4, kOrderArea, false, 0},  {In2, kOrderLength, true, 0}, {Hull4, kOrderArea, true, 0},
        {Mbr4, kOrderArea, true, 0},  {In4, kOrderArea, true, 0},
    };
    BlfConfig c = base[((k % 16) + 16) % 8];
    if (k % 16 == 7 || k % 16 >= 8 || k >= 16) {
        // k >= 16 (study prototype --variants, ALGO §14): perturbed copies of 0..7 with their own seed
        c.seed = mix64(seed * 0x100000001B3ULL + static_cast<uint64_t>(k >= 16 ? k : k % 16) + 1);
        if (c.seed == 0) c.seed = 1;
    }
    return c;
}

PortfolioResult runPortfolio(const io::Problem& pr, NfpCache& cache, int threads, uint64_t seed, Deadline dl,
                             int numVariants, const std::function<void(const Layout&, int)>& onLayout) {
    PortfolioResult out;
    out.variants.resize(static_cast<size_t>(std::max(0, numVariants)));
    const auto tStart = std::chrono::steady_clock::now();
    BlfStats floorStats;
    const int floorVariant = numVariants > kFloorVariant ? kFloorVariant : 0;   // a variant that exists
    // Work items 0 and 1 are the coarse floor and the floor (ALGO §14.14), items 2.. are variants 0..
    constexpr int kFloorItems = 2;
    std::atomic<int> next{0};
    auto runFloor = [&](bool coarse) {
        if (pr.ubGap < 1 || dl.expired()) return;
        Layout& lay = coarse ? out.coarse : out.floor;
        bool& feasible = coarse ? out.coarseFeasible : out.floorFeasible;
        try {
            const BlfConfig cfg = variantConfig(floorVariant, seed);
            if (coarse) {
                const io::Problem pc = io::coarseCopy(pr, io::kCoarseMaxVerts);
                const Kinds kc(pc);
                NfpCache cc(kc);
                BlfStats cs;   // not added to out.stats (another problem's NFPs)
                std::optional<Layout> f = blf(pc, cc, 1, cfg, nullptr, 0.0, dl, &cs);
                if (f) {
                    lay = std::move(*f);
                    feasible = lay.length <= pr.L;
                    if (feasible && onLayout) onLayout(lay, 1);
                }
                out.coarseSeconds = std::chrono::duration<double>(std::chrono::steady_clock::now() - tStart).count();
                bool heavy = false;   // some colShape is over the NFP vertex cap: exact NFPs are slow
                for (const io::PieceType& t : pr.types)
                    heavy = heavy || (!t.isCircle && static_cast<int>(t.col.ring.size()) > io::kNfpMaxVerts);
                if (feasible && heavy) {
                    out.coarseSearch = searchN(pc, cc, cfg, dl, &cs);
                    out.coarseSearchSeconds =
                        std::chrono::duration<double>(std::chrono::steady_clock::now() - tStart).count();
                    if (out.coarseSearch.n > 1 && onLayout) onLayout(out.coarseSearch.feasible, out.coarseSearch.n);
                }
            } else {
                std::optional<Layout> f = blf(pr, cache, 1, cfg, nullptr, 0.0, dl, &floorStats);
                if (f) {
                    lay = std::move(*f);
                    feasible = lay.length <= pr.L;
                    if (feasible && onLayout) onLayout(lay, 1);
                }
                out.floorSeconds = std::chrono::duration<double>(std::chrono::steady_clock::now() - tStart).count();
            }
        } catch (const std::exception&) {
            feasible = false;   // the variants still run; nothing to keep
        }
    };
    auto worker = [&]() {
        while (true) {
            const int item = next.fetch_add(1);
            if (item < kFloorItems) { runFloor(item == 0); continue; }
            const int v = item - kFloorItems;
            if (v >= numVariants) return;
            VariantOutcome& o = out.variants[v];
            o.variant = v;
            o.cfg = variantConfig(v, seed);
            if (dl.expired()) continue;
            o.ran = true;
            const auto t0 = std::chrono::steady_clock::now();
            try {
                o.res = searchN(pr, cache, o.cfg, dl, &o.stats);
            } catch (const std::exception& e) {
                o.error = e.what();
                o.res = VariantResult{};
            } catch (...) {
                o.error = "unknown exception";
                o.res = VariantResult{};
            }
            o.seconds = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
        }
    };
    const int T = std::max(1, std::min(threads, numVariants));
    if (T == 1) {
        worker();
    } else {
        std::vector<std::thread> pool;
        for (int i = 0; i < T; ++i) pool.emplace_back(worker);
        for (auto& th : pool) th.join();
    }
    out.stats.add(floorStats);
    for (const VariantOutcome& o : out.variants) {
        out.stats.add(o.stats);
        if (o.res.n <= 0) continue;
        const bool better = o.res.n > out.n ||
                            (o.res.n == out.n && o.res.feasible.length < out.best.length);
        if (better) {
            out.n = o.res.n;
            out.bestVariant = o.variant;
            out.best = o.res.feasible;
        }
    }
    if (out.n == 0 && (out.floorFeasible || out.coarseFeasible) && numVariants > 0) {
        // no variant finished a feasible N: keep a floor
        out.n = 1;
        out.bestVariant = floorVariant;
        out.best = out.floorFeasible ? out.floor : out.coarse;
    }
    if (out.coarseSearch.n > out.n && numVariants > 0) {   // the coarse N-search got further
        out.n = out.coarseSearch.n;
        out.bestVariant = floorVariant;
        out.best = out.coarseSearch.feasible;
    }
    return out;
}

}  // namespace place
