// Isolated D1-A capture and matched component harness.

#include <algorithm>
#include <chrono>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <nlohmann/json.hpp>
#include "io/layout.hpp"
#include "opt/explore.hpp"
#include "opt/joint_compact.hpp"

namespace {
using namespace std::chrono_literals;
using Clock = place::Deadline::Clock;
using Time = Clock::time_point;
using json = nlohmann::json;
using joint::Layout;
using Path = std::filesystem::path;
double ms(Time start, Time stop=Clock::now()) {
    return std::chrono::duration<double,std::milli>(stop-start).count();
}
void save(const Path& path,const std::string& data) {
    std::ofstream out;
    out.exceptions(std::ios::badbit|std::ios::failbit);
    out.open(path,std::ios::binary);
    out<<data;
    out.close();
}
struct Start {
    int target=0, policy=0, variant=-1, seq=0;
    double construction=0, length=0;
    Layout items;
};

void writeStart(const io::Problem& p,const Start& s,const Path& dir,std::string name) {
    json poses=json::array();
    for (auto& a:s.items) poses.push_back({a.type,a.theta,a.p.x,a.p.y});
    json j={{"policy",s.policy},{"variant",s.variant},{"target",s.target},{"sequence",s.seq},
            {"construction",s.construction},{"length",s.length},{"poses",poses}};
    save(dir/(name+".pose.json"),j.dump()+"\n");
    save(dir/(name+".layout.json"),io::layoutJson(p,s.items));
}
Start readStart(const io::Problem& p,const std::string& file) {
    json j=json::parse(io::readFile(file));
    Start s{j.at("target"),j.at("policy"),j.at("variant"),j.at("sequence"),
            j.at("construction"),j.at("length"),{}};
    for (const auto& a:j.at("poses"))
        s.items.push_back({a.at(0),a.at(1),{a.at(2),a.at(3)}});
    // Check multiplicities before calling assignSets, including on damaged files.
    std::vector<long long> counts(p.types.size());
    for (auto& a:s.items) ++counts.at(a.type);
    for (size_t i=0;i<counts.size();++i)
        if (counts[i]!=p.types[i].quantity*1LL*s.target) throw std::runtime_error("snapshot count");
    place::assignSets(p,s.items);
    if (s.policy<0 || s.policy>=4 || !(s.length>p.L) ||
        !joint::validStrip(p,s.items,s.target,s.length) ||
        std::abs(place::usedLength(p,s.items)-s.length)>1e-7)
        throw std::runtime_error("snapshot does not validate");
    return s;
}

Start construct(const io::Problem& p,Time origin,json& log) {
    place::Kinds kinds(p);
    place::NfpCache cache(kinds);
    auto port=place::runPortfolio(p,cache,2,1,place::Deadline::at(origin+12s-5ms));
    log["portfolioMs"]=ms(origin);
    log["n0"]=port.n;
    if (port.n<=0 || !validate::check(p,port.best.items).ok)
        throw std::runtime_error("missing valid construction incumbent");
    Start best;
    const int n=port.n+1;
    for (auto& v:port.variants) {
        json line={{"variant",v.variant},{"n",v.res.n},{"cut",v.res.cut},{"ran",v.ran},{"error",v.error}};
        auto f=v.res.strips.find(n);
        if (f!=v.res.strips.end()) {
            Layout l=f->second.items;
            place::assignSets(p,l);
            double length=place::usedLength(p,l);
            bool valid=joint::validStrip(p,l,n,length);
            opt::State scratch(p,v.cfg.policy);
            scratch.load(l,3*p.L);
            line["length"]=length;
            line["original"]=valid;
            line["proxyPairs"]=scratch.pairCount();
            if (length>p.L && valid && !scratch.pairCount() && (!best.target || length<best.length))
                best={n,v.cfg.policy,v.variant,0,length,length,std::move(l)};
        }
        log["variants"].push_back(line);
    }
    if (!best.target) throw std::runtime_error("missing valid n0+1 strip");
    return best;
}

json measure(const joint::Result& r,const io::Problem& p,const Start& start) {
    return {{"status",r.status},{"movableIds",r.movable},{"frozen",start.items.size()-r.movable.size()},
        {"frontier",r.frontier},{"covered",r.covered},{"frozenRight",r.frozenRight},
        {"frozenBlocksGain",r.frozenRight>start.length-.01},{"frozenBlocksSheet",r.frozenRight>p.L},
        {"capBlocksSheet",r.movableRight-joint::shiftLimit>p.L},{"lower",r.lower},
        {"maxReduction",start.length-r.lower},{"wallSlack",r.wallSlack},{"sheetBlocked",r.lower>p.L},
        {"pairs",r.pairs},{"directedEdges",r.edges},{"frozenLimits",r.frozenLimits},
        {"checks",r.work.checks},{"events",r.work.events},{"ambiguous",r.work.ambiguous},
        {"graphVerified",r.graphVerified},{"graphLength",r.graphVerified?json(r.graphLength):json(nullptr)},
        {"shifts",r.shifts},{"selectionMs",r.selectionMs},{"geometryMs",r.geometryMs},
        {"graphMs",r.graphMs},{"reconstructionMs",r.reconstructionMs},{"validationMs",r.validationMs},
        {"original",r.originalChecked?json(r.originalValid):json(nullptr)},
        {"proxy",r.proxyChecked?json(r.proxyValid):json(nullptr)}};
}

// Keep the common incumbent independently of the transient GLS state.
// During capture keep the strict minimum overlength prefix as well.
void run(const io::Problem& p,const Start& start,const Path& dir,const std::string& mode,
         Time origin,json& log) {
    bool capture=mode=="capture", treatment=mode=="treatment";
    Start best=start, selected=start, direct;
    joint::Result r;
    json trace=json::array();
    double crossing=-1, d1Ms=0, prepMs=0, validationMs=0;
    int sequence=0, rejected=0, late=0;
    const Time begin=Clock::now();
    const Time hard=capture?std::min(origin+57500ms,begin+45500ms):begin+1s;
    // A symmetric polling reserve accounts for non-interruptible native calls.
    opt::Control ctl;
    ctl.dl=place::Deadline::at(hard-(capture?10ms:5ms));
    if (treatment) {
        opt::Control local;
        local.dl=place::Deadline::at(std::min(ctl.dl.end,begin+99ms));
        {
            opt::State retained(p,start.policy);
            retained.load(start.items,3*p.L);
            prepMs=ms(begin);
            r=joint::compact(retained,start.target,local);
        }
        if (!r.accepted.empty() && !local.stop()) {
            direct=start;
            direct.length=r.candidateLength;
            direct.items=std::move(r.accepted);
            best=direct;
        }
        d1Ms=ms(begin);
        if (d1Ms>100 || (r.status=="accepted" && direct.items.empty())) {
            best=start;
            direct={};
            r.status="d1_timeout";
        }
        if (best.length<=p.L) crossing=d1Ms;
    }
    const double beforeGls=best.length;
    auto glsStart=Clock::now();
    opt::State s(p,start.policy);
    opt::Rng rng(1);
    opt::Params params;
    opt::ExploreStats stats;
    opt::ExploreHooks hooks;
    double loadedMs=-1;
    hooks.onFeasible=[&](const opt::State& state,double length) {
        auto at=Clock::now();
        if (loadedMs<0) loadedMs=ms(glsStart,at);
        ++sequence;
        // The first hook echoes the already checked input. Equivalent or
        // longer lengths cannot beat a validated earlier incumbent.
        std::string status="retained";
        if (length<best.length) {
            auto l=state.placements();
            place::assignSets(p,l);
            bool valid=joint::validStrip(p,l,start.target,length) &&
                std::abs(place::usedLength(p,l)-length)<=1e-7;
            auto end=Clock::now();
            validationMs+=ms(at,end);
            if (end>hard) { ++late; status="late_validation"; }
            else if (!valid || state.pairCount()) {
                ++rejected;
                status=valid?"proxy_conflict":"original_invalid";
            } else {
                status="validated";
                best.items=std::move(l);
                best.length=length;
                best.seq=sequence;
                if (length<=p.L && crossing<0) crossing=ms(begin,end);
                if (capture && crossing<0 && length<selected.length) selected=best;
            }
        }
        trace.push_back({{"seq",sequence},{"length",length},{"atMs",ms(begin,at)},
                         {"doneMs",ms(begin)},{"status",status}});
    };
    auto seed=best.items; // explore may still use its start while the hook updates best
    if (!ctl.stop()) opt::explore(s,seed,params,rng,ctl,hooks,&stats);
    auto stop=Clock::now();
    log["searchMs"]=ms(begin,stop);
    log["parentElapsedMs"]=ms(origin,stop);
    log["budgetMs"]=ms(begin,hard);
    log["overrunMs"]=std::max(0.,ms(hard,stop));
    log["gls"]={{"wallMs",ms(glsStart,stop)},{"initThroughFirstHookMs",loadedMs},
        {"validationMs",validationMs},{"late",late},{"rejected",rejected},{"evals",s.evals},
        {"shrinkOk",stats.shrinkOk},{"shrinkFail",stats.shrinkFail},{"disrupts",stats.disrupts},
        {"disruptOk",stats.disruptOk},{"iters",stats.sep.iters},{"moves",stats.sep.moves},
        {"calls",stats.sep.calls},{"feasible",stats.sep.feasible}};
    log["hooks"]=std::move(trace);
    log["crossingMs"]=crossing<0?json(nullptr):json(crossing);
    log["target"]=start.target;
    log["variant"]=start.variant;
    log["policy"]=start.policy;
    log["pieces"]=start.items.size();
    log["construction"]=start.construction;
    log["start"]=start.length;
    log["startResidual"]=std::max(0.,start.length-p.L);
    log["beforeGls"]=beforeGls;
    log["best"]=best.length;
    log["residual"]=std::max(0.,best.length-p.L);
    if (treatment) {
        auto j=measure(r,p,start);
        j["totalMs"]=d1Ms;
        j["initMs"]=prepMs;
        j["adopted"]=!direct.items.empty();
        log["d1"]=std::move(j);
        if (!direct.items.empty()) writeStart(p,direct,dir,"direct");
    }
    if (capture) {
        log["selected"]=selected.length;
        log["sequence"]=selected.seq;
        writeStart(p,start,dir,"initial");
        writeStart(p,selected,dir,"selected");
    }
    writeStart(p,best,dir,"best");
}
} // namespace

