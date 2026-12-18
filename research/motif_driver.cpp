// D3-M1-B0. Single process, single fixed target. No portfolio searchN or GLS.
#define NOMINMAX
#include <windows.h>
#include <psapi.h>
#include "motif.hpp"
#include "io/layout.hpp"
#include "place/portfolio.hpp"
#include <nlohmann/json.hpp>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <limits>

using namespace place;
using namespace place::motif;
using Clock = Deadline::Clock;
using Json = nlohmann::json;
using namespace std::chrono_literals;
namespace fs = std::filesystem;

namespace {
double elapsed(Clock::time_point t) {
    return std::chrono::duration<double>(Clock::now()-t).count();
}
double cpu() {
    FILETIME creation, end, kernel, user;
    if (!GetProcessTimes(GetCurrentProcess(), &creation, &end, &kernel, &user))
        throw std::runtime_error("process time");
    auto ticks = [](FILETIME f) { return (uint64_t(f.dwHighDateTime)<<32) + f.dwLowDateTime; };
    return (ticks(kernel)+ticks(user))*1e-7;
}
size_t peak() {
    PROCESS_MEMORY_COUNTERS info{};
    if (!GetProcessMemoryInfo(GetCurrentProcess(), &info, sizeof(info))) throw std::runtime_error("peak");
    return info.PeakWorkingSetSize;
}

Json pose(Pose p) { return {p.token.type,p.token.serial,p.kind,p.x,p.y}; }
Json order(const Sequence& seq) {
    Json ids = Json::array();
    for (Token t : seq) ids.push_back(int64_t(t.serial)*32 + t.type);
    return ids;
}
Json checks(Checks c) {
    return {c.filter,c.anchorOriginal,c.anchorProxy,c.witnessOriginal,c.witnessProxy};
}
uint64_t draw(uint64_t seed) {
    uint64_t x = seed + 0x9e3779b97f4a7c15ULL;
    x = (x^(x>>30))*0xbf58476d1ce4e5b9ULL;
    x = (x^(x>>27))*0x94d049bb133111ebULL;
    return x^(x>>31);
}

struct Trace {
    char arm;
    int v;
    bool cancel;
    const Kinds& kinds;
    Sequence initial;
    size_t jumped = 0;
    std::vector<size_t> eligible, bounded;
    std::optional<Pose> a, r;
    struct Request { int a,b; bool miss; size_t loops; };
    std::vector<Request> requests;
    std::vector<std::pair<Pose, Checks>> inspected;
    Clock::time_point replay{}, cert{};
    double replaySeconds = 0, jumpSeconds = 0;
    Trace(char arm, int v, bool cancel, const Kinds& kinds)
        : arm(arm), v(v), cancel(cancel), kinds(kinds) {}
};
// tokens() is called inside the private BLF bridge. This observer is installed
// for exactly one call and is never present in the ordinary or Level A binary.
thread_local Trace* current = nullptr;
struct Binding {
    explicit Binding(Trace& t) {
        if (current) throw std::logic_error("nested trace");
        current = &t;
    }
    ~Binding() { current = nullptr; }
};
void stage(Stage s) {
    auto& t = *current;
    if (t.cancel && s == Stage::residual) throw Status::cancelled;
    if (s == Stage::replay) t.replay = Clock::now();
    if (s == Stage::residual && t.replay != Clock::time_point{}) t.replaySeconds = elapsed(t.replay);
    if (s == Stage::certify) t.cert = Clock::now();
}
}  // namespace

namespace place::motif::bench {
void initial(const io::Problem& p, BlfConfig cfg, Sequence& seq) {
    auto& t = *current;
    t.initial = seq;
    if (t.arm != 'U' || seq.size() < 2) return;
    const auto start = Clock::now();
    Metrics m;
    const auto choices = pool(p,cfg,seq,m);
    if (!choices.empty()) {
        t.jumped = choices[draw(1+t.v)%choices.size()];
        std::rotate(seq.begin()+1,seq.begin()+t.jumped,seq.begin()+t.jumped+1);
    }
    t.jumpSeconds = elapsed(start);
}
void eligible(const std::vector<size_t>& v) { current->eligible = v; }
void bounded(const std::vector<size_t>& v) { current->bounded = v; }
void prefix(Pose a, Pose r) { current->a = a; current->r = r; }
void request(int a, int b, bool miss, size_t loops) { current->requests.push_back({a,b,miss,loops}); }
void checked(Pose b, Checks c) { current->inspected.emplace_back(b,c); }
}  // namespace place::motif::bench

