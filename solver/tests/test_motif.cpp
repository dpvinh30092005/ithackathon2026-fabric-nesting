#include "motif.hpp"
#include "io/layout.hpp"
#include "place/portfolio.hpp"
#include "opt/state.hpp"
#include <filesystem>
#include <fstream>
#include <sstream>
#include <iomanip>
#include <limits>
#include <climits>
#include <cstdio>
#include <stdexcept>

using namespace place;
using namespace place::motif;
namespace {
int checks = 0;
#define CHECK(x) do { ++checks; if (!(x)) throw std::runtime_error("line " + std::to_string(__LINE__) + ": " #x); } while (0)

const char* mixed = R"({"L":450,"W":150,"pieces":[
{"id":"p","quantity":3,"vertices":[[0,0],[44,7],[39,18],[22,14],[17,39],[0,37]]},
{"id":"q","quantity":2,"vertices":[[0,0],[25,0],[25,16],[0,16]]},
{"id":"c","quantity":2,"radius":7}]})";

void parity() {
    const auto p = io::parseProblem(mixed);
    Kinds kinds(p);
    for (int v = 0; v < 16; ++v) {
        NfpCache reference(kinds), cache(kinds);
        const auto cfg = variantConfig(v, 1);
        for (int warm = 0; warm < 2; ++warm) {
            auto plain = blf(p, reference, 3, cfg);
            auto r = construct(p, cache, 3, cfg);
            CHECK(plain && r.status == Status::complete && r.saved);
            CHECK(r.saved->layout.length == plain->length && r.sequence.size() == 21);
            CHECK(r.saved->bytes == io::layoutJson(p, plain->items));
            CHECK(cache.computed() == reference.computed());
            for (size_t i = 0; i < plain->items.size(); ++i) {
                auto a = plain->items[i], b = r.saved->layout.items.at(i);
                CHECK(a.type == b.type && a.theta == b.theta && a.p == b.p && a.setId == b.setId);
            }
        }
    }
    NfpCache cache(kinds);
    auto s = tokens(p, 2, {});
    CHECK(permutation(p, 2, s));
    auto wrong = s;
    wrong[1] = wrong[0];
    CHECK(!permutation(p, 2, wrong));
    wrong = s;
    wrong[0].serial = 6;
    CHECK(!permutation(p, 2, wrong));
    wrong = s;
    wrong.pop_back();
    CHECK(!permutation(p, 2, wrong));
    s.push_back(s[0]);
    CHECK(!permutation(p, 2, s));
    CHECK(construct(p, cache, INT_MAX, {}).status == Status::error);
    CHECK(construct(p, cache, 0, {}).status == Status::error);
    auto stopped = construct(p, cache, 1, {}, {Deadline::in(-1)});
    CHECK(stopped.status == Status::cancelled && !stopped.saved);
    std::printf("A1 parity 16 cold + 16 warm, malformed demand, overflow, deadline PASS\n");
}

const BlfConfig in2{int(geom::AnglePolicy::In2), kOrderArea, true, 0};
std::string pocket(bool disk = false, bool rotated = false, bool large = false) {
    std::string a = rotated ? "[[100,100],[0,100],[0,0],[20,0],[20,80],[80,80],[80,0],[100,0]]"
                            : "[[0,0],[100,0],[100,100],[80,100],[80,20],[20,20],[20,100],[0,100]]";
    std::string b = disk ? R"("radius":12)" : R"("vertices":[[0,0],[30,0],[30,30],[0,30]])";
    if (large) b = R"("vertices":[[0,0],[65,0],[65,20],[0,20]])";
    return R"({"L":300,"W":220,"pieces":[{"id":"A","quantity":2,"vertices":)" + a +
        R"(},{"id":"D","quantity":1,"vertices":[[0,0],[40,0],[40,40],[0,40]]},{"id":"B","quantity":1,)" +
        b + "}]}";
}
template<class F> void rejects(F f, Status expected = Status::error) {
    try { f(); } catch (Status s) { CHECK(s == expected); return; }
    CHECK(false);
}

