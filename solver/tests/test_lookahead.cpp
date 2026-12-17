#include "lookahead.hpp"
#include "io/layout.hpp"
#include "place/portfolio.hpp"

#include <cstdio>
#include <filesystem>
#include <fstream>
#include <sstream>
#include <stdexcept>

using namespace place;
using namespace place::l0;
namespace {
int checks = 0, failures = 0, groups = 0;
#define CHECK(x) do { ++checks; if (!(x)) { ++failures; std::printf("FAIL line %d: %s\n", __LINE__, #x); } } while (0)
void group(const char* name) { ++groups; std::printf("%s\n", name); }

const char* rectangles = R"({"L":80,"W":95,"pieces":[
{"id":"a","quantity":1,"vertices":[[0,0],[60,0],[60,40],[0,40]]},
{"id":"b","quantity":1,"vertices":[[0,0],[50,0],[50,40],[0,40]]}]})";
const char* mixed = R"({"L":450,"W":150,"pieces":[
{"id":"p","quantity":3,"vertices":[[0,0],[44,7],[39,18],[22,14],[17,39],[0,37]]},
{"id":"q","quantity":2,"vertices":[[0,0],[25,0],[25,16],[0,16]]},
{"id":"c","quantity":2,"radius":7}]})";

bool identical(const Layout& a, const Layout& b) {
    if (a.length != b.length || a.items.size() != b.items.size()) return false;
    for (size_t i = 0; i < a.items.size(); ++i) {
        const auto& x = a.items[i]; const auto& y = b.items[i];
        if (x.type != y.type || x.p != y.p || x.theta != y.theta || x.setId != y.setId) return false;
    }
    return true;
}

void checkpointA() {
    group("A1 ordinary trajectory, scratch isolation and cold/warm caches");
    auto p = io::parseProblem(mixed);
    Kinds kinds(p);
    NfpCache reference(kinds);
    for (int v = 0; v < 16; ++v) {
        const auto cfg = variantConfig(v, 1);
        const auto plain = blf(p, reference, 3, cfg);
        CHECK(plain.has_value());
        if (!plain) continue;
        NfpCache cache(kinds);
        for (size_t idx : {0, 6, 9, 15}) {
            auto a = audit(p, cache, 3, cfg, idx, Deadline::never());
            auto b = audit(p, cache, 3, cfg, idx, Deadline::never());
            CHECK(a.status == Status::complete && b.status == Status::complete);
            CHECK(a.isolated && b.isolated && a.copies.count == 2);
            CHECK(identical(*plain, a.resumed) && identical(a.resumed, b.resumed));
            CHECK(io::layoutJson(p, plain->items) == io::layoutJson(p, a.resumed.items));
            CHECK(a.choices.orientations <= 3);
            const auto& g = a.choices.greedy;
            CHECK(g.kind == kinds.find(plain->items[idx].type, plain->items[idx].theta));
            CHECK(g.x / kScale == plain->items[idx].p.x && g.y / kScale == plain->items[idx].p.y);
            const auto& x = a.choices.other; const auto& y = b.choices.other;
            CHECK(x.kind == y.kind && x.x == y.x && x.y == y.y);
        }
    }
    group("A2 symmetry and identity");
    auto inspect = [](const char* input) {
        auto problem = io::parseProblem(input);
        Kinds ks(problem); NfpCache cache(ks);
        return audit(problem, cache, 1, {}, 0, Deadline::never()).choices;
    };
    const auto square = inspect(R"({"L":90,"W":90,"pieces":[{"id":"s","quantity":1,
        "vertices":[[0,0],[20,0],[20,20],[0,20]]}]})");
    CHECK(square.greedy.kind == 0 && square.other.kind < 0);
    CHECK(square.equivalent + square.adjacent == 3 && square.equivalent > 0);
    const auto triangle = inspect(R"({"L":90,"W":90,"pieces":[{"id":"t","quantity":1,
        "vertices":[[0,0],[20,0],[0,20]]}]})");
    CHECK(triangle.other.kind >= 0 && triangle.other.kind != triangle.greedy.kind);
    const auto rect = inspect(rectangles);
    CHECK(rect.greedy.kind == 1 && rect.other.kind == 0);
    CHECK(rect.adjacent == 1);
    group("A3 unsupported extra kinds");
    NfpCache cache(kinds);
    bool rejected = false;
    try { audit(p, cache, 1, {}, 0, Deadline::never(), true); }
    catch (const std::logic_error&) { rejected = true; }
    CHECK(rejected);
    group("A4 expiry, cancellation after copy and exhausted region");
    CHECK(audit(p, cache, 1, {}, 0, Deadline::in(-1)).status == Status::cancelled);
    std::atomic<bool> flag{false};
    Deadline dl = Deadline::never(); dl.cancel = &flag;
    auto a = audit(p, cache, 1, {}, 3, dl, false, &flag);
    CHECK(flag && a.status == Status::cancelled && a.resumed.items.size() == 3);
    auto huge = io::parseProblem(R"({"L":10,"W":5,"pieces":[{"id":"c","quantity":1,"radius":7}]})");
    Kinds hk(huge); NfpCache hc(hk);
    CHECK(audit(huge, hc, 1, {}, 0, Deadline::never()).status == Status::exhausted);
}
std::filesystem::path exports;
void verify(const std::string& id, const std::string& text, const Layout& lay, int sets) {
    auto p = io::parseProblem(text);
    CHECK(validate::check(p, lay.items).ok);
    CHECK(lay.items.size() == static_cast<size_t>(sets * p.perSet));
    CHECK(std::abs(usedLength(p, lay.items) - lay.length) < 1e-9);
    const auto bytes = io::layoutJson(p, lay.items);
    const auto parsed = io::parseLayout(p, bytes);
    const auto report = validate::check(p, parsed.placements);
    CHECK(parsed.errors.empty() && report.ok && report.sets == sets);
    if (!exports.empty()) {
        std::ofstream(exports / (id + ".input.json"), std::ios::binary) << text;
        std::ofstream(exports / (id + ".layout.json"), std::ios::binary) << bytes;
    }
}