namespace {
Json report(const Trace& t, const Result& r, BlfConfig cfg) {
    const auto& m = r.metrics;
    const char* status[] = {"complete","exhausted","cancelled","certification","error"};
    const char* discovery[] = {"skipped","searching","none","selected"};
    Json v = {{"variant",t.v},{"cfg",{cfg.policy,cfg.order,cfg.critRight,cfg.seed}},
        {"status",status[int(r.status)]},{"initial",order(t.initial)},{"order",order(r.sequence)},
        {"eligible",t.eligible},{"short",t.bounded},{"kinds",Json::array()},
        {"discovery",discovery[int(r.discovery)]},{"discovery_s",m.discoverySeconds},
        {"selection_s",t.jumpSeconds},{"replay_s",t.replaySeconds},
        {"attempt_s",r.stats.seconds},{"clip_s",r.stats.clipSeconds+r.preview.clipSeconds},
        {"placements",r.stats.placements+r.preview.placements},{"nfp_s",m.nfpSeconds},
        {"geometry_s",m.geometrySeconds},{"requests",Json::array()},{"misses",m.misses},
        {"checked",Json::array()},{"rejected",m.rejected},{"blocked",m.witnessBlocked},
        {"visits",m.visits},{"omitted_loops",m.omittedLoops},{"omitted_vertices",m.omittedVertices},
        {"max_loops",m.maxLoops},{"max_visits",m.maxVisits},{"max_shortlist",m.maxShortlist},
        {"omitted_types",t.eligible.size()-t.bounded.size()},{"omitted_kinds",m.omittedKinds},
        {"duplicates",m.duplicates},{"filtered",m.filtered},{"trimmed",m.trimmed},
        {"verified",m.verified},{"commits",m.commits},{"proposed",nullptr},{"actual",nullptr},
        {"anchor",nullptr},{"witness",nullptr},{"reproduced",nullptr},{"feasible",nullptr}};
    for (auto i : t.bounded) {
        std::vector<int> ids;
        for (int k : t.kinds.policyKinds(t.initial.at(i).type,cfg.policy))
            if (ids.size()<4 && std::find(ids.begin(),ids.end(),k)==ids.end()) ids.push_back(k);
        v["kinds"].push_back(ids);
    }
    for (auto q : t.requests) v["requests"].push_back({q.a,q.b,q.miss,q.loops});
    for (auto& c : t.inspected) v["checked"].push_back({pose(c.first),checks(c.second)});
    if (t.a) v["anchor"] = pose(*t.a);
    if (t.r) v["witness"] = pose(*t.r);
    const auto index = r.selected ? r.selected->index : t.jumped;
    v["index"] = index;
    v["shift"] = index ? index-1 : 0;
    v["token"] = index ? v["initial"].at(index) : Json(nullptr);
    v["fallback"] = r.status != Status::complete ? "unfinished" :
                    index || t.arm=='G' || t.arm=='P' ? "none" :
                    t.eligible.empty() ? "no_eligible" : "no_contact";
    if (r.selected) {
        v["proposed"] = pose(r.selected->b);
        v["feasible"] = checks(r.selected->checks);
        if (r.saved) v["reproduced"] = r.reproduced;
    }
    if (index && r.saved)
        v["actual"] = pose(gridPose(t.kinds,cfg.policy,r.sequence.at(1),r.saved->layout.items.at(1)));
    return v;
}

// Same extraction rule as L0. Work on a disposable copy of the placements.
std::pair<int,std::string> sheet(const io::Problem& p, const Layout& layout, int n) {
    std::vector<validate::Placement> items;
    std::vector<int> count(p.types.size());
    for (const auto& x : layout.items) {
        if (usedLength(p,{x}) > p.L) continue;
        ++count[x.type];
        items.push_back(x);
    }
    for (size_t t=0; t<count.size(); ++t) n = std::min(n,count[t]/p.types[t].quantity);
    std::fill(count.begin(),count.end(),0);
    items.erase(std::remove_if(items.begin(),items.end(),[&](const auto& x) {
        return ++count[x.type] > n*p.types[x.type].quantity;
    }),items.end());
    assignSets(p,items);
    const auto bytes = io::layoutJson(p,items);
    const auto parsed = io::parseLayout(p,bytes);
    const auto original = validate::check(p,items), reread = validate::check(p,parsed.placements);
    if (!parsed.errors.empty() || !original.ok || !reread.ok || original.sets!=n || reread.sets!=n)
        throw std::runtime_error("sheet certification");
    return {n,bytes};
}

void write(const fs::path& name, const std::string& bytes) {
    std::ofstream f(name,std::ios::binary);
    f.exceptions(std::ios::badbit | std::ios::failbit);
    f << bytes;
    f.close();
    if (io::readFile(name.string())!=bytes) throw std::runtime_error("output readback");
}

int run(Clock::time_point start, char arm, const std::string& input, int n,
        const fs::path& dir, const std::string& operation) {
    if (n<1 || !fs::create_directory(dir)) throw std::invalid_argument("target or destination");
    const bool real = operation=="--approved-b1";
    const int cap = arm=='G' ? 1 : real ? 256 : 10;
    const auto cutoff = Deadline::at(start+10s), limit = Deadline::at(start+11500ms);
    Json log = {{"arm",std::string(1,arm)},{"target",n},{"operation",operation},
                {"workers",1},{"seed",1},{"cap",cap},{"variants",Json::array()}};
    double shortest = std::numeric_limits<double>::infinity();
    int most = -1;
    std::string stripBytes, sheetBytes, failure;
    {
        const auto p = io::readProblem(input);
        Kinds kinds(p);
        NfpCache cache(kinds);
        log["setup_s"] = elapsed(start);
        for (int i=0; i<cap && !cutoff.expired(); ++i) {
            const auto before = Clock::now();
            const auto beforeCpu = cpu();
            const auto beforeNfp = cache.computed();
            const auto cfg = variantConfig(i,1);
            Trace t(arm,i,operation=="--cancel" && i==1,kinds);
            Binding bound(t);
            auto mode = arm=='M' ? Mode::contact : arm=='O' ? Mode::orderOnly : Mode::ordinary;
            const auto r = construct(p,cache,n,cfg,{cutoff,stage,mode,limit});
            auto& v = log["variants"].emplace_back(report(t,r,cfg));
            v["nfp_misses"] = cache.computed()-beforeNfp;
            if (r.status == Status::complete && r.saved) {
                try {
                    const auto& layout = r.saved->layout;
                    const double len = usedLength(p,layout.items);
                    auto [sets,bytes] = sheet(p,layout,n);
                    if (!(len>0 && len<=3*p.L) || ((len<=p.L)!=(sets==n)))
                        throw std::runtime_error("crossing or length");
                    if (limit.expired()) throw std::runtime_error("late certification");
                    v["length"] = len;
                    v["sets"] = sets;
                    v["excess"] = std::max(0.,len-p.L);
                    v["finish_s"] = std::chrono::duration<double>(t.cert-start).count();
                    v["certification_s"] = elapsed(t.cert);
                    v["certified_s"] = elapsed(start);
                    if (most<0) log["first_s"] = v["certified_s"];
                    if (len<shortest) {
                        shortest = len;
                        stripBytes = r.saved->bytes;
                        log["strip_variant"] = i;
                        log["strip_s"] = v["certified_s"];
                    }
                    if (sets>most) {
                        most = sets;
                        sheetBytes = std::move(bytes);
                        log["sheet_variant"] = i;
                        log["sheet_s"] = v["certified_s"];
                    }
                } catch (const std::exception& e) {
                    failure = e.what();
                    v["status"] = "certification";
                }
            } else if (r.status!=Status::cancelled && r.status!=Status::exhausted) {
                failure = v["status"].get<std::string>();
            }
            v["cpu_s"] = cpu()-beforeCpu;
            v["peak_bytes"] = peak();
            v["wall_s"] = elapsed(before);
            v["end_s"] = elapsed(start);
            if (!failure.empty() || r.status==Status::cancelled) break;
        }
        log["search_stop_s"] = elapsed(start);
        log["ceiling"] = arm!='G' && int(log["variants"].size())==cap && !cutoff.expired();
        log["nfp_count"] = cache.computed();
        log["nfp_compute_s"] = cache.computeSeconds();
        log["nfp_vertices"] = cache.totalVertices();
    }
    if (most>=0) {
        write(dir/"strip.json",stripBytes);
        write(dir/"sheet.json",sheetBytes);
        log["length"] = shortest;
        log["sets"] = most;
    }
    if (limit.expired()) failure = "late export";
    log["failure"] = failure;
    log["cpu_s"] = cpu();
    log["internal_s"] = elapsed(start);
    write(dir/"result.json",log.dump());
    std::cout << Json{{"reported_s",elapsed(start)},{"cpu_s",cpu()}}.dump() << std::endl;
    return failure.empty() && !limit.expired() ? 0 : 3;
}
}  // namespace

int main(int argc,char** argv) {
    const auto start = Clock::now();
    try {
        if (argc!=6) throw std::invalid_argument("operation arm input target destination");
        const std::string op(argv[1]), arm(argv[2]);
        if (arm.size()!=1 || std::string("GPUOM").find(arm)==std::string::npos ||
            (op!="--approved-b1" && op!="--fixture" && op!="--cancel"))
            throw std::invalid_argument("operation or arm");
        return run(start,arm[0],argv[3],std::stoi(argv[4]),argv[5],op);
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 2;
    }
}
