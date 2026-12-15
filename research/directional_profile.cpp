// D2-P0 isolated baseline driver.

#include "directional_profile.hpp"
#include "opt/explore.hpp"
#include "place/blf.hpp"
#include <nlohmann/json.hpp>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <cstring>
#define WIN32_LEAN_AND_MEAN
#ifndef NOMINMAX
#define NOMINMAX
#endif
#include <windows.h>

namespace {
using namespace p0;
using namespace std::chrono_literals;
using Path=std::filesystem::path;
using J=nlohmann::json;
using Layout=std::vector<validate::Placement>;
void save(const Path& file,const J& j) {
    std::ofstream f;
    f.exceptions(std::ios::badbit|std::ios::failbit);
    f.open(file,std::ios::binary);
    f<<j.dump()<<'\n';
    f.close();
}
void require(bool ok,const char* why) {
    if(!ok) throw std::runtime_error(why);
}
double cpuMs() {
    FILETIME a,b,k,u;
    require(GetThreadTimes(GetCurrentThread(),&a,&b,&k,&u),"thread time");
    auto count=[](FILETIME t) { return (uint64_t(t.dwHighDateTime)<<32)+t.dwLowDateTime; };
    return (count(k)+count(u))*.0001;
}
J describe(const Snapshot& a) {
    J poses=J::array(),best=J::array(),w=J::array();
    for(auto x:a.items) poses.push_back({x.type,x.theta,x.p.x,x.p.y});
    for(auto x:a.best) best.push_back({x.theta,x.p.x,x.p.y});
    for(auto x:a.weights) w.push_back({x.i,x.j,x.w});
    const char* types[]={"early","near","stagnating"};
    return {{"category",types[a.kind]},{"call",a.call},{"iteration",a.iteration},
        {"move",a.move},{"index",a.index},{"selected",a.selected},{"order",a.order},
        {"policy",a.policy},{"nMax",a.nMax},{"strikes",a.strikes},{"noImp",a.noImp},
        {"improved",a.improved},{"evals",a.evals},{"pairs",a.pairs},{"rng",a.rng},
        {"Lc",a.Lc},{"W",a.W},{"overlap",a.z},{"bestOverlap",a.zbest},
        {"poses",std::move(poses)},{"bestPoses",std::move(best)},{"weights",std::move(w)},
        {"F0",a.initial},{"V0",a.result},{"after",{a.after.theta,a.after.p.x,a.after.p.y}},
        {"rngAfter",a.rngAfter},{"evalsAfter",a.evalsAfter}};
}
J phaseLog(const Phase& x) {
    return {{"inclusiveMs",x.inclusive},{"count",x.count},{"exits",x.exits},
        {"samples",x.samples},{"returned",x.neighbours},{"tests",x.tests},{"hits",x.hits},
        {"sampleMs",{{"translation",x.transform},{"grid",x.grid},{"collision",x.collision},
                     {"penalty",x.penalty},{"evalOther",x.other},{"between",x.gap}}}};
}
J observationLog(const Observations& o) {
    return {{"moves",o.moves},{"failed",o.failed},{"negligible",o.negligible},
            {"positive",o.positive},{"zero",o.zero},{"sample",phaseLog(o.phases[0])},
            {"refine",phaseLog(o.phases[1])},{"commitMs",o.change},{"weightMs",o.weights},
            {"loadMs",o.load},{"restoreMs",o.restore},{"angleTableMs",o.rotation},
            {"captureMs",o.observation}};
}

// Shared lightweight checkpoints let the ordinary control retain the original
// object code. Control::stop polls before the next move in both builds.
struct Mark {
    long long moves,iters,calls,evals,pairs;
    uint64_t rng,hash;
    double length,overlap,wall,cpu;
};
uint64_t fingerprint(const opt::State& s) {
    uint64_t h=14695981039346656037ULL;
    auto add=[&](double x) {
        uint64_t v;
        std::memcpy(&v,&x,sizeof v);
        h=(h^v)*1099511628211ULL;
    };
    for(int i=0;i<s.size();++i) {
        auto& a=s.item(i);
        add(a.rs.type); add(a.rs.theta); add(a.p.x); add(a.p.y);
    }
    return h;
}
bool valid(const io::Problem& p,Layout l,int target,double length) {
    if(target<=0 || p.perSet*target!=static_cast<long long>(l.size())) return false;
    std::vector<long long> qty(p.types.size());
    for(auto& a:l) ++qty.at(a.type);
    for(size_t i=0;i<qty.size();++i) if(qty[i]!=p.types[i].quantity*1LL*target) return false;
    place::assignSets(p,l);
    auto domain=p;
    domain.L=length;
    auto v=validate::check(domain,l);
    return v.ok && v.sets==target && std::abs(place::usedLength(p,l)-length)<=1e-7;
}
void replayProbe(opt::State& s,const Snapshot& a,const J& expected,J& log) {
    require(describe(a).dump()==expected.dump(),"snapshot/V0 mismatch");
    auto before=fingerprint(s);
    auto evals=s.evals;
    auto pairs=s.pairCount();
    auto z=s.overlap();
    auto countInactive=0;
    for(const auto& w:a.weights) {
        // Before the move, including the selected occurrence's original geometry.
        auto world=[&](int i) {
            auto& x=a.items[i];
            return collide::placed(s.problem().types[x.type].col,x.theta,x.p);
        };
        if(!collide::collide(world(w.i),world(w.j))) ++countInactive;
    }
    const auto checkWeights=[&] {
        auto w=weights(s);
        require(w.size()==a.weights.size(),"weight count");
        for(size_t k=0;k<w.size();++k)
            require(w[k].i==a.weights[k].i && w[k].j==a.weights[k].j &&
                    w[k].w==a.weights[k].w,"probe changed weight");
    };
    for(int i=0;i<s.size();++i) if(i!=a.selected) {
        auto& x=a.items[i];
        require(x.type==s.item(i).rs.type && x.theta==s.item(i).rs.theta &&
                x.p==s.item(i).p,"V0 moved a neighbour");
    }
    checkWeights();
    require(a.initial>0,"nonpositive entry");
    auto result=probe(s,a);
    checkWeights();
    require(before==fingerprint(s) && s.evals==evals && pairs==s.pairCount() &&
            z==s.overlap() && describe(a).dump()==expected.dump(),"probe mutated replay state");
    const auto gain=(result.v0-result.best)/result.initial;
    log.push_back({{"category",expected.at("category")},{"call",a.call},{"iteration",a.iteration},
        {"move",a.move},{"selected",a.selected},{"pairs",a.pairs},{"weights",a.weights.size()},
        {"inactiveWeights",countInactive},{"F0",result.initial},{"V0",result.v0},
        {"probe",result.best},{"gain",gain},{"v0Improved",a.result<a.initial},
        {"v0Zero",a.result==0},{"probeZero",result.best==0},
        {"miss",result.complete && result.best<result.v0 && !agrees(result.best,result.v0)},
        {"material",result.complete && gain>=.05},{"q",{result.q.x,result.q.y}},
        {"complete",result.complete},{"positions",result.count},{"probeMs",result.elapsed}});
}

void execute(const Path& input,const Path& startPath,const Path& dest,const Path& from) {
    const bool replay=!from.empty();
#ifdef DIRECTIONAL_OBSERVE
    const bool observed=true;
#else
    const bool observed=false;
#endif
    require(observed || !replay,"control has no probe mode");
    auto setup=Clock::now();
    auto p=io::readProblem(input.string());
    auto start=J::parse(io::readFile(startPath.string()));
    int target=start.at("target"),policy=start.at("policy");
    double length=start.at("length");
    Layout l;
    for(const auto& a:start.at("poses"))
        l.push_back({a.at(0),a.at(1),{a.at(2),a.at(3)}});
    auto check=Clock::now();
    require(length>p.L && valid(p,l,target,length),"invalid frozen start");
    double startCheck=ms(check);
    std::vector<J> expected;
    if(replay) {
        int n=J::parse(io::readFile((from/"result.json").string())).at("snapshots");
        require(n>0 && n<=3,"unexpected entry count");
        for(int k=0;k<n;++k)
            expected.push_back(J::parse(io::readFile((from/("entry"+std::to_string(k)+".json")).string())));
    }
    J probes=J::array();
    std::vector<Snapshot> entries;
    entries.reserve(3);
    Observations obs;
    opt::Control ctl;
    double offlineMs=0;
    obs.completed=[&](opt::State& s,const Snapshot& a) {
        require(entries.size()<3,"capture cap");
        if(replay) {
            auto offline=Clock::now();
            replayProbe(s,a,expected.at(entries.size()),probes);
            auto spent=Clock::now()-offline;
            offlineMs+=std::chrono::duration<double,std::milli>(spent).count();
            ctl.dl.end+=spent; // offline verification has its own clock, never in measured arms
        }
        entries.push_back(a);
    };
    opt::Params par;
    opt::Rng rng(1);
    opt::ExploreStats stats;
    opt::ExploreHooks hooks;
    std::vector<Mark> marks;
    marks.reserve(1024);
    auto& sep=stats.sep;
    double setupMs=ms(setup);
    auto begin=Clock::now();
    auto cpu0=cpuMs();
    ctl.dl=place::Deadline::at(begin+2900ms);
    if(observed) active=&obs;
    opt::State s(p,policy);
    long long last=-1;
    auto mark=[&] {
        marks.push_back({sep.moves,sep.iters,sep.calls,s.evals,s.pairCount(),rng.s,
                         fingerprint(s),s.Lc(),s.overlap(),ms(begin),cpuMs()-cpu0});
        last=sep.moves;
    };
    ctl.abort=[&] {
        if(replay) return entries.size()==expected.size();
        if(sep.calls && last!=sep.moves && sep.moves%32==0) mark();
        return false;
    };
    auto answer=opt::explore(s,l,par,rng,ctl,hooks,&stats);
    auto elapsed=ms(begin);
    auto cpu=cpuMs()-cpu0;
    active=nullptr;
    if(replay) require(entries.size()==expected.size(),"incomplete prefix replay");
    if(answer && !replay && last!=sep.moves) mark();
    require(!observed || (obs.moves==sep.moves && s.evals==obs.phases[0].count+obs.phases[1].count),
            "missing observations");
    // Check final retained geometry separately so a slow validator cannot extend search.
    auto validation=Clock::now();
    bool clear=s.pairCount()==0;
    bool checked=clear && valid(p,s.placements(),target,s.usedLength());
    double validationMs=ms(validation);
    require(!clear || checked,"final geometry invalid");
    J prefix=J::array();
    for(auto& m:marks) prefix.push_back({{"moves",m.moves},{"iters",m.iters},{"calls",m.calls},
        {"evals",m.evals},{"pairs",m.pairs},{"rng",m.rng},{"poseHash",m.hash},{"Lc",m.length},
        {"overlap",m.overlap},{"wallMs",m.wall},{"cpuMs",m.cpu}});
    if(!replay) for(size_t k=0;k<entries.size();++k)
        save(dest/("entry"+std::to_string(k)+".json"),describe(entries[k]));
    J result={{"input",input.string()},{"source",startPath.string()},{"mode",replay?"replay":observed?"profile":"control"},
        {"seed",1},{"target",target},{"policy",policy},{"length",length},{"setupMs",setupMs},
        {"startValidationMs",startCheck},{"finalValidationMs",validationMs},{"finalChecked",checked},
        {"elapsedMs",elapsed},{"offlineMs",offlineMs},{"searchMs",elapsed-offlineMs},
        {"overrunMs",std::max(0.,elapsed-offlineMs-3000)},{"threadCpuMs",cpu},
        {"moves",sep.moves},{"evals",s.evals},{"iters",sep.iters},{"calls",sep.calls},
        {"feasible",sep.feasible},{"finalPairs",s.pairCount()},{"prefix",std::move(prefix)},
        {"snapshots",entries.size()},{"probes",std::move(probes)}};
    if(observed && !replay) result["observations"]=observationLog(obs);
    save(dest/"result.json",result);
}
} // namespace

int main(int argc,char** argv) {
    try {
        require(argc==4 || argc==5,"INPUT SELECTED DEST [RECORDED_DIR]");
        require(std::filesystem::create_directory(argv[3]),"output already exists");
        execute(argv[1],argv[2],argv[3],argc==5?Path(argv[4]):Path());
        return 0;
    } catch(const std::exception& e) {
        std::cerr<<e.what()<<"\n";
        return 1;
    }
}