void discoveryTests() {
    for (bool disk : {false,true}) {
        const auto p = io::parseProblem(pocket(disk));
        Kinds ks(p);
        NfpCache cache(ks);
        const auto seq = tokens(p, 1, in2);
        const auto plain = blf(p, cache, 1, in2);
        CHECK(plain && seq.size() == 4 && seq[3].type == 2);
        auto a = gridPose(ks, in2.policy, seq[0], plain->items[0]);
        auto r = gridPose(ks, in2.policy, seq[1], plain->items[1]);
        Metrics m;
        auto s = discover(p, cache, 1, in2, seq, a, r, m, {});
        std::printf("A2 %s requests %d visits %d verified %d rejected %d selected %d\n",
                    disk ? "disk" : "square", m.requests, m.visits, m.verified, m.rejected, int(bool(s)));
        CHECK(s && s->checks.accepted() && s->index == 3 && s->b.token == seq[3]);
        CHECK(m.verified > 0 && m.verified <= 64 && m.maxVisits <= 128 && m.maxShortlist <= 4);
        const auto b = s->b;
        CHECK(gridPose(ks, in2.policy, b.token, world(ks, in2.policy, b)) == b);
        auto bad = b;
        ++bad.x;
        CHECK(!(bad == b));
        bad.x = INT64_MAX;
        rejects([&]{ world(ks, in2.policy, bad); });
        bad = b;
        bad.token = a.token;
        rejects([&]{ world(ks, in2.policy, bad); });
        auto malformed = plain->items[0];
        malformed.p.x += 0.00001;
        rejects([&]{ gridPose(ks, in2.policy, a.token, malformed); });
        if (disk) continue;
        bad = b;
        bad.kind = ks.policyKinds(2,0).at(1);
        rejects([&]{ world(ks, in2.policy, bad); });

        // A different valid prefix: ordinary D at the bottom of the U would
        // occupy the proposed B contact. Give D its own token and centre.
        Pose u{{0,0},ks.id(0,0),1000000,1000000};
        const auto pos = world(ks,1,u).p - p.types[0].c;
        auto at = [&](int type, double offset) {
            return Pose{{type,0},ks.id(type,0),std::llround((pos.x+offset)*kScale),
                        std::llround((pos.y+offset)*kScale)};
        };
        auto block = inspect(p, ks, 1, u, at(1,41.01), at(2,36.01));
        CHECK(block.filter && block.anchorOriginal && block.anchorProxy);
        CHECK(!block.witnessOriginal && !block.witnessProxy && !block.accepted());
        const auto swapped = inspect(p,ks,1,u,at(2,36.01),at(1,41.01));
        CHECK(swapped.anchorOriginal && swapped.anchorProxy);
        // The lower generated contacts hit D. An upper one can clear it.
        auto blocking = seq;
        std::swap(blocking[1],blocking[2]);
        Metrics blocked;
        const auto alternative = discover(p,cache,1,in2,blocking,u,at(1,41.01),blocked,{});
        if (alternative) {
            const auto loc = world(ks,1,alternative->b).p-pos;
            std::printf("alternative center rel %.7f %.7f checks=%d rejected=%d\n",
                        loc.x,loc.y,blocked.verified,blocked.rejected);
        }
        CHECK(blocked.verified == 6 && blocked.rejected == 4 && blocked.witnessBlocked == 4);
        CHECK(blocked.firstBlocked && alternative && !(alternative->b == *blocked.firstBlocked));
        const auto hit = inspect(p,ks,1,u,at(1,41.01),*blocked.firstBlocked);
        CHECK(hit.filter && hit.anchorOriginal && hit.anchorProxy && !hit.witnessOriginal &&
              !hit.witnessProxy && !hit.accepted());
        CHECK(alternative->checks.accepted() && blocked.commits == 0);
        const auto top = world(ks,1,alternative->b).p - pos;
        CHECK(top.y - 15 > 61.01 + validate::kGapReq);
    }
}

