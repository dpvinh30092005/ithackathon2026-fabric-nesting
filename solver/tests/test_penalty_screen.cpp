// D2-P1 fixtures.

#define PENALTY_FIXTURES
#include "penalty_screen.cpp"

namespace {
using namespace screen;
int groups=0,failed=0,checks=0;
#define REQUIRE(e) do { ++checks; check(bool(e),#e); } while(false)
template<class F> void test(const char* name,F f) {
    ++groups;
    try { f(); std::cout<<name<<" PASS\n"; }
    catch(const std::exception& e) {
        current=nullptr; p0::active=nullptr;
        ++failed;
        std::cout<<name<<" FAIL "<<e.what()<<"\n";
    }
}
Shape shape(int n,double radius=1) {
    Shape s;
    s.diam=4;
    s.lam=1;
    s.poles.assign(n,{{0,0},radius});
    return s;
}
constexpr double inf=std::numeric_limits<double>::infinity();
void synthetic(Census* log,J& events) {
    auto p=io::parseProblem(R"({"L":40,"W":8,"pieces":[{"id":"s","quantity":1,"vertices":[[0,0],[5,0],[5,5],[0,5]]}]})");
    opt::State s(p,0);
    s.load({{0,0,{3,3}},{0,.15,{4,4}},{0,0,{6,5}},{0,0,{7,4}}},10);
    opt::Rng rng(1);
    opt::Params par;
    opt::Searcher sr(s,par,rng);
    opt::Control ctl;
    long long iters=12;
    ctl.iters=&iters;
    opt::SepStats stats;
    p0::Observations obs;
    if(log) log->rng=&rng;
    // Identical observation points in both modes, with the screen disabled on the first.
    p0::active=&obs;
    current=log;
    ctl.abort=[&]{
        J row=J::array();
        for(auto w:p0::weights(s)) row.push_back({w.i,w.j,w.w});
        events.push_back({fingerprint(s),s.evals,rng.s,s.pairCount(),s.overlap(),row});
        return false;
    };
    sr.separate(50,ctl,&stats);
    current=nullptr; p0::active=nullptr;
    events.push_back({fingerprint(s),s.evals,rng.s,s.pairCount(),s.overlap(),stats.moves,stats.iters});
}
} // namespace
int main() {
    const auto a=shape(1),b=shape(3);
    test("T01 positive partial bound",[&] {
        auto t=inspect(a,b,0,1,1.8,true);
        REQUIRE(t.first==1 && t.terms==3 && t.lower==2);
        REQUIRE(t.witness && t.collisionChecks==1 && t.lower<=collide::overlapProxy(a,b));
    });
    test("T02 exact equality",[&] {
        auto t=inspect(a,b,0,1,2,true);
        REQUIRE(t.first==1 && t.lower==2);
        REQUIRE(inspect(a,a,0,1,2,true).first==1);
    });
    test("T03 one ULP either side",[&] {
        REQUIRE(inspect(a,b,0,1,std::nextafter(2.,inf),true).first==2);
        REQUIRE(inspect(a,b,0,1,std::nextafter(2.,0.),true).first==1);
        REQUIRE(!inspect(a,a,0,1,std::nextafter(2.,inf),true).first);
    });
    test("T04 weighted pairs with completed prefix",[&] {
        double first=1.25*collide::overlapProxy(a,a);
        REQUIRE(first==2.5 && !inspect(a,a,0,1.25,7.5,true).first);
        auto t=inspect(a,b,first,2.5,7.5,true);
        REQUIRE(t.first==1 && t.lower==7.5 && first+2.5*collide::overlapProxy(a,b)>7.5);
    });
    test("T05 infinite bound and zero weight",[&] {
        REQUIRE(!inspect(a,b,0,1,inf,true).first);
        REQUIRE(!inspect(a,b,0,0,.1,true).first);
    });
    test("T06 empty and zero-alpha fallback",[&] {
        for(auto s:{shape(0),shape(2,0)}) {
            auto t=inspect(a,s,0,1,1e-7,true);
            REQUIRE(t.fallback && !t.first && t.finalAlpha==0);
            REQUIRE(collide::overlapProxy(a,s)==1e-6);
        }
    });
    test("T07 invalid arithmetic fails closed",[&] {
        for(double w:{-1.,inf,std::numeric_limits<double>::quiet_NaN()}) {
            auto t=inspect(a,b,0,w,1,true);
            REQUIRE(t.uncertain && !t.first);
        }
        auto corrupt=b;
        corrupt.poles.back().r=inf;
        REQUIRE(!inspect(a,corrupt,0,1,1,true).first);
        REQUIRE(inspect(a,b,0,1,NAN,true).uncertain);
    });
    test("T08 complete accepted scores and rounding",[&] {
        int accepted=0;
        for(int k=1;k<=96;++k) {
            Shape s=shape(k%7+1);
            s.lam=1.001*k;
            for(size_t j=0;j<s.poles.size();++j) s.poles[j].c.x=.37*k+j;
            const double w=1.+.0123*k, sum=.019*k;
            double score=sum+w*collide::overlapProxy(a,s);
            for(double ub:{std::nextafter(score,0.),score,std::nextafter(score,inf)}) {
                auto t=inspect(a,s,sum,w,ub,true);
                REQUIRE(!t.uncertain && (t.first!=0)==(score>=ub));
                REQUIRE(!t.first || t.lower<=score);
                if(score<ub) { ++accepted; REQUIRE(score==sum+w*collide::overlapProxy(a,s)); }
            }
        }
        REQUIRE(accepted==96);
    });
    test("T09 strict collision witness versus penalty",[&] {
        auto edge=b;
        edge.poles[0].c.x=2;
        auto t=inspect(a,edge,0,1,1,true);
        REQUIRE(t.witness && t.collisionChecks==2 && t.terms==3);
        for(auto& p:edge.poles) p.c.x=2;
        t=inspect(a,edge,0,1,1,false);
        REQUIRE(!t.witness && t.collisionChecks==3 && t.terms==0);
    });
    test("T10 all move decisions, weights and RNG",[] {
        Census c;
        J left=J::array(), right=J::array();
        synthetic(nullptr,left);
        synthetic(&c,right);
        REQUIRE(left==right && c.moves>0 && c.changed>0 && c.samples.size()<=2*size_t(c.moves));
        REQUIRE(c.all.terms==c.eligible.terms+c.inf.terms);
        REQUIRE(c.exactCalls>0 && c.exactTerms>0);
        Result r;
        auto evidence=analyze(c,r,Clock::now()+std::chrono::seconds(1));
        REQUIRE(evidence.size()==c.samples.size() && r.saved<=r.operations);
    });
    test("T11 cancelled analysis preserves retained work",[] {
        Census c;
        J events=J::array();
        synthetic(&c,events);
        Result r;
        auto baseline=analyze(c,r,p0::Time::max());
        bool cancelled=false;
        try { Result stopped; analyze(c,stopped,p0::Time::min()); }
        catch(const std::logic_error&) { cancelled=true; }
        Result after;
        REQUIRE(cancelled && baseline==analyze(c,after,p0::Time::max()));
    });
    std::cout<<groups<<" discovered and executed, "<<groups-failed<<" passed, "
             <<failed<<" failed, 0 skipped, "<<checks<<" checks\n";
    return failed!=0;
}
