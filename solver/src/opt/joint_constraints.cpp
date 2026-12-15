#include "opt/joint_constraints.hpp"

#include <functional>
#include <limits>
#include <queue>
#include <stdexcept>
#include <utility>

namespace joint {

std::vector<Tick> greatestShifts(const std::vector<Tick>& cap, const std::vector<Edge>& edges) {
    using Entry = std::pair<Tick, int>;
    std::priority_queue<Entry, std::vector<Entry>, std::greater<Entry>> queue;
    std::vector<std::vector<Edge>> out(cap.size());
    for (auto e : edges) {
        if (e.from < 0 || e.to < 0 || size_t(e.from) >= cap.size() ||
            size_t(e.to) >= cap.size() || e.slack < 0)
            throw std::invalid_argument("invalid displacement edge");
        out[e.from].push_back(e);
    }
    auto d = cap;
    for (size_t i = 0; i < d.size(); ++i) {
        if (cap[i] < 0) throw std::invalid_argument("negative displacement cap");
        queue.emplace(d[i], int(i));
    }
    while (!queue.empty()) {
        auto [distance, i] = queue.top();
        queue.pop();
        if (distance != d[i]) continue;
        for (auto e : out[i]) {
            if (e.slack > std::numeric_limits<Tick>::max() - distance) continue;
            Tick next = distance + e.slack;
            if (next < d[e.to]) {
                d[e.to] = next;
                queue.emplace(next, e.to);
            }
        }
    }
    // Every path bounds any feasible displacement. Distances themselves
    // satisfy every edge, hence attain all those upper bounds simultaneously.
    for (size_t i = 0; i < d.size(); ++i)
        if (d[i] < 0 || d[i] > cap[i]) throw std::logic_error("cap verification failed");
    for (auto e : edges)
        if (d[e.to] - d[e.from] > e.slack) throw std::logic_error("edge verification failed");
    return d;
}

}  // namespace joint