std::filesystem::path exports;
void save(std::string name, const std::string& input, const Result& r) {
    CHECK(r.status == Status::complete && r.saved);
    const auto p = io::parseProblem(input, false);
    CHECK(validate::check(p, r.saved->layout.items).ok);
    const auto parsed = io::parseLayout(p, r.saved->bytes);
    CHECK(parsed.errors.empty() && validate::check(p, parsed.placements).ok);
    if (exports.empty()) return;
    auto write = [&](const char* ext, const std::string& text) {
        const auto path = exports / (name + ext);
        std::ofstream f(path, std::ios::binary);
        f << text;
        f.close();
        CHECK(f && io::readFile(path.string()) == text);
    };
    write(".input.json", input);
    write(".layout.json", r.saved->bytes);
}

Run mode(Mode m) { return {Deadline::never(), nullptr, m}; }
void telemetry(const char* name, const Result& r, const NfpCache& cache) {
    const auto& m = r.metrics;
    CHECK(m.types <= 4 && m.requests <= 16 && m.maxLoops <= 8 && m.maxVisits <= 128 &&
          m.visits <= 2048 && m.maxShortlist <= 4 && m.verified <= 64 && m.commits <= 1);
    CHECK(m.visits == m.duplicates + m.filtered + m.trimmed + m.verified);
    std::printf("%s types=%d/%d requests=%d misses=%ld loopsMax=%d omittedLoops=%zu omittedVertices=%zu "
                "visits=%d max=%d duplicate=%d filter=%d trim=%d checks=%d reject=%d commit=%d "
                "cache=%ld total_ms=%.4f discovery_ms=%.4f NFP_ms=%.4f geometry_ms=%.4f clip_ms=%.4f\n",
                name,m.types,m.omittedTypes,m.requests,m.misses,m.maxLoops,m.omittedLoops,m.omittedVertices,
                m.visits,m.maxVisits,m.duplicates,m.filtered,m.trimmed,m.verified,m.rejected,m.commits,
                cache.computed(),r.stats.seconds*1000,m.discoverySeconds*1000,m.nfpSeconds*1000,
                m.geometrySeconds*1000,(r.preview.clipSeconds+r.stats.clipSeconds)*1000);
}

void positive(std::string name, const std::string& input, int n) {
    const auto p = io::parseProblem(input);
    Kinds ks(p);
    NfpCache c1(ks), c2(ks);
    auto o = construct(p,c1,n,in2,mode(Mode::orderOnly));
    auto m = construct(p,c2,n,in2,mode(Mode::contact));
    telemetry((name+"-O").c_str(),o,c1);
    telemetry((name+"-M").c_str(),m,c2);
    CHECK(m.saved && o.saved && m.selected && o.selected);
    const auto& s = *m.selected;
    CHECK(s.checks.accepted() && o.selected->checks.accepted());
    CHECK(s.a == o.selected->a && s.r == o.selected->r && s.b == o.selected->b &&
          s.index == o.selected->index && m.sequence == o.sequence);
    auto expected = tokens(p,n,in2);
    CHECK(s.index == size_t(3*n) && s.b.token == expected.at(s.index));
    expected.erase(expected.begin()+s.index);
    expected.insert(expected.begin()+1,s.b.token);
    CHECK(expected == m.sequence && permutation(p,n,m.sequence));
    CHECK(m.metrics.commits == 1 && o.metrics.commits == 0 && m.preview.placements == 2);
    const auto& v = m.saved->layout.items;
    const auto b = gridPose(ks,1,s.b.token,o.saved->layout.items[1]);
    CHECK(gridPose(ks,1,s.b.token,v[1]) == s.b);
    CHECK(gridPose(ks,1,s.a.token,v[0]) == s.a);
    CHECK((gridPose(ks,1,s.r.token,v[2]) == s.r) == m.reproduced);
    std::printf("%s index=%zu B=%d.%d A=(%d,%lld,%lld) R=(%d,%lld,%lld) O=(%d,%lld,%lld) "
                "M=(%d,%lld,%lld) reproduced=%d/%d lengths=%.6f/%.6f\n",
                name.c_str(),s.index,s.b.token.type,s.b.token.serial,
                s.a.kind,s.a.x,s.a.y,s.r.kind,s.r.x,s.r.y,b.kind,b.x,b.y,s.b.kind,s.b.x,s.b.y,
                int(o.reproduced),int(m.reproduced),o.saved->layout.length,m.saved->layout.length);
    // A displaced centroid beyond one step proves a different occupied region
    // even for quarter-turn symmetries. Never award orientation-only credit.
    CHECK(std::abs(s.b.x-b.x)>1 || std::abs(s.b.y-b.y)>1);
    if (n == 2) {
        std::vector<int> residual(3);
        for (size_t i = 2; i < expected.size(); ++i) ++residual[expected[i].type];
        CHECK(residual == std::vector<int>({3,2,1}) && v.size() == 8);
        auto regrouped = v;
        std::swap(regrouped.at(1),regrouped.back());
        CHECK(regrouped[1].type == 2 && regrouped.back().type == 2);
        assignSets(p,regrouped);
        CHECK(regrouped[0].setId != regrouped[1].setId && validate::check(p,regrouped).ok);
    }
    opt::State state(p,1);
    state.load(v,p.L);
    const auto before = state.placements();
    state.move(1,state.item(1).rs,{260,180});
    const auto after = state.placements();
    CHECK(before[1].p != after[1].p && before[0].p == after[0].p && before[0].theta == after[0].theta);
    CHECK(v[1].p == before[1].p && io::layoutJson(p,v) == m.saved->bytes);
    save(name+"-O",input,o);
    save(name+"-M",input,m);
}