Result solve(const std::string& text, int sets = 1, int variant = 0) {
    const auto p = io::parseProblem(text);
    Kinds k(p); NfpCache cache(k);
    return construct(p, cache, sets, variantConfig(variant, 1), Deadline::never());
}
std::atomic<bool> cancelled{false};
Phase stopAt;
void stop(Phase phase, int n) {
    if (phase == stopAt && n == 2) cancelled = true;
}

void checkpointB() {
    group("B1 independent rectangle prediction, replay and serialization");
    auto p = io::parseProblem(rectangles);
    Kinds k(p); NfpCache cache(k);
    const auto g = blf(p, cache, 1, {});
    const auto r = construct(p, cache, 1, {}, Deadline::never());
    CHECK(g && g->length > 81 && g->length < 81.01 && !validate::check(p, g->items).ok);
    CHECK(r.status == Status::complete && r.layout.length > 60 && r.layout.length < 60.01);
    CHECK(r.stats.strict == 1 && r.stats.accepted == 1 && r.stats.replayed == 1);
    CHECK(r.stats.attempts == 2 && r.stats.successful == 2 && r.stats.comparable == 1);
    if (g && r.layout.items.size() == 2) {
        CHECK(g->items[0].theta != 0 && r.layout.items[0].theta == 0);
        std::printf("rectangle G=%.9f L=%.9f\n", g->length, r.layout.length);
        std::string strip(rectangles);
        strip.replace(strip.find("80"), 2, "82");
        verify("greedy-strip", strip, *g, 1);
        verify("lookahead", rectangles, r.layout, 1);
    }
    const auto saved = io::layoutJson(p, r.layout.items);
    group("B2 cancelled trial, precommit, replay and thrown trial");
    Deadline dl = Deadline::never(); dl.cancel = &cancelled;
    for (auto phase : {Phase::trial, Phase::beforeCommit, Phase::replay}) {
        cancelled = false; stopAt = phase;
        auto x = construct(p, cache, 1, {}, dl, stop);
        CHECK(x.status == Status::cancelled && x.layout.items.empty());
        CHECK(x.stats.decisions == 0 && x.stats.accepted == 0 && x.stats.failed == 0);
        CHECK(x.stats.cancelled == (phase == Phase::trial ? 1 : 0));
    }
    auto bad = construct(p, cache, 1, {}, Deadline::never(), [](Phase, int){ throw std::runtime_error("fixture"); });
    CHECK(bad.status == Status::error && bad.stats.errors == 1 && bad.stats.failed == 0 && bad.layout.items.empty());
    CHECK(saved == io::layoutJson(p, r.layout.items));
    CHECK(identical(r.layout, construct(p, cache, 1, {}, Deadline::never()).layout));
    group("B3 impossible successor, one survivor and two failures");
    std::string narrow(rectangles);
    narrow.replace(narrow.find("80"), 2, "25");
    auto rescue = solve(narrow);
    CHECK(rescue.status == Status::complete && rescue.stats.rescued == 1 && rescue.stats.failed == 1);
    CHECK(rescue.stats.accepted == 1 && rescue.stats.comparable == 0);
    narrow.replace(narrow.find("95"), 2, "75");
    auto none = solve(narrow);
    CHECK(none.status == Status::exhausted && none.stats.failed == 2 && none.stats.decisions == 0);
    CHECK(none.layout.items.empty());

    group("B4 prefix plateau and greedy tie");
    std::string plateau = R"({"L":200,"W":95,"pieces":[
        {"id":"base","quantity":1,"vertices":[[0,0],[150,0],[150,10],[0,10]]},
        {"id":"a","quantity":1,"vertices":[[0,0],[30,0],[30,20],[0,20]]},
        {"id":"b","quantity":1,"vertices":[[0,0],[20,0],[20,10],[0,10]]}]})";
    auto tie = solve(plateau);
    CHECK(tie.stats.ties == 1 && tie.stats.plateaus == 1 && tie.stats.accepted == 0);
    auto tp = io::parseProblem(plateau); Kinds tk(tp); NfpCache tc(tk);
    auto ordinary = blf(tp, tc, 1, {});
    CHECK(ordinary && identical(*ordinary, tie.layout));
    verify("plateau", plateau, tie.layout, 1);

    group("B5 non-overlapping transition chain and caps");
    std::ostringstream many;
    many << R"({"L":1500,"W":150,"pieces":[)";
    for (int t = 0; t < 30; ++t)
        many << (t ? "," : "") << "{\"id\":\"t" << t << "\",\"quantity\":" << (t < 10 ? 2 : 1)
             << ",\"vertices\":[[0,0],[30,0],[30,20],[0,20]]}";
    many << "]}";
    auto chain = solve(many.str());
    CHECK(chain.stats.transitions == 16 && chain.stats.attempts == 32);
    CHECK(chain.stats.skipped > 0 && chain.stats.replayed == 16 && chain.stats.decisions == 16);
    verify("chain", many.str(), chain.layout, 1);
    group("B6 concavity, circles, existing non-axis angles and exact occurrence order");
    auto mp = io::parseProblem(mixed);
    for (int variant : {0, 5, 6, 12}) {
        auto m = solve(mixed, 3, variant);
        CHECK(m.status == Status::complete && m.stats.replayed == m.stats.decisions);
        const auto order = itemOrder(mp, 3, variantConfig(variant, 1));
        bool angled = false;
        for (size_t i = 0; i < m.layout.items.size(); ++i) {
            CHECK(m.layout.items[i].type == order.at(i));
            if (std::abs(std::sin(2*m.layout.items[i].theta)) > 1e-6) angled = true;
        }
        if (variant == 5 || variant == 6) CHECK(angled);
        verify("mixed" + std::to_string(variant), mixed, m.layout, 3);
    }
    group("B7 exact contact, conservative native margin and boundary");
    auto cp = io::parseProblem(R"({"L":21,"W":10,"pieces":[{"id":"c","quantity":2,"radius":5}]})");
    std::vector<validate::Placement> pair{{0,0,{5,5},1},{0,0,{16,5},1}};
    CHECK(validate::check(cp, pair, 1).ok && !validate::check(cp, pair).ok);
    pair[1].p.x -= 0.000002;
    CHECK(!validate::check(cp, pair, 1-1e-6).ok);
    pair.pop_back();
    CHECK(!validate::check(cp, pair).ok);
    group("B8 over 400 placements and one policy kind");
    std::string circles = R"({"L":6000,"W":1500,"pieces":[{"id":"c","quantity":40,"radius":3}]})";
    auto big = solve(circles, 11);
    CHECK(big.stats.transitions == 0 && big.stats.attempts == 0);
    verify("circles", circles, big.layout, 11);
    group("B9 256 collinear and corner vertices");
    std::ostringstream polygon;
    polygon << R"({"L":200,"W":200,"pieces":[{"id":"box","quantity":1,"vertices":[)";
    for (int i = 0; i < 256; ++i) {
        const int t = i % 64;
        const int xs[] = {t,64,64-t,0}, ys[] = {0,t,64,64-t};
        polygon << (i ? ",[" : "[") << xs[i/64] << "," << ys[i/64] << "]";
    }
    polygon << "]}]}";
    verify("ring", polygon.str(), solve(polygon.str()).layout, 1);
}
}  // namespace

int main(int argc, char** argv) {
    if (argc == 2) {
        exports = argv[1];
        if (!std::filesystem::create_directory(exports)) return 2;
    }
    checkpointA();
    checkpointB();
    std::printf("%d groups, %d checks, %d failures\n", groups, checks, failures);
    return failures ? 1 : 0;
}