int main(int argc,char** argv) {
    auto origin=Clock::now();
    json log;
    Path dir;
    try {
        if (argc<2) throw std::runtime_error("missing mode");
        std::string mode=argv[1];
        if (!((argc==4 && mode=="capture") ||
              (argc==5 && (mode=="control" || mode=="treatment"))))
            throw std::runtime_error("capture INPUT DIR | control|treatment INPUT SNAPSHOT DIR");
        Path requested=argv[argc-1];
        if (!std::filesystem::create_directory(requested)) throw std::runtime_error("output exists");
        dir=requested;
        auto p=io::readProblem(argv[2]);
        log={{"mode",mode},{"input",argv[2]},{"L",p.L},{"W",p.W},{"seed",1},{"searchWorkers",1}};
        auto start=mode=="capture"?construct(p,origin,log):readStart(p,argv[3]);
        log["setupMs"]=ms(origin);
        run(p,start,dir,mode,origin,log);
        log["throughExportsMs"]=ms(origin);
        save(dir/"result.json",log.dump(2)+"\n");
        return 0;
    } catch (const std::exception& e) {
        std::cerr<<e.what()<<"\n";
        if (!dir.empty()) {
            log["error"]=e.what();
            save(dir/"failure.json",log.dump(2)+"\n");
        }
        return 1;
    }
}