void fallback() {
    // Numeric IDs survive input but fail the native string-only layout reader.
    const auto numericIds = io::parseProblem(R"({"L":100,"W":100,"pieces":[{"id":1,"quantity":3,"radius":9},
        {"id":2,"quantity":2,"radius":4}]})");
    Kinds nk(numericIds);
    NfpCache nc(nk);
    auto invalid = construct(numericIds,nc,1,in2,mode(Mode::orderOnly));
    CHECK(invalid.discovery == Discovery::none && invalid.status == Status::certification && !invalid.saved);
    const std::string two = R"({"L":100,"W":100,"pieces":[{"id":"1","quantity":3,"radius":9},
        {"id":"2","quantity":2,"radius":4}]})";
    const std::string rectangles = R"({"L":300,"W":220,"pieces":[
        {"id":"1","quantity":2,"vertices":[[0,0],[100,0],[100,90],[0,90]]},
        {"id":"2","quantity":1,"vertices":[[0,0],[40,0],[40,40],[0,40]]},
        {"id":"3","quantity":1,"vertices":[[0,0],[30,0],[30,30],[0,30]]}]})";
    auto wideDisk = pocket(true);
    wideDisk.replace(wideDisk.find("[40,0]"),std::string("[40,0],[40,40],[0,40]").size(),
                     "[56,0],[56,56],[0,56]");
    wideDisk.replace(wideDisk.find(":12"),3,":31");
    int id = 0;
    for (const auto& input : {two,rectangles,pocket(false,false,true),wideDisk}) {
        auto p = io::parseProblem(input);
        Kinds ks(p);
        NfpCache c(ks);
        auto ref = blf(p,c,1,in2);
        for (Mode arm : {Mode::orderOnly,Mode::contact}) {
            auto r = construct(p,c,1,in2,mode(arm));
            std::printf("fallback %d ref=%d status=%d discovery=%d placements=%lld\n",
                        id,int(bool(ref)),int(r.status),int(r.discovery),r.stats.placements);
            if (!r.saved && ref) {
                const auto bytes = io::layoutJson(p,ref->items);
                auto parsed = io::parseLayout(p,bytes);
                std::printf("reference %s length=%.12f used=%.12f valid=%d errors=%zu\n",
                            bytes.c_str(),ref->length,usedLength(p,ref->items),
                            int(validate::check(p,ref->items).ok),parsed.errors.size());
            }
            CHECK(ref && r.saved && !r.selected && r.discovery == Discovery::none);
            CHECK(r.preview.placements == 0 && r.metrics.commits == 0);
            CHECK(r.metrics.requests == (id == 0 ? 0 : id == 3 ? 1 : 2));
            CHECK(io::layoutJson(p,ref->items) == r.saved->bytes && ref->length == r.saved->layout.length);
            if (arm == Mode::contact) save("fallback"+std::to_string(id),input,r);
        }
        ++id;
    }
    auto p = io::parseProblem(R"({"L":5,"W":8,"pieces":[{"id":"1","radius":9,"quantity":2}]})");
    Kinds ks(p);
    NfpCache c(ks);
    auto r = construct(p,c,1,in2,mode(Mode::contact));
    CHECK(r.status == Status::exhausted && !r.saved);
    std::printf("Fallback two-type, rectangles, 65 mm partner and 62 mm disk, impossible PASS\n");
}

