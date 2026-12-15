// D2-P1 offline observations. No computed bound is returned to the solver.

#include "directional_profile.hpp"
#include "opt/explore.hpp"
#include <nlohmann/json.hpp>
#include <algorithm>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <numeric>
#include <string>

namespace screen {
using Path=std::filesystem::path;
using J=nlohmann::json;
using Shape=collide::Shape;
using p0::Clock;
using U=uint64_t;

void check(bool ok,const char* reason) {
    if(!ok) throw std::logic_error(reason);
}

// Same multiplication grouping as overlapProxy followed by State::eval.
// No alpha fallback on a prefix. Any uncertain arithmetic disqualifies it.
struct Trace {
    size_t terms=0, first=0, collisionChecks=0;
    double lower=0, finalAlpha=0;
    bool witness=false, uncertain=false, fallback=false;
};
bool valid(double x) { return std::isfinite(x) && x>=0; }

Trace inspect(const Shape& a,const Shape& b,double before,double w,double ub,bool hit) {
    Trace r;
    const double eps=.01*std::fmax(a.diam,b.diam);
    double alpha=0;
    const double scale=std::sqrt(a.lam*b.lam);
    r.uncertain=!valid(before) || !valid(w) || !valid(scale) || !valid(a.lam) ||
                !valid(b.lam) || !valid(eps) || std::isnan(ub) || ub<0;
    for(const auto& u:a.poles) for(const auto& v:b.poles) {
        double rr=u.r+v.r;
        double dist2=geom::norm2(u.c-v.c);
        // Infer the length of the historical strict pole-witness loop only.
        if(!r.witness) {
            ++r.collisionChecks;
            r.witness=dist2<rr*rr;
        }
        if(!hit) continue;
        ++r.terms;
        const double delta=rr-std::sqrt(dist2);
        const double dp=delta>=eps ? delta : eps*eps/(-delta+2.0*eps);
        const double increment=dp*std::fmin(2.0*u.r,2.0*v.r);
        alpha+=increment;
        const double lower=before+w*(std::sqrt(alpha)*scale);
        if(!valid(u.r) || !valid(v.r) || !valid(dist2) || !valid(increment) ||
           !valid(alpha) || !valid(lower)) r.uncertain=true;
        if(!r.first && !r.uncertain && std::isfinite(ub) && before<ub && lower>=ub) {
            r.first=r.terms;
            r.lower=lower;
        }
    }
    r.finalAlpha=alpha;
    r.fallback=hit && !(alpha>0);
    if(r.uncertain || r.fallback) { r.first=0; r.lower=0; }
    return r;
}

U priority(U input,U move,U ordinal) {
    U z=((input<<40)^(move<<32)^ordinal)+0x9e3779b97f4a7c15ULL;
    z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;
    z=(z^(z>>27))*0x94d049bb133111ebULL;
    return z^(z>>31);
}
struct Encounter {
    int id;
    bool hit=false;
    double weight=0,sum=0;
    size_t terms=0;
};
struct Candidate {
    int piece=0;
    long long ordinal=0;
    double theta=0,ub=0,sum=0;
    geom::Vec2 point{};
    size_t terms=0,calls=0;
    std::vector<Encounter> neighbours;
    bool eligible() const { return std::isfinite(ub) && calls; }
    bool rejected() const { return sum>=ub; }
};
struct Count {
    size_t evaluations=0,terms=0,calls=0;
    void add(const Candidate& c) { ++evaluations; terms+=c.terms; calls+=c.calls; }
    J json() const { return {{"evals",evaluations},{"terms",terms},{"calls",calls}}; }
};
struct Sample {
    Candidate trial;
    int move=0;
    double expansion=0;
    Shape a;
    std::vector<Shape> others;
};
Shape polesOnly(const Shape& x) {
    Shape y;
    y.poles=x.poles;
    y.lam=x.lam;
    y.diam=x.diam;
    y.box=x.box;
    return y;
}

struct Census {
    int input=0,moves=0,changed=0;
    size_t ceiling=0,exactCalls=0,exactTerms=0;
    Count all,eligible,inf,clear,rejected,under;
    std::vector<Candidate> trials;
    std::vector<Sample> samples;
    std::vector<U> weightChecks;
    opt::Pose original{};
    const opt::Rng* rng=nullptr;
    p0::Time deadline=p0::Time::max();
    struct Move {
        int piece;
        size_t count,eligible,selected;
        double initial,best;
        opt::Pose after;
        U rngAfter;
    };
    std::vector<Move> records;
};
thread_local Census* current=nullptr;
// Load, shrink and committed pair updates have no rejectable bound. Post-stop
// cleanup is beyond the measured prefix ending at the 128th completed move.
void exact(size_t terms) {
    if(current && current->moves<128) {
        ++current->exactCalls;
        current->exactTerms+=terms;
    }
}
void start(const opt::State& s,int i,const opt::RotShape& rs,geom::Vec2 q,double ub) {
    if(!current) return;
    if(current->trials.empty()) current->original={s.item(i).rs.theta,s.item(i).p};
    current->trials.emplace_back();
    auto& c=current->trials.back();
    c.piece=i; c.ordinal=s.evals; c.theta=rs.theta; c.point=q; c.ub=ub;
}
void visit(int j) {
    if(current) current->trials.back().neighbours.push_back({j});
}
void hit(double w,double sum,size_t terms) {
    if(!current) return;
    auto& c=current->trials.back();
    auto& v=c.neighbours.back();
    v.hit=true; v.weight=w; v.sum=sum; v.terms=terms;
    ++c.calls;
    c.terms+=terms;
    c.sum=sum;
}
U mix(U h,double x) {
    U v=0;
    std::memcpy(&v,&x,sizeof v);
    return (h^v)*1099511628211ULL;
}
U fingerprint(const opt::State& s) {
    U h=14695981039346656037ULL;
    for(int i=0;i<s.size();++i) {
        const auto& a=s.item(i);
        for(double x:{double(a.rs.type),a.rs.theta,a.p.x,a.p.y}) h=mix(h,x);
    }
    return h;
}
void complete(const opt::State& s,int i) {
    if(!current) return;
    auto& log=*current;
    check(Clock::now()<log.deadline,"observation cancelled");
    check(!log.trials.empty() && log.moves<128,"move cap");
    ++log.moves;
    const auto& it=s.item(i);
    const auto& obs=*p0::active;
    std::vector<std::pair<U,size_t>> ranked;
    bool outcome=false;
    U row=14695981039346656037ULL;
    for(int j=0;j<s.size();++j) row=mix(row,s.weight(i,j));
    log.weightChecks.push_back(row);
    for(size_t k=0;k<log.trials.size();++k) {
        auto& c=log.trials[k];
        check(c.piece==i && valid(c.sum) && c.ub>0,"invalid baseline evaluation");
        for(auto& v:c.neighbours) if(v.hit)
            check(s.weight(i,v.id)==v.weight && valid(v.weight),"dense weight mismatch");
        log.all.add(c);
        if(c.eligible()) {
            log.eligible.add(c);
            ranked.emplace_back(priority(log.input,log.moves,c.ordinal),k);
            if(c.rejected()) {
                log.rejected.add(c);
                const auto& last=c.neighbours.back();
                check(last.hit && last.sum==c.sum,"baseline exit missing");
                // Every preceding pair finished below ub. Even a first-term
                // rejection cannot save work outside this final pair.
                if(last.terms) log.ceiling+=last.terms-1;
            } else log.under.add(c);
        } else if(!std::isfinite(c.ub)) log.inf.add(c);
        else log.clear.add(c);
        if(!c.rejected() && c.sum==obs.result && it.p==c.point && it.rs.theta==c.theta)
            outcome=true;
    }
    check(outcome && obs.initial==log.trials[0].sum,"applied move score/pose mismatch");
    bool moved=!(it.p==log.original.p) || it.rs.theta!=log.original.theta;
    check(moved==(obs.result<obs.initial),"strict move mismatch");
    log.changed+=moved;
    std::sort(ranked.begin(),ranked.end());
    size_t take=std::min<size_t>(2,ranked.size());
    log.records.push_back({i,log.trials.size(),ranked.size(),take,obs.initial,obs.result,
                           {it.rs.theta,it.p},log.rng?log.rng->s:0});
    for(size_t k=0;k<take;++k) {
        const auto& c=log.trials[ranked[k].second];
        opt::RotShape tmp;
        auto& rs=s.rot(it.rs.type,c.theta,tmp);
        Sample x;
        x.move=log.moves; x.trial=c; x.expansion=double(ranked.size())/take;
        x.a=polesOnly(collide::placed(rs.local,0,c.point));
        for(const auto& v:c.neighbours) {
            check(v.id!=i,"self encounter");
            x.others.push_back(polesOnly(s.item(v.id).world));
        }
        log.samples.push_back(std::move(x));
    }
    log.trials.clear();
}

struct Result {
    size_t operations=0, saved=0, calls=0, rejected=0, useful=0, late=0, fallback=0,
           ambiguous=0, checks=0, witnesses=0, repeated=0, visits=0, peak=0;
    double projected=0, projectedRepeated=0, projectedChecks=0;
};
J analyze(const Census& c,Result& r,p0::Time deadline) {
    J samples=J::array();
    for(auto& sample:c.samples) {
        check(Clock::now()<deadline,"diagnostic cancelled");
        const auto& x=sample.trial;
        double sum=0;
        size_t ops=0,saved=0,checks=0,repeated=0;
        J pairs=J::array();
        for(size_t k=0;k<x.neighbours.size();++k) {
            const auto& v=x.neighbours[k];
            const auto& b=sample.others[k];
            check(geom::overlaps(sample.a.box,b.box),"grid candidate box");
            auto tr=inspect(sample.a,b,sum,v.weight,x.ub,v.hit);
            ++r.visits;
            checks+=tr.collisionChecks;
            check(!tr.witness || v.hit,"pole witness on clear pair");
            if(!v.hit) continue;
            ++r.calls;
            r.witnesses+=tr.witness;
            repeated+=tr.collisionChecks;
            r.peak=std::max(r.peak,tr.collisionChecks);
            r.fallback+=tr.fallback;
            r.ambiguous+=tr.uncertain;
            const double pair=collide::overlapProxy(sample.a,b);
            double original=sum+v.weight*pair;
            check(original==v.sum && tr.terms==v.terms,"baseline pair arithmetic mismatch");
            if(!tr.uncertain) {
                double alpha=tr.fallback?1e-12:tr.finalAlpha;
                check(std::sqrt(alpha)*std::sqrt(sample.a.lam*b.lam)==pair,"alpha mismatch");
            }
            if(tr.first) {
                check(original>=x.ub && tr.lower<=original && k+1==x.neighbours.size(),
                      "false rejection or nonterminal witness");
                saved=tr.terms-tr.first;
                r.late+=saved==0;
            }
            pairs.push_back({{"id",v.id},{"before",sum},{"weight",v.weight},{"after",original},
                {"terms",tr.terms},{"first",tr.first?J(tr.first):J(nullptr)},
                {"lower",tr.first?J(tr.lower):J(nullptr)},{"offset",ops},
                {"fallback",tr.fallback},{"uncertain",tr.uncertain},
                {"collisionChecks",tr.collisionChecks},{"poleWitness",tr.witness}});
            ops+=tr.terms;
            sum=original;
        }
        check(ops==x.terms && sum==x.sum && pairs.size()==x.calls,"baseline score mismatch");
        check(!saved || x.rejected(),"lost an accepted score");
        r.operations+=ops; r.saved+=saved; r.rejected+=x.rejected(); r.useful+=saved>0;
        r.checks+=checks; r.repeated+=repeated;
        r.projected+=sample.expansion*saved;
        r.projectedRepeated+=sample.expansion*repeated;
        r.projectedChecks+=sample.expansion*checks;
        samples.push_back({{"move",sample.move},{"ordinal",x.ordinal},{"piece",x.piece},
            {"theta",x.theta},{"point",{x.point.x,x.point.y}},{"expansion",sample.expansion},
            {"bound",x.ub},{"baselineReturn",sum},{"rejected",x.rejected()},
            {"scoreComplete",!x.rejected()},{"pairs",std::move(pairs)},{"terms",ops},
            {"skip",saved},{"collisionChecks",checks},{"repeated",repeated}});
    }
    return samples;
}

// P0 entry identity covers all active and decaying weights, best history,
// current poses, move order and the baseline decision after the selected move.
void verifyEntry(const p0::Snapshot& a,const J& entry) {
    J poses=J::array(),best=J::array(),weights=J::array();
    for(auto t:a.items) poses.push_back({t.type,t.theta,t.p.x,t.p.y});
    for(auto t:a.best) best.push_back({t.theta,t.p.x,t.p.y});
    for(auto w:a.weights) weights.push_back({w.i,w.j,w.w});
    const char* names[]={"early","near","stagnating"};
    J reconstructed={{"category",names[a.kind]},{"call",a.call},{"iteration",a.iteration},
        {"move",a.move},{"index",a.index},{"selected",a.selected},{"order",a.order},
        {"policy",a.policy},{"nMax",a.nMax},{"strikes",a.strikes},{"noImp",a.noImp},
        {"improved",a.improved},{"evals",a.evals},{"pairs",a.pairs},{"rng",a.rng},
        {"Lc",a.Lc},{"W",a.W},{"overlap",a.z},{"bestOverlap",a.zbest},
        {"poses",std::move(poses)},{"bestPoses",std::move(best)},{"weights",std::move(weights)},
        {"F0",a.initial},{"V0",a.result},{"after",{a.after.theta,a.after.p.x,a.after.p.y}},
        {"rngAfter",a.rngAfter},{"evalsAfter",a.evalsAfter}};
    check(reconstructed==entry,"P0 entry mismatch");
}

#ifndef PENALTY_FIXTURES
J read(const Path& file) { return J::parse(io::readFile(file.string())); }
J execute(const Path& input,const Path& start,const Path& prior,int id) {
    const auto problem=io::readProblem(input.string());
    auto base=read(start);
    auto control=read(prior/"result.json");
    auto observed=prior.parent_path()/(prior.filename().string().substr(0,6)+"-profile");
    auto profile=read(observed/"result.json");
    std::vector<J> entries;
    for(int k=0;k<profile.at("snapshots").get<int>();++k) {
        auto e=read(observed/("entry"+std::to_string(k)+".json"));
        if(e.at("move")<=128) entries.push_back(std::move(e));
    }
    std::vector<validate::Placement> layout;
    for(const auto& t:base.at("poses")) layout.push_back({t.at(0),t.at(1),{t.at(2),t.at(3)}});
    check(control.at("length")==base.at("length") && control.at("policy")==base.at("policy") &&
          control.at("target")==base.at("target"),"wrong frozen start");
    opt::Rng rng(1);
    opt::Params par;
    opt::ExploreStats stats;
    opt::Control ctl;
    p0::Observations obs;
    Census c;
    c.input=id; c.rng=&rng;
    size_t entry=0;
    obs.completed=[&](opt::State&,const p0::Snapshot& a) {
        verifyEntry(a,entries.at(entry++));
    };
    auto begin=Clock::now();
    c.deadline=begin+std::chrono::milliseconds(2900);
    ctl.dl=place::Deadline::at(c.deadline);
    opt::State s(problem,base.at("policy"));
    J marks=J::array();
    int next=0;
    ctl.abort=[&]() {
        const auto& t=stats.sep;
        if(t.calls>0 && t.moves==next) {
            J mark={{"moves",t.moves},{"evals",s.evals},{"calls",t.calls},{"iters",t.iters},
                {"rng",rng.s},{"pairs",s.pairCount()},{"poseHash",fingerprint(s)},
                {"overlap",s.overlap()},{"Lc",s.Lc()}};
            for(auto src:{&control,&profile}) {
                const auto& ref=src->at("prefix").at(next/32);
                for(auto it=mark.begin();it!=mark.end();++it)
                    check(ref.at(it.key())==it.value(),"P0 prefix mismatch");
            }
            marks.push_back(mark);
            next+=32;
        }
        return t.moves>=128;
    };
    current=&c;
    p0::active=&obs;
    opt::explore(s,layout,par,rng,ctl,{},&stats);
    p0::active=nullptr;
    current=nullptr;
    double elapsed=p0::ms(begin);
    check(c.moves==128 && stats.sep.moves==128 && obs.moves==128 && next==160 &&
          elapsed<=3000 && entry==entries.size() && c.samples.size()<=256 &&
          c.all.evaluations==size_t(s.evals),"incomplete prefix or cap exceeded");
    check(c.eligible.terms+c.inf.terms==c.all.terms &&
          c.eligible.evaluations+c.inf.evaluations+c.clear.evaluations==c.all.evaluations,
          "accounting mismatch");
    Result r;
    auto offline=Clock::now();
    J samples=analyze(c,r,offline+std::chrono::seconds(1));
    const double analysisMs=p0::ms(offline);
    check(analysisMs<=1000,"analysis overrun");
    J moves=J::array();
    for(size_t k=0;k<c.records.size();++k) {
        const auto& m=c.records[k];
        moves.push_back({{"move",k+1},{"piece",m.piece},{"evals",m.count},{"eligible",m.eligible},
            {"selected",m.selected},{"initial",m.initial},{"best",m.best},
            {"pose",{m.after.theta,m.after.p.x,m.after.p.y}},{"rngAfter",m.rngAfter},
            {"weightRowHash",c.weightChecks[k]}});
    }
    J metrics={{"sampleTerms",r.operations},{"saved",r.saved},{"sampleCalls",r.calls},
        {"sampleRejected",r.rejected},{"useful",r.useful},{"lastTerm",r.late},
        {"fallback",r.fallback},{"ambiguous",r.ambiguous},{"falseRejects",0},
        {"visits",r.visits},{"collisionChecks",r.checks},{"witnesses",r.witnesses},
        {"repeated",r.repeated},{"peakRepeated",r.peak},{"estimatedSaved",r.projected},
        {"estimatedRepeatedEligible",r.projectedRepeated},{"estimatedChecksEligible",r.projectedChecks},
        {"sampleCount",samples.size()},{"prefixMs",elapsed},{"offlineMs",analysisMs}};
    return {{"input",id},{"all",c.all.json()},{"eligible",c.eligible.json()},
        {"infinite",c.inf.json()},{"finiteClear",c.clear.json()},{"rejected",c.rejected.json()},
        {"underBound",c.under.json()},{"ceiling",c.ceiling},{"appliedMoves",c.changed},
        {"exactCalls",c.exactCalls},{"exactTerms",c.exactTerms},
        {"marks",marks},{"matchedEntries",entry},{"metrics",metrics},
        {"moves",std::move(moves)},{"samples",std::move(samples)}};
}
#endif
} // namespace screen

#ifndef PENALTY_FIXTURES
int main(int argc,char** argv) {
    try {
        screen::check(argc==6,"INPUT SELECTED P0_CONTROL ID NEW_OUTPUT_DIR");
        screen::Path dest=argv[5];
        screen::check(std::filesystem::create_directory(dest),"output exists");
        auto r=screen::execute(argv[1],argv[2],argv[3],std::stoi(argv[4]));
        std::ofstream file;
        file.exceptions(std::ios::badbit|std::ios::failbit);
        file.open(dest/"result.json",std::ios::binary);
        file<<r.dump()<<'\n';
        file.close();
        return 0;
    } catch(const std::exception& e) {
        std::cerr<<e.what()<<"\n";
        return 1;
    }
}
#endif
