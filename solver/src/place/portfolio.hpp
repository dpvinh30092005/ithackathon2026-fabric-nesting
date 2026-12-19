// Phase 1: N-search per BLF variant and the variant portfolio over threads (docs/ALGO.md §4).
#pragma once

#include <cstdint>
#include <functional>
#include <map>
#include <string>
#include <vector>

#include "io/problem.hpp"
#include "place/blf.hpp"
#include "place/deadline.hpp"
#include "place/nfp.hpp"

namespace place {

constexpr int kNumVariants = 16;
constexpr int kMaxRuns = 5;          // BLF runs per variant once a feasible N is known
constexpr int kMaxRunsNoFeasible = 12;
constexpr double kStartFrac = 0.79;  // N-search start fraction of the heuristic scale
// ALGO §14.14: the floor (one set) uses variant 2's config (in2, area, right): in2's two angles per
// type are a subset of in4's, so it needs ~1/4 of in4's NFPs and every NFP it builds is reused.
constexpr int kFloorVariant = 2;

struct VariantResult {
    int n = 0;                          // largest N whose BLF length <= L (0: none found)
    Layout feasible;                    // layout for n (set ids assigned)
    std::map<int, Layout> strips;       // every BLF layout built, by N (phase 2 starts: N > n)
    int runs = 0;
    bool cut = false;                   // the deadline stopped the search
};

// §4 N-search: start at clamp(round(0.79 * hint), 1, top); feasible (length <= L) moves up,
// infeasible moves down (with a proportional jump N*L/length when it is further than one step);
// stops at the first sign change, at ub_gap, or after kMaxRuns runs (kMaxRunsNoFeasible while no
// feasible N is known).
VariantResult searchN(const io::Problem&, NfpCache&, const BlfConfig&, Deadline, BlfStats* stats = nullptr);

// Variant k of the §4 table (k in [0, 16)); `seed` drives the order perturbation of 7..15.
BlfConfig variantConfig(int k, uint64_t seed);

struct VariantOutcome {
    int variant = -1;
    BlfConfig cfg;
    VariantResult res;
    BlfStats stats;
    double seconds = 0.0;
    bool ran = false;
    std::string error;   // exception text, if the variant threw
};

struct PortfolioResult {
    int n = 0;
    int bestVariant = -1;
    Layout best;                          // layout of n (set ids assigned), empty when n = 0
    std::vector<VariantOutcome> variants; // indexed by variant
    BlfStats stats;                       // summed over variants (and the floor)
    // ALGO §14.14 floors (one set each, variant kFloorVariant's config):
    Layout floor;                         // BLF with the problem's shapes
    bool floorFeasible = false;           // built, length <= L
    double floorSeconds = -1.0;           // when it finished, seconds since runPortfolio started (-1: not run)
    Layout coarse;                        // BLF with io::coarseCopy shapes (convex, <= 12 vertices)
    bool coarseFeasible = false;
    double coarseSeconds = -1.0;
    VariantResult coarseSearch;           // then searchN on the coarse copy (same config)
    double coarseSearchSeconds = -1.0;
};

// Runs variants 0..numVariants-1 on `threads` threads (work queue in index order). Best = max n,
// then shorter usedLength, then lower variant index (deterministic for a given seed whenever
// every variant finishes before the deadline).
// ALGO §14.14: the first two work items are the floors, one BLF run of a single set each with
// variant kFloorVariant's config (variant 0's when numVariants <= kFloorVariant; skipped when
// ub_gap < 1): the coarse floor on io::coarseCopy (own kinds and NFP cache; cheap even when the
// problem's NFPs are not), followed by an N-search on the coarse copy when some colShape has more
// than io::kNfpMaxVerts vertices (never on the training data), then the floor on the
// problem's shapes. Every feasible floor / coarse layout goes to onLayout(layout, n) (if set) at
// once, from the worker thread. The result is the best variant; when no variant reaches the coarse
// search's n, the coarse layout (bestVariant = the floor variant); when no variant finds a feasible
// N at all, the floor (exact first, then coarse; n = 1).
PortfolioResult runPortfolio(const io::Problem&, NfpCache&, int threads, uint64_t seed, Deadline,
                             int numVariants = kNumVariants,
                             const std::function<void(const Layout&, int)>& onLayout = {});

}  // namespace place