std::atomic<bool> interrupted{false};
Stage at;
bool fault;
void inject(Stage s) {
    if (s != at) return;
    if (fault) throw std::runtime_error("injected");
    interrupted = true;
}
void interruptions() {
    auto p = io::parseProblem(pocket());
    Kinds ks(p);
    NfpCache cache(ks);
    const auto owned = construct(p,cache,1,in2,mode(Mode::contact));
    CHECK(owned.saved);
    const auto bytes = owned.saved->bytes;
    for (auto stage : {Stage::start,Stage::place,Stage::placed,Stage::discovery,Stage::nfp,
                       Stage::sampled,Stage::check,Stage::replay,Stage::insert,Stage::inserted,
                       Stage::residual,Stage::certify,Stage::serialized,Stage::finish}) {
        at = stage;
        for (bool error : {false,true}) {
            fault = error;
            interrupted = false;
            Deadline dl;
            dl.cancel = &interrupted;
            auto r = construct(p,cache,1,in2,{dl,inject,Mode::contact});
            CHECK(!r.saved && r.status == (error ? Status::error : Status::cancelled));
            if (stage >= Stage::discovery && stage <= Stage::check)
                CHECK(r.discovery == Discovery::searching);
            CHECK(owned.saved->bytes == bytes && io::layoutJson(p,owned.saved->layout.items) == bytes);
        }
    }
    auto warm = construct(p,cache,1,in2,mode(Mode::contact));
    CHECK(warm.saved && warm.saved->bytes == bytes && warm.metrics.misses == 0);
    CHECK(warm.selected && warm.selected->b == owned.selected->b);
    auto corrupt = *owned.saved;
    corrupt.layout.items.back().setId = 2;
    corrupt.bytes.clear();
    rejects([&]{ certify(p,1,corrupt,{}); },Status::certification);
    CHECK(corrupt.bytes.empty());
    std::printf("Faults 14 stages x cancellation/exception, retained bytes, warm replay, bad labels PASS\n");
}

