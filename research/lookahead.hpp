#pragma once

#include "place/blf.hpp"
#include <string>

namespace place::l0 {

enum class Status { complete, exhausted, cancelled, error };
inline const char* name(Status s) {
    switch (s) {
        case Status::complete: return "complete";
        case Status::exhausted: return "exhausted";
        case Status::cancelled: return "cancelled";
        default: return "error";
    }
}
constexpr int maxTransitions = 16;
constexpr int maxProbes = 2 * maxTransitions;
struct Pick {
    int kind = -1;
    int64_t x = 0, y = 0;
    double criterion = 0, bottom = 0;
};
struct Choices {
    Pick greedy, other;
    int orientations = 0, equivalent = 0, adjacent = 0;
};
struct Copies {
    long long count = 0, payloadBytes = 0;
    double seconds = 0;
};

// Fixture seam. Discard a mutated branch at index, then resume the original trajectory.
struct Audit {
    Status status = Status::error;
    Choices choices;
    Copies copies;
    Layout resumed;
    bool isolated = false;
};
Audit audit(const io::Problem&, NfpCache&, int sets, BlfConfig, size_t index, Deadline,
            bool injectUnsupported = false, std::atomic<bool>* cancelAfterCopy = nullptr);

struct Stats {
    Copies copies;
    int transitions = 0, alternatives = 0, orientations = 0, equivalent = 0, adjacent = 0;
    int attempts = 0, successful = 0, failed = 0, cancelled = 0, errors = 0;
    int comparable = 0, strict = 0, ties = 0, plateaus = 0, rescued = 0;
    int decisions = 0, accepted = 0, replayed = 0, skipped = 0;
};
struct Result {
    Status status = Status::error;
    std::string error;
    Stats stats;
    BlfStats work;
    Layout layout;
};
enum class Phase { trial, beforeCommit, replay };
using Hook = void (*)(Phase, int);
Result construct(const io::Problem&, NfpCache&, int sets, BlfConfig, Deadline, Hook = nullptr);

}  // namespace place::l0
