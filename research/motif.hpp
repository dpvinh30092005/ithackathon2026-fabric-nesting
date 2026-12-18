// D3-M1-A synthetic research only. No public BLF API change.
#pragma once
#include "place/blf.hpp"
#include <string>

namespace place::motif {
struct Token {
    int type, serial;
    bool operator==(Token b) const { return type == b.type && serial == b.serial; }
};
using Sequence = std::vector<Token>;
enum class Status { complete, exhausted, cancelled, certification, error };
enum class Stage { start, place, placed, discovery, nfp, sampled, check, replay, insert,
                   inserted, residual, certify, serialized, finish };
enum class Mode { ordinary, orderOnly, contact };
struct Run {
    Deadline deadline = Deadline::never();
    void (*hook)(Stage) = nullptr;  // deterministic fault injection in fixtures
    Mode mode = Mode::ordinary;
#ifdef D3_MOTIF_BENCH
    Deadline exportLimit = Deadline::never();
#endif
    void poll(Stage s) const {
        if (hook) hook(s);
#ifdef D3_MOTIF_BENCH
        if (s == Stage::serialized || s == Stage::finish) {
            if (exportLimit.expired()) throw Status::certification;
            return;
        }
#endif
        if (deadline.expired()) throw Status::cancelled;
    }
};
struct Certified {
    Layout layout;
    std::string bytes;
};
struct Pose {
    Token token{-1, -1};
    int kind = -1;
    int64_t x = 0, y = 0;
    bool operator==(const Pose& b) const {
        return token == b.token && kind == b.kind && x == b.x && y == b.y;
    }
};
struct Checks {
    bool filter = false, anchorOriginal = false, anchorProxy = false;
    bool witnessOriginal = false, witnessProxy = false;
    bool accepted() const {
        return filter && anchorOriginal && anchorProxy && witnessOriginal && witnessProxy;
    }
};
struct Selection {
    Pose a, r, b;
    size_t index = 0;
    Checks checks;
};
struct Metrics {
    int types = 0, omittedTypes = 0, omittedKinds = 0, requests = 0;
    int visits = 0, duplicates = 0, filtered = 0, trimmed = 0, verified = 0, rejected = 0;
    int witnessBlocked = 0;
    std::optional<Pose> firstBlocked;
    size_t omittedLoops = 0, omittedVertices = 0;
    int maxLoops = 0, maxVisits = 0, maxShortlist = 0, commits = 0;
    long misses = 0;
    double nfpSeconds = 0, geometrySeconds = 0, discoverySeconds = 0;
};
// One ordered kind pair. The visitor receives at most 128 offsets.
template<class Visit>
void sampleOffsets(const Paths64& loops, Metrics& m, Run run, Visit visit) {
    const size_t count = std::min<size_t>(8, loops.size());
    m.maxLoops = std::max(m.maxLoops, int(count));
    m.omittedLoops += loops.size()-count;
    if (!count) return;
    const size_t quota = 128/count;
    const int start = m.visits;
    for (size_t j = 0; j < quota; ++j) {
        run.poll(Stage::sampled);
        bool any = false;
        for (size_t l = 0; l < count; ++l) {
            const auto& ring = loops[l];
            const size_t s = std::min(ring.size(), quota);
            if (!j) m.omittedVertices += ring.size()-s;
            if (j >= s) continue;
            any = true;
            ++m.visits;
            // floor(j*n/s) without overflowing the product.
            visit(ring[j*(ring.size()/s) + j*(ring.size()%s)/s]);
        }
        if (!any) break;
    }
    m.maxVisits = std::max(m.maxVisits, m.visits-start);
}
enum class Discovery { skipped, searching, none, selected };
struct Result {
    Status status = Status::error;
    Sequence sequence;
    BlfStats stats;
    BlfStats preview;
    Metrics metrics;
    Discovery discovery = Discovery::skipped;
    std::optional<Selection> selected;
    bool reproduced = false;
    std::optional<Certified> saved;
};

Sequence tokens(const io::Problem&, int n, BlfConfig);
Pose gridPose(const Kinds&, int policy, Token, validate::Placement);
collide::Shape proxy(const KindInfo&, geom::Vec2);
validate::Placement world(const Kinds&, int policy, Pose);
Checks inspect(const io::Problem&, const Kinds&, int policy, Pose a, Pose r, Pose b);
std::optional<Selection> discover(const io::Problem&, NfpCache&, int n, BlfConfig,
                                  const Sequence&, Pose a, Pose r, Metrics&, Run);
bool permutation(const io::Problem&, int n, const Sequence&);
void certify(const io::Problem&, int n, Certified&, Run);
Result construct(const io::Problem&, NfpCache&, int n, BlfConfig, Run = {});
#ifdef D3_MOTIF_BENCH
// Single-process driver hooks. U alone can rotate the initial order.
namespace bench {
std::vector<size_t> pool(const io::Problem&, BlfConfig, const Sequence&, Metrics&);
void initial(const io::Problem&, BlfConfig, Sequence&);
void eligible(const std::vector<size_t>&);
void bounded(const std::vector<size_t>&);
void prefix(Pose, Pose);
void request(int, int, bool, size_t);
void checked(Pose, Checks);
}
#endif
}  // namespace place::motif
