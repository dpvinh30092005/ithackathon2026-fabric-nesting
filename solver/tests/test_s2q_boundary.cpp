// S2-Q only. Evaluate prescribed boundary anchors, never inject them into search.
// Read a JSON list of synthetic cases from the working directory.
#include <cmath>
#include <cstdio>
#include <stdexcept>
#include <vector>

#include <nlohmann/json.hpp>

#include "io/layout.hpp"
#include "io/publication.hpp"
#include "opt/state.hpp"
#include "place/portfolio.hpp"

using json = nlohmann::json;

int main() try {
    json observations = json::array();
    const auto cases = json::parse(io::readFile("boundary.json"));
    for (const auto& spec : cases) {
        const auto name = spec.at("name").get<std::string>();
        const auto pr = io::readProblem(name + "/sheet.json");
        const auto cfg = place::variantConfig(0, 1);
        place::Kinds kinds(pr);
        place::NfpCache cache(kinds);
        const auto ordinary = place::blf(pr, cache, 1, cfg);
        const double theta = spec.at("turn").get<int>() * std::acos(-1.0) / 2;
        int k = -1;
        for (const int id : kinds.policyKinds(0, cfg.policy))
            if (std::abs(kinds[id].theta - theta) < 1e-12) { k = id; break; }
        if (k < 0) throw std::runtime_error("fixture angle absent from slot zero: " + name);
        const auto& kind = kinds[k];
        const auto& box = kind.origBox;
        const double grid = place::kScale;
        const double ymin = std::ceil(-box.y0 * grid) + 1;
        const double ymax = std::floor((pr.W - box.y1) * grid) - 1;
        opt::State state(pr, cfg.policy);
        state.load({}, pr.L);
        opt::RotShape rs;
        opt::makeRot(pr, 0, kind.theta, rs);
        geom::AABB interval;
        const bool ifp = state.ifp(rs, interval);

        // Project just the supplied lower-left contacts onto the existing grid.
        // Keep colShape, angle, full multiplicity and native clearance unchanged.
        std::vector<validate::Placement> poses;
        std::vector<collide::Shape> occupied;
        bool bounds = true, collision = false;
        for (const auto& lower : spec.at("anchors")) {
            const geom::Vec2 p{std::round((lower[0].get<double>() - box.x0)*grid)/grid,
                               std::round((lower[1].get<double>() - box.y0)*grid)/grid};
            const double tol = validate::kBoundsTol;
            bounds = bounds && p.x + box.x0 >= -tol && p.x + box.x1 <= pr.L + tol &&
                               p.y + box.y0 >= -tol && p.y + box.y1 <= pr.W + tol;
            const auto col = collide::placed(kind.col, 0.0, p);
            for (const auto& other : occupied)
                if (collide::collide(col, other)) collision = true;
            occupied.push_back(col);
            poses.push_back({0, kind.theta, p, 1});
        }
        const auto initial = validate::check(pr, poses);
        const auto text = io::layoutJson(pr, poses);
        const auto parsed = io::parseLayout(pr, text);
        const auto roundtrip = validate::check(pr, parsed.placements);
        const bool certified = initial.ok && initial.sets == 1 && parsed.errors.empty() &&
                               roundtrip.ok && roundtrip.sets == 1;
        // A diagnostic proposal is saved even on rejection for independent negative tests.
        io::publishFile(name + "/proposal.json", text);
        const bool accepted = pr.ubGap >= 1 && bounds && !collision && certified;
        observations.push_back({{"name", name}, {"cap", pr.ubGap}, {"angle", kind.theta},
            {"area", pr.setArea}, {"blfStrip", bool(ordinary)}, {"blfSheet", ordinary && ordinary->length <= pr.L},
            {"yMinGrid", ymin}, {"yMaxGrid", ymax}, {"glsIfp", ifp}, {"bounds", bounds},
            {"proxyCollision", collision}, {"nativeRoundtrip", certified}, {"eligible", accepted}});
        if (accepted != spec.at("eligible").get<bool>())
            throw std::runtime_error("unexpected eligibility: " + observations.back().dump());
    }
    io::publishFile("observations.json", observations.dump(2));
    return 0;
} catch (const std::exception& e) {
    std::fprintf(stderr, "S2-Q failed: %s\n", e.what());
    return 1;
}
