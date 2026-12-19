// Phase 2 driver (docs/ALGO.md §5.6, §5.7): strip-shrink exploration for a target N, and the
// worker pool that raises N one set at a time from the phase-1 incumbent.
#pragma once

#include <chrono>
#include <functional>
#include <optional>
#include <string>
#include <utility>
#include <vector>

#include "io/problem.hpp"
#include "opt/gls.hpp"
#include "opt/state.hpp"
#include "place/deadline.hpp"
#include "place/nfp.hpp"
#include "place/portfolio.hpp"
#include "validate/validate.hpp"

namespace opt {

// GeoNest-style failure-aware repair counters (ALGO §14.13).
struct FaStats {
    long long calls = 0;      // faRepair() calls
    long long targets = 0;    // failed targets attempted
    long long direct = 0;     // targets re-placed by NFP insertion without releasing anything
    long long zeroPose = 0;   // targets moved to an overlap-free explanatory pose
    long long released = 0;   // targets repaired by release-and-repack
    long long tries = 0;      // release-and-repack attempts (NFP re-placement of the released items)
    long long pockets = 0;    // eligible pockets seen
    long long noPose = 0;     // targets without an admissible explanatory pose
    long long solved = 0;     // calls that left the layout collision-free
    long long kicks = 0;      // pocket kicks (faMode bit 4)
    double seconds = 0.0, tDirect = 0.0, tPockets = 0.0, tTries = 0.0;
    void add(const FaStats& o) {
        tDirect += o.tDirect; tPockets += o.tPockets; tTries += o.tTries;
        calls += o.calls; targets += o.targets; direct += o.direct; zeroPose += o.zeroPose; released += o.released;
        tries += o.tries; pockets += o.pockets; noPose += o.noPose; solved += o.solved; kicks += o.kicks;
        seconds += o.seconds;
    }
};

struct ExploreStats {
    SepStats sep;
    long long shrinkOk = 0, shrinkFail = 0, disrupts = 0, disruptOk = 0, adopted = 0;
    long long unreachable = 0;   // explore() calls that stopped because some item fits [0, L] x [0, W] at no
                                 // policy angle (ALGO §14.17 step 0); the worker then stops
    FaStats fa;
};

// ALGO §14.17 step 0. Smallest container length at which every item of `s` fits at some policy angle
// (State::ifp non-empty): max over the item types of min over R_t of the rotated orig's x-extent (+ margins),
// angles taller than W skipped; +inf when a type fits at no angle.
double minFitLength(const State&);
// Items whose current angle has an empty IFP at Lc (clampIfp leaves them in place, outside the container)
// move to the fitting policy angle of least weighted overlap, clamped into its IFP. False when some item
// fits at no policy angle. After it, every item lies inside [0, Lc] x [0, W].
bool fitContainer(State&);

// ALGO §14.13 (prototype): GeoNest-style failure-aware release-and-repack on the colliding items of `s`
// (the failed targets, smallest first) inside the container [0, Lc] x [0, W]. Per target: (0) NFP insertion
// of the target into any hole; else (1) free-space pockets (closing by faDelta), the faPockets best by a fixed
// fit score (or random), an explanatory pose per pocket (least overlap proxy from bbox anchors + coordinate
// descent), its blockers as the release set (<= faMaxRelease, + items within faLocal); (2) the target is put
// at that pose and the released items are re-placed by NFP bottom-left insertion in a window around it
// (faWin) with every other item fixed. A repair is committed only when every moved item ends collision-free,
// so the total overlap strictly drops. Returns the number of targets repaired.
// faMode bit 1 calls it after a failed separate(), bit 2 on the clamped layout before separate(), bit 8 from
// inside separate() (Control::repair) whenever GLS reaches a new lowest count of colliding pairs <= faMaxPairs.
int faRepair(State&, place::NfpCache&, const Params&, Rng&, const Control&, FaStats*);
// faMode bit 4: perturbation for a stalled shrink. Moves one random failed target to its explanatory pose
// in a pocket (overlaps allowed), releasing nothing. False when no admissible pose exists.
bool faKick(State&, const Params&, Rng&, FaStats*);

struct ExploreHooks {
    std::function<void(const State&, double)> onFeasible;   // each new (shorter) feasible layout and its length
    // Polled before every shrink attempt: true (and a layout of the same N, its policy and length)
    // when the worker should continue from that layout instead (share mode).
    std::function<bool(std::vector<validate::Placement>&, int&, double&)> adopt;
    int debug = -1;                           // >= 0: print one stderr line per separate() (worker id)
    place::NfpCache* cache = nullptr;         // NFPs for the failure-aware repair (Params::faMode)
    double rScale = 1.0;                      // this worker's shrink steps are r * rScale (Params::stepDiv)
};

// ALGO §5.6 for one N. `start` must be collision-free in colShape geometry inside [0, 3L] x [0, W]
// (a BLF strip layout). Shrinks the container toward L while separate() keeps the layout
// collision-free. Returns the placements (set ids 0) as soon as the used length is <= L, nullopt
// when stopped (deadline, iteration budget, abort). The state's policy decides the sampled angles.
std::optional<std::vector<validate::Placement>> explore(State&, const std::vector<validate::Placement>& start,
                                                         const Params&, Rng&, Control&, const ExploreHooks&,
                                                         ExploreStats*);

struct ImproveConfig {
    Params params;
    int threads = 1;
    uint64_t seed = 1;
    place::Deadline dl;
    long long iters = 0;      // GLS iteration budget per worker (0: unlimited); for reproducible tests
    double stall = 0.0;       // stop when the best strip length has not improved by >= 0.05 % for this long (0: off)
    std::chrono::steady_clock::time_point t0 = std::chrono::steady_clock::now();   // times are relative to it
    bool verbose = true;      // one stderr line per published N
};

// Validates and writes a layout of N sets (set ids unassigned). True when it is now on disk.
using PublishFn = std::function<bool(const std::vector<validate::Placement>&, int N)>;

struct ImproveResult {
    int n = 0;                       // sets of the last layout phase 2 published (portfolio n if none)
    int workers = 0;
    long long evals = 0, iters = 0, moves = 0, sepCalls = 0, sepFeasible = 0, disrupts = 0;
    double workerSeconds = 0.0;      // summed over workers
    double tStart = 0.0, tEnd = 0.0; // seconds since t0
    std::vector<std::pair<double, int>> gains;   // (seconds since t0, N) for every published N
    std::vector<double> progress;    // seconds since t0 of every global progress event (stall rule)
    bool stalled = false;
    std::string error;               // first worker exception, if any
    FaStats fa;                      // summed over workers (Params::faMode)
};

// §5.7: `threads` workers explore N = solvedN + 1 from the incumbent; the first to reach length <= L
// publishes (through `publish`, under a mutex) and every worker restarts on the next N.
// For the first N = n0 + 1, worker k starts from variant (k mod 16)'s phase-1 strip of n0 + 1 sets
// when there is one, otherwise from the incumbent with one set appended by BLF.
ImproveResult improve(const io::Problem&, place::NfpCache&, const place::PortfolioResult&, const ImproveConfig&,
                      const PublishFn&);

}  // namespace opt