void stress() {
    Paths64 loops(9);
    for (int i=0; i<9; ++i)
        for (int j=0; j<257; ++j) loops[i].emplace_back(i,j);
    Metrics cap;
    int seen = 0;
    for (int pair=0; pair<16; ++pair)
        sampleOffsets(loops,cap,{},[&](const Point64& q) {
            CHECK(q.x == seen%8 && q.y == (seen%128/8)*257/16);
            ++seen;
        });
    CHECK(seen == 2048 && cap.visits == 2048 && cap.maxVisits == 128 &&
          cap.maxLoops == 8 && cap.omittedLoops == 16 && cap.omittedVertices == 16*8*(257-16));
    std::ostringstream input;
    input << R"({"L":1000,"W":1000,"pieces":[)";
    for (int i = 0; i < 30; ++i) {
        int w = 40-i;
        input << (i ? "," : "") << R"({"id":")" << i << R"(","quantity":)" << (i<10 ? 2 : 1)
              << R"(,"vertices":[[0,0],[)" << w << ",0],[" << w << ",10],[0,10]]}";
    }
    input << "]}";
    auto p = io::parseProblem(input.str());
    Kinds ks(p);
    NfpCache cache(ks);
    auto r = construct(p,cache,11,{},mode(Mode::contact));
    telemetry("stress",r,cache);
    CHECK(r.saved && r.sequence.size() == 440 && p.types.size() == 30 && p.perSet == 40);
    CHECK(r.metrics.types == 4 && r.metrics.omittedTypes == 24 && r.metrics.requests == 16);
    save("stress",input.str(),r);

    std::ostringstream ring;
    ring << R"({"L":200,"W":200,"pieces":[{"id":"p","quantity":1,"vertices":[)";
    for (int i = 0; i < 256; ++i) {
        const int j = i%64, x[] = {j,64,64-j,0}, y[] = {0,j,64,64-j};
        ring << (i ? ",[" : "[") << 100000+x[i/64] << "," << 100000+y[i/64] << "]";
    }
    ring << "]}]}";
    auto q = io::parseProblem(ring.str());
    Kinds k(q);
    NfpCache c(k);
    auto result = construct(q,c,1,{},mode(Mode::contact));
    CHECK(q.types[0].P.size() == 256);
    save("ring",ring.str(),result);
    const geom::Ring cavity{{0,0},{100,0},{100,100},{55,100},{55,80},{80,80},
                             {80,20},{20,20},{20,80},{45,80},{45,100},{0,100}};
    for (double w : {30.,55.}) {
        const auto nfp = computeNfp(toPath64(cavity),toPath64({{0,0},{w,0},{w,w},{0,w}}));
        int holes = 0;
        for (const auto& loop : nfp.loops) holes += Clipper2Lib::Area(loop)<0;
        CHECK(holes == (w == 30 ? 1 : 0));
    }
    std::printf("Stress 440, 30 types, 256 vertices, offset 100000, retained/dropped holes PASS\n");
}

void identity() {
    const auto p = io::parseProblem(R"({"L":250,"W":180,"pieces":[
        {"id":"0","quantity":1,"vertices":[[0,0],[20,0],[20,20],[0,20]]},
        {"id":"1","quantity":1,"vertices":[[0,0],[20,0],[20,20],[10,15],[0,20]]},
        {"id":"2","quantity":1,"vertices":[[0,0],[20,0],[20,20],[0,19.99999]]}]})");
    Kinds ks(p);
    // The exact square and almost-square retain all registered identities.
    for (int t : {0,1,2}) {
        const auto& ids = ks.policyKinds(t,0);
        Pose x{{t,0},ids[0],550000,550000}, y{{t,0},ids[1],550000,550000};
        CHECK(!(x == y));
        CHECK(gridPose(ks,0,x.token,world(ks,0,x)) == x);
        CHECK(gridPose(ks,0,y.token,world(ks,0,y)) == y);
        const auto& b = ks[x.kind].origBox;
        CHECK(b.x1-b.x0 == 20 && b.y1-b.y0 == 20);
        auto z = x;
        z.x++;
        CHECK(!(x == z) && world(ks,0,x).p != world(ks,0,z).p);
    }
    CHECK(p.types[0].area != p.types[1].area);
    std::ostringstream input;
    input << std::setprecision(15) << R"({"L":300,"W":200,"pieces":[)";
    const double angle = 17*std::acos(-1.)/180;
    for (int i=0; i<3; ++i) {
        input << (i ? "," : "") << R"({"id":")" << i << R"(","quantity":)" << (i ? 1 : 2)
              << R"(,"vertices":[)";
        double w = 60-10*i;
        int j = 0;
        for (auto v : geom::rotated({{0,0},{w,0},{w,15},{0,15}},angle))
            input << (j++ ? ",[" : "[") << v.x << "," << v.y << "]";
        input << "]}";
    }
    input << "]}";
    auto q = io::parseProblem(input.str());
    Kinds kinds(q);
    for (int policy : {2,3}) {
        NfpCache c(kinds);
        auto r = construct(q,c,1,{policy},mode(Mode::contact));
        CHECK(r.saved && r.metrics.requests > 0);
        for (const auto& pl : r.saved->layout.items)
            CHECK(std::abs(std::sin(2*pl.theta)) > 0.1 && kinds.find(pl.type,pl.theta) >= 0);
        save("angle"+std::to_string(policy),input.str(),r);
    }
    std::printf("Same box, exact/uncertain symmetry, adjacent positions, 17 degrees Hull4/Mbr4 PASS\n");
}

