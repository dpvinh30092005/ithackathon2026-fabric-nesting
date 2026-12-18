// S2 qualification. No corpus traversal or competitive solves.
// With filenames, also report both parser paths for independent layout fixtures.
#include <cmath>
#include <cstdio>
#include <limits>
#include <stdexcept>

#include "io/capacity.hpp"
#include "geom/polygon.hpp"
#include "opt/state.hpp"
#include "place/portfolio.hpp"

namespace {
#define CHECK(x) do { if (!(x)) throw std::runtime_error(#x); } while (false)

void arithmetic() {
    using namespace io::capacity;
    const auto inf = std::numeric_limits<double>::infinity();
    const auto none = std::numeric_limits<long long>::max();
    CHECK(ceilingCount(10, 2) == 5);
    CHECK(ceilingCount(down(5), 1) == 5);
    CHECK(ceilingCount(0x1p63, 1) == none);
    CHECK(ceilingCount(1, 0) == none);
    CHECK(ceilingCount(1, std::numeric_limits<double>::denorm_min()) == none);
    CHECK(ceilingCount(1, inf) == none);
    CHECK(ceilingCount(inf, 1) == none);
    CHECK(ceilingCount(std::nan(""), 1) == none);
    for (const double x : {0., 1e-300, 0.1, 1., 3.14159265358979, 9000000., 1e300}) {
        const double root = rootLower(x);
        CHECK(root >= 0 && (root == 0 || up(root*root) <= x));
    }
    CHECK(rootLower(3.14159265358979) > 1.77);
    for (double origin : {0., 1e6, 1e9, 1e12}) {
        geom::Ring p = {{origin,origin}, {origin+6000,origin}, {origin+6000,origin+1500},
                        {origin+500,origin+1500}, {origin,origin+1500}};
        for (int k = 0; k < 2; ++k) {
            const auto a = polygonArea(p);
            CHECK(a.lo <= 9000000 && a.hi >= 9000000);
            std::reverse(p.begin(), p.end());
        }
    }
    const auto thin = polygonArea({{0,0},{1e-6,0},{0,1e-6}});
    CHECK(thin.lo > 0 && thin.lo <= 5e-13 && thin.hi >= 5e-13);
    const auto ambiguous = polygonArea({{1e9,1e9},{1e9+1,1e9},{1e9+2,1e9}});
    CHECK(ambiguous.lo == 0);
    // Exact integer numerator on the input grid (1 grid unit = 10^-6 mm).
    for (int i = 1; i <= 512; ++i) {
        const long long width = 1 + 11717LL*i, height = 1 + 2933LL*i;
        const long long offset = i % 2 ? 0 : 1000000000000000LL;
        const double x = offset/1e6, y = -x;
        const double right = (offset+width)/1e6, top = (height-offset)/1e6;
        const auto range = polygonArea({{x,y},{right,y},{right,top},{x,top}});
        const long double exact = (width*height)/1e12L;
        CHECK(range.lo <= exact && range.hi >= exact);
    }
}

void exactFitDiagnostic() {
    const auto pr = io::parseProblem(R"({"L":6000,"W":1500,"pieces":[{"id":"r","quantity":1,
        "vertices":[[0,0],[6000,0],[6000,1500],[0,1500]]}]})");
    CHECK(pr.ubGap == 1);
    const auto cfg = place::variantConfig(0,1);
    place::Kinds kinds(pr);
    place::NfpCache cache(kinds);
    const auto strip = place::blf(pr, cache, 1, cfg);
    opt::State state(pr, cfg.policy);
    state.load({}, pr.L);
    opt::RotShape rs;
    opt::makeRot(pr, 0, 0, rs);
    geom::AABB box;
    std::fprintf(stderr, "Exact fit: cap=%lld, BLF0 strip=%d, GLS zero-angle IFP=%d\n",
                 pr.ubGap, int(bool(strip)), int(state.ifp(rs, box)));
}

