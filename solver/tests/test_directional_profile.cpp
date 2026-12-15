// P01-P08 fixtures.

#include "directional_profile.hpp"
#include <iostream>
#include <iomanip>
#include <sstream>

namespace {
int checks=0,groups=0,failed=0;
#define REQUIRE(e) do { ++checks; if(!(e)) throw std::logic_error(#e); } while(false)
template<class F> void test(const char* name,F fn) {
    ++groups;
    try { fn(); std::cout<<name<<" PASS\n"; }
    catch(const std::exception& e) { ++failed; std::cout<<name<<" FAIL "<<e.what()<<"\n"; }
}
using Layout=std::vector<validate::Placement>;
const Layout initial={{0,0,{4,4}},{0,0,{5,4}},{0,.17,{6,6}},{0,0,{9,5}}};
std::string identity(const opt::State& s,const opt::Rng& rng) {
    std::ostringstream out;
    out<<std::hexfloat<<rng.s<<" "<<s.evals<<" "<<s.Lc()<<" "<<s.policy()<<" "<<s.pairCount()<<" "<<s.overlap();
    for(auto a:s.placements()) out<<" "<<a.type<<" "<<a.theta<<" "<<a.p.x<<" "<<a.p.y;
    for(auto w:p0::weights(s)) out<<" "<<w.i<<" "<<w.j<<" "<<w.w;
    return out.str();
}
std::string run(const io::Problem& p,p0::Observations* obs,bool fixed=false) {
    opt::Params par;
    opt::Rng rng(1);
    opt::State s(p,0);
    if (fixed) s.load({{0,0,{2.000001,2.000001}},{0,0,{2.000001,2.000001}}},4.000002);
    else s.load(initial,10);
    auto ctl=opt::Control{};
    long long left=12; ctl.iters=&left;
    opt::SepStats stats;
    p0::active=obs;
    opt::Searcher search(s,par,rng);
    search.separate(50,ctl,&stats);
    p0::active=nullptr;
    return identity(s,rng)+" "+std::to_string(stats.moves)+" "+std::to_string(stats.iters);
}
}
int main() {
    auto p=io::parseProblem(R"({"L":30,"W":10,"pieces":[{"id":"a","quantity":1,"vertices":[[0,0],[4,0],[4,4],[0,4]]}]})");
    auto ref=run(p,nullptr);
    std::cout<<"baseline "<<ref<<"\n";
    auto tight=p;
    tight.W=4.000002;
    auto refTight=run(tight,nullptr,true);
    std::cout<<"tight "<<refTight<<"\n";
#ifdef DIRECTIONAL_OBSERVE
    test("P01 occurrence and event identity",[&]{
        p0::Observations o;
        int got=0;
        o.completed=[&](opt::State&,const p0::Snapshot& a) {
            ++got;
            REQUIRE(a.call==1 && a.order.at(a.index)==a.selected && a.Lc==10 && a.items.size()==4);
            if(a.kind==0) {
                REQUIRE(a.iteration==1 && a.move==1 && a.weights.empty());
                for(int i=0;i<4;++i) REQUIRE(a.items[i].p==initial[i].p && a.items[i].theta==initial[i].theta);
            }
        };
        run(p,&o); REQUIRE(got>=1 && got<=3);
    });
    test("P02 retained inactive weights",[&]{
        opt::State s(p,0); s.load(initial,30);
        s.updateWeights(1.2,2,.95);
        auto w=s.weight(0,1);
        REQUIRE(w>1);
        s.move(0,s.item(0).rs,{24,5});
        s.updateWeights(1.2,2,.95);
        REQUIRE(!s.colliding(0) && s.weight(0,1)==w*.95);
        bool found=false;
        for(auto e:p0::weights(s)) if(e.i==0 && e.j==1 && e.w==w*.95) found=true;
        REQUIRE(found);
    });
    test("P03 RNG and weighted prefix replay",[&]{
        auto events=[&] {
            p0::Observations o;
            std::vector<std::string> v;
            o.completed=[&](opt::State& s,const p0::Snapshot& a) {
                v.push_back(std::to_string(a.rng)+identity(s,opt::Rng(a.rngAfter)));
            };
            run(p,&o);
            return v;
        };
        auto v=events();
        REQUIRE(!v.empty() && events()==v);
    });
    test("P04 selected move and full scores",[&]{
        p0::Observations o; int n=0;
        o.completed=[&](opt::State& s,const p0::Snapshot& a) {
            ++n;
            auto before=identity(s,opt::Rng(a.rngAfter));
            auto result=p0::probe(s,a);
            REQUIRE(result.complete && result.count==513 && result.best<=a.initial+1e-9);
            REQUIRE(a.after.p==s.item(a.selected).p && a.result<=a.initial);
            REQUIRE(identity(s,opt::Rng(a.rngAfter))==before);
        };
        REQUIRE(run(p,&o)==ref && n>0);
    });
    test("P05 observed versus plain GLS",[&]{
        p0::Observations o;
        REQUIRE(run(p,&o)==ref);
        REQUIRE(o.moves==o.zero+o.positive && o.phases[0].count>0 && o.phases[1].count>0);
        REQUIRE(o.phases[0].samples+o.phases[1].samples>0);
    });
    test("P06 bounded versus complete scoring",[&]{
        opt::State s(p,0); s.load(initial,10);
        s.updateWeights(1.2,2,.95);
        auto& a=s.item(1);
        auto exact=p0::full(s,1,a.rs,a.p);
        s.beginMove(1);
        p0::Observations o; p0::active=&o; o.switchPhase(0);
        for(int k=0;k<256;++k) {
            auto value=s.eval(1,a.rs,a.p,k%2?0:std::numeric_limits<double>::infinity());
            if(k%2) REQUIRE(value>0 && value<=exact+1e-9);
            else REQUIRE(p0::agrees(value,exact));
        }
        o.switchPhase(-1); p0::active=nullptr; s.endMove(1);
        REQUIRE(o.phases[0].exits==128 && o.phases[0].samples>0);
    });
    test("P07 move, restore and probe cancellation",[&]{
        opt::State s(p,0); s.load(initial,30);
        std::vector<opt::Pose> keep; s.poses(keep);
        auto z=s.overlap();
        s.move(0,s.item(0).rs,{24,5}); s.restore(keep);
        REQUIRE(p0::agrees(s.overlap(),z));
        p0::Snapshot a{}; a.items=initial;
        a.initial=a.result=p0::full(s,0,s.item(0).rs,s.item(0).p);
        auto before=identity(s,opt::Rng(1));
        REQUIRE(!p0::probe(s,a,0).complete && identity(s,opt::Rng(1))==before);
    });
    test("P08 separation identity, weighted replay and progress",[&]{
        p0::Observations o;
        bool stagnant=false;
        o.completed=[&](opt::State& s,const p0::Snapshot& a) {
            if(a.kind==2) {
                stagnant=true;
                REQUIRE(a.iteration>=11 && !a.weights.empty());
                REQUIRE(p0::probe(s,a).complete);
            }
        };
        REQUIRE(run(tight,&o,true)==refTight);
        REQUIRE(stagnant);
    });
    std::cout<<groups<<" discovered and executed, "<<groups-failed<<" passed, "<<failed<<" failed, 0 skipped, "<<checks<<" checks\n";
#endif
    return failed!=0;
}