void numeric() {
    const std::string input = R"({"L":30,"W":10,"pieces":[{"id":"z","quantity":2,"radius":5}]})";
    auto p = io::parseProblem(input);
    for (double gap : {0.,0.999998,0.999999,0.9999995,1.,1.0001,1.0002}) {
        std::vector<validate::Placement> v{{0,0,{5,5},1},{0,0,{15+gap,5},1}};
        const auto rep = validate::check(p,v);
        const double represented = (io::round12(15+gap)-5)-10;
        CHECK(rep.ok == (represented >= validate::kGapReq));
        std::printf("gap=%.7f represented=%.17g accepted=%d\n",gap,represented,int(rep.ok));
    }
    for (double dx : {0.,-5e-10,-5e-7,-2e-6}) {
        std::vector<validate::Placement> v{{0,0,{5+dx,5},1},{0,0,{18,5},1}};
        CHECK(validate::check(p,v).ok == (dx >= -validate::kBoundsTol));
    }
    Kinds ks(p);
    NfpCache c(ks);
    auto malformed = p;
    malformed.types[0].radius = std::numeric_limits<double>::infinity();
    CHECK(construct(malformed,c,1,{}).status == Status::error);
    auto q = io::parseProblem(pocket());
    Kinds kq(q);
    NfpCache cq(kq);
    q.types[0].P[0].x = std::numeric_limits<double>::quiet_NaN();
    CHECK(construct(q,cq,1,{}).status == Status::error);
    for (const char* bad : {R"({"L":10,"W":10,"pieces":[{"id":"1","quantity":1,"radius":1e500}]})",
                            R"({"L":10,"W":10,"pieces":[{"id":"1","quantity":1,"vertices":[[0,0],[1,0],[2,0]]}]})"}) {
        bool rejected = false;
        try { io::parseProblem(bad); } catch (const io::InputError&) { rejected = true; }
        CHECK(rejected);
    }
    for (const char* vertices : {"[[100,0],[0,0],[10,100],[100,100]]",
                                 "[[0,0],[200,0],[180,200],[0,200]]",
                                 "[[100,0],[90,100],[0,100],[0,0]]"}) {
        auto t = io::parseProblem(R"({"L":300,"W":300,"pieces":[{"id":"0","quantity":1,
            "vertices":[[0,0],[100,0],[90,100],[0,100]]}]})");
        const auto bytes = std::string(R"({"placements":[{"piece_id":"0","set_id":1,"vertices":)") + vertices + "}]}";
        CHECK(!io::parseLayout(t,bytes).errors.empty());
    }
    std::printf("Numerical gaps, bounds, malformed, nonfinite and rigid rejection PASS\n");
}
}  // namespace

int main(int argc, char** argv) {
    try {
        if (argc == 2) {
            exports = argv[1];
            CHECK(std::filesystem::create_directory(exports));
        }
        parity();
        discoveryTests();
        positive("square",pocket(),1);
        positive("rotated",pocket(false,true),1);
        positive("circle",pocket(true),1);
        positive("multi",pocket(),2);
        fallback();
        interruptions();
        stress();
        identity();
        numeric();
        std::printf("PASS %d assertions\n", checks);
    } catch (const std::exception& e) {
        std::fprintf(stderr, "FAIL %s\n", e.what());
        return 1;
    } catch (...) {
        std::fprintf(stderr, "FAIL unexpected exception\n");
        return 1;
    }
}