void capacities() {
    auto p = io::parseProblem(R"({"L":6000,"W":1500,"pieces":[{"id":"r","quantity":1,
        "vertices":[[0,0],[6000.000001,0],[6000.000001,1500],[0,1500]]}]})");
    CHECK(std::floor(p.L*p.W/p.setArea) == 0 && p.ub == 1 && p.ubGap == 1);
    p = io::parseProblem(R"({"L":6000,"W":1500,"pieces":[{"id":"r","quantity":1,
        "vertices":[[1000000002,1000000000],[1000006002,1000000000],
                    [1000006002,1000001500],[1000000002,1000001500]]}]})");
    CHECK(p.setArea == 9000000 && p.ubGap == 1);
    p = io::parseProblem(R"({"L":6000,"W":1500,"pieces":[{"id":"r","quantity":1,
        "vertices":[[0,0],[6001,0],[6001,1500],[0,1500]]}]})");
    CHECK(p.ub == 0 && p.ubGap == 0 && p.targetHint == 0);
    p = io::parseProblem(R"({"L":6000,"W":1500,"pieces":[{"id":"r","quantity":1,
        "vertices":[[0,0],[0.000001,0],[0,0.000001]]}]})", false);
    CHECK(p.ub == std::numeric_limits<long long>::max());
    CHECK(p.ubGap > 11000000 && p.ubGap < 12000000);
    p = io::parseProblem(R"({"L":6000,"W":1500,"pieces":[{"id":"c","quantity":2,"radius":1}]})");
    CHECK(p.ubGap < p.ub && p.ubGap >= 500000);
    CHECK(p.ubGap == std::floor((6001.000001L * 1501.000001L) /
          (2 * 3.14159265358979323846L * 1.4999995L * 1.4999995L)));
    p = io::parseProblem(R"({"L":45,"W":22,"pieces":[{"id":"r","quantity":1,
        "vertices":[[0,0],[10,0],[10,10],[0,10]]}]})");
    const auto limit = p.ubGap;
    CHECK(limit >= 8 && limit <= p.ub);
    // The legacy estimate can even imply zero. It must never veto N=2.
    io::capacity::setBounds(p, 1e20);
    CHECK(p.targetHint == 1 && p.ubGap == limit);
    place::Kinds kinds(p);
    place::NfpCache cache(kinds);
    const auto r = place::searchN(p, cache, place::variantConfig(0,1), place::Deadline::never());
    CHECK(r.strips.count(1) && r.n > 1 && r.n <= limit);
    const auto aborted = place::searchN(p, cache, place::variantConfig(0,1), place::Deadline::in(0));
    CHECK(aborted.cut && aborted.runs == 0);
}
}  // namespace

int main(int argc, char** argv) try {
    arithmetic();
    capacities();
    exactFitDiagnostic();
    for (int i = 1; i < argc; ++i) {
        const auto pr = io::readProblem(argv[i], true);
        const auto plain = io::readProblem(argv[i], false);
        CHECK(pr.ub == plain.ub && pr.ubGap == plain.ubGap);
        CHECK(pr.ubGap >= 0 && pr.ubGap <= pr.ub && pr.targetHint <= pr.ubGap);
        double raw = 0, estimate = 0, perimeter = 0;
        for (const auto& t : pr.types) {
            raw += t.quantity * (t.isCircle ? t.area : std::fabs(geom::signedArea(t.P)));
            estimate += t.quantity * t.offsetArea;
            perimeter += t.quantity * (t.area + 0.5*t.perimeter + 0.7853981633974483);
        }
        const double ext = (pr.L+1)*(pr.W+1);
        std::printf("%lld %lld %lld %.17g %.17g %.17g %.17g\n", pr.ub, pr.ubGap, pr.targetHint,
                    pr.setArea, raw, (estimate > 0 ? std::floor(ext/estimate) : -1), std::floor(ext/perimeter));
    }
    std::fprintf(stderr, "PASS S2 arithmetic, geometry, hint isolation, cancellation and %d parser pairs\n", argc-1);
    return 0;
} catch (const std::exception& e) {
    std::fprintf(stderr, "FAIL %s\n", e.what());
    return 1;
}
