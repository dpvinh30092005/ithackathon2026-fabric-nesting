#include "opt/joint_compact.hpp"
#include "place/blf.hpp"
#include <algorithm>
#include <cmath>
#include <iostream>
#include <random>
#include <stdexcept>

namespace {
using namespace joint;
using V = std::vector<Tick>;
int checks = 0, failed = 0, groups = 0;
#define CHECK(expr) do { ++checks; if (!(expr)) throw std::runtime_error(#expr); } while (false)
template<class F> void test(const char* name, F f) {
    ++groups;
    try { f(); std::cout << name << " PASS\n"; }
    catch (const std::exception& e) {
        ++failed;
        std::cout << name << " FAIL " << e.what() << "\n";
    }
}
bool near(double x, double y) { return std::abs(x-y)<1e-6; }
collide::Shape box(double x,double y,double a=2) {
    return collide::makeShape({{x,y},{x+a,y},{x+a,y+a},{x,y+a}},false);
}
io::Problem squares() {
    return io::parseProblem(R"({"L":100,"W":100,"pieces":[{"id":"s","quantity":1,"vertices":[[7,8],[9,8],[9,10],[7,10]]}]})");
}
Layout pairAt(double x) { return {{0,0,{1.5,3},1},{0,0,{x,3},2}}; }
Result attempt(const io::Problem& p, Layout items, int n, opt::Control ctl={}) {
    place::assignSets(p,items);
    CHECK(validStrip(p,items,n,place::usedLength(p,items)));
    opt::State s(p,0);
    s.load(items,3*p.L);
    return compact(s,n,ctl);
}
void exhaustive() {
    std::mt19937 rng(115);
    for (int trial=0;trial<150;++trial) {
        V cap(4),best(4);
        for (auto& x:cap) x=rng()%5;
        std::vector<Edge> edges;
        for (int i=0;i<4;++i) for (int j=0;j<4;++j)
            if (i!=j && rng()%2) edges.push_back({i,j,Tick(rng()%4)});
        for (int code=0;code<625;++code) {
            V x(4);
            int z=code;
            bool ok=true;
            for (int i=0;i<4;++i) { x[i]=z%5; z/=5; ok &= x[i]<=cap[i]; }
            for (auto e:edges) ok &= x[e.to]<=x[e.from]+e.slack;
            if (ok) for (int i=0;i<4;++i) best[i]=std::max(best[i],x[i]);
        }
        CHECK(greatestShifts(cap,edges)==best);
    }
}
void slices(const io::Problem& p) {
    place::Kinds kinds(p);
    place::NfpCache cache(kinds);
    int id=kinds.find(0,0);
    CHECK(id>=0);
    const auto& loops=cache.nfp(id,id).loops;
    auto a=kinds[id].col;
    std::mt19937 rng(91);
    for (int k=0;k<80;++k) {
        double y=(int(rng()%5001)-2500)*.001, x=4+(rng()%8000)*.001;
        double right=-1e9;
        for (const auto& ring:loops) {
            auto u=ring.back();
            for (auto v:ring) {
                double h=y*place::kScale;
                if ((u.y>h)!=(v.y>h))
                    right=std::max(right,(u.x+(v.x-u.x)*((h-u.y)/(v.y-u.y)))/place::kScale);
                u=v;
            }
        }
        auto b=collide::placed(a,0,{x,y});
        Work m; Window w,rev;
        CHECK(contacts(a,b,w,m,{}));
        CHECK(contacts(b,a,rev,m,{}));
        CHECK(near(w.negative,rev.positive) && w.positive==100);
        CHECK(std::abs(x-right-w.negative)<.005);
        CHECK(!collide::collide(a,collide::placed(a,0,{x-w.negative+.001,y})));
        CHECK(collide::collide(a,collide::placed(a,0,{x-w.negative-.001,y})));
    }
}
} // namespace

int main() {
    auto p=squares();
    test("G01 three 2mm squares, tenths of mm",[]{
        auto d=greatestShifts({6,36,66},{{0,1,0},{1,2,0}});
        CHECK(d==V({6,6,6}) && 86-d[2]==80);
    });
    test("G02 four asymmetric bounds",[]{
        CHECK(greatestShifts({9,2,12,15},{{0,1,7},{1,0,1},{1,2,3},{2,1,0},{2,3,2}})==V({3,2,5,7}));
    });
    test("G03 frozen left chain",[&]{
        Layout l;
        for(int i=0;i<17;++i) l.push_back({0,0,{1.5+4*i,3}});
        auto r=attempt(p,l,17);
        CHECK(r.status=="accepted" && r.frozenLimits>0 && r.movable.size()==16);
        CHECK(r.accepted[0].p.x==1.5 && r.accepted[1].p.x>4.5 && r.accepted[1].p.x<4.51);
    });
    test("G04 frozen frontier",[&]{
        Layout l;
        for(int i=0;i<17;++i) l.push_back({0,0,{110.,2.+4*i}});
        auto r=attempt(p,l,17);
        CHECK(r.status=="neighborhood_limited" && r.work.checks==0);
        CHECK(r.frontier==17 && r.covered==16 && r.lower==111 && r.frozenRight==111);
    });
    test("G05 vertical separation",[&]{
        auto r=attempt(p,{{0,0,{10,2}},{0,0,{10,9}}},2);
        CHECK(r.pairs==0 && near(r.candidateLength,2));
    });
    test("G06 swept distant pair",[&]{
        auto r=attempt(p,pairAt(40),2);
        CHECK(r.pairs==1 && r.edges==2 && r.graphVerified && r.status=="accepted");
        CHECK(r.candidateLength>5 && r.candidateLength<5.01);
    });
    test("G07 concave disconnected free intervals",[]{
        auto a=collide::makeShape({{0,0},{12,0},{12,12},{9,12},{9,3},{3,3},{3,12},{0,12}},false);
        Work m; Window w;
        CHECK(contacts(a,box(5,5),w,m,{}));
        CHECK(near(w.negative,2) && near(w.positive,2));
        CHECK(collide::collide(a,box(2,5)) && !collide::collide(a,box(-4,5)));
    });
    test("G08 coincident horizontals and isolated tangency",[]{
        auto a=box(0,0);
        Work m; Window w;
        CHECK(contacts(a,box(4,2),w,m,{}));
        CHECK(near(w.negative,2) && m.events>=4);
        a=collide::makeShape({{1,1},{3,1},{2,2}},false);
        auto b=collide::makeShape({{4,2},{5,3},{3,3}},false);
        CHECK(collide::collide(a,collide::placed(b,0,{-2,0})));
        CHECK(contacts(a,b,w,m,{}) && near(w.negative,2));
        for (double t:{-1.9,-2.1}) CHECK(!collide::collide(a,collide::placed(b,0,{t,0})));
    });
    test("G09 analytic circles",[]{
        auto q=io::parseProblem(R"({"L":100,"W":100,"pieces":[{"id":"d","quantity":1,"radius":1}]})");
        CHECK(validStrip(q,pairAt(4.5002),2,6) && !validStrip(q,pairAt(4.5),2,6));
        CHECK(attempt(q,pairAt(15),2).status=="accepted");
    });
    test("G10 circle polygon",[]{
        auto q=io::parseProblem(R"({"L":100,"W":100,"pieces":[{"id":"d","quantity":1,"radius":1},{"id":"s","quantity":1,"vertices":[[0,0],[2,0],[2,2],[0,2]]}]})");
        Layout l={{0,0,{2,2},1},{1,0,{5,2},1}};
        CHECK(!validStrip(q,l,1,7));
        l[1].p.x=8;
        CHECK(attempt(q,l,1).status=="accepted");
    });
    test("G11 vector clear, proxy rejected",[&]{
        CHECK(attempt(p,pairAt(4.501),2).status=="proxy_start_conflict");
    });
    test("G12 off-table rotations, shifted vertices",[&]{
        Layout l={{0,.337,{5,7}},{0,-.64,{20,7}}};
        auto r=attempt(p,l,2);
        CHECK(r.status=="accepted");
        for (int i:{0,1}) CHECK(r.accepted[i].p.y==7 && r.accepted[i].theta==l[i].theta && r.accepted[i].type==0);
    });
    test("G13 containment without edge crossings",[]{
        Work m; Window w;
        CHECK(!contacts(box(0,0,10),box(4,4),w,m,{}));
        CHECK(!contacts(box(4,4),box(0,0,10),w,m,{}));
    });
    test("G14 quantity, type, grouping, bounds",[&]{
        auto l=pairAt(12);
        CHECK(!validStrip(p,l,1,13) && !validStrip(p,l,2,12));
        l[1].setId=1; CHECK(!validStrip(p,l,2,13));
        l[1].type=5; CHECK(!validStrip(p,l,2,13));
    });
    test("G15 geometry cancellation and cap",[]{
        Work m; Window w;
        opt::Control ctl; ctl.abort=[] { return true; };
        CHECK(!contacts(box(0,0),box(5,0),w,m,ctl) && !m.checks);
        m.checks=eventLimit-1;
        CHECK(!contacts(box(0,0),box(5,0),w,m,{}) && m.checks==eventLimit);
    });
    test("G16 cancel after validation, retained state",[&]{
        opt::State s(p,0);
        s.load(pairAt(40),160); s.evals=173;
        const auto weight=s.weight(0,1);
        int polls=0; opt::Control c;
        c.abort=[&]{ ++polls; return false; };
        CHECK(compact(s,2,c).status=="accepted");
        c.abort=[&]{ return --polls==0; };
        auto r=compact(s,2,c);
        CHECK(r.status=="validation_interrupted" && r.accepted.empty() && r.proxyChecked);
        CHECK(s.evals==173 && s.Lc()==160 && s.item(1).p.x==40 && s.weight(0,1)==weight && s.pairCount()==0);
    });
    test("G17 displacement cap, strip only",[&]{
        auto r=attempt(p,{{0,0,{250,5}}},1);
        CHECK(r.lower==151 && near(r.candidateLength,151) && r.shifts[0]==100);
        CHECK(!validate::check(p,r.accepted).ok && r.originalValid);
    });
    test("G18 sheet crossing",[&]{
        auto r=attempt(p,{{0,0,{110,5}}},1);
        CHECK(r.initial>p.L && near(r.candidateLength,11) && validate::check(p,r.accepted).ok);
    });
    test("zero-cost cycle",[]{
        CHECK(greatestShifts({4,3,7},{{0,1,0},{1,2,0},{2,0,0}})==V({3,3,3}));
    });
    test("malformed graph",[]{
        bool threw=false;
        try { greatestShifts({1},{{0,0,-1}}); } catch(const std::invalid_argument&) { threw=true; }
        CHECK(threw);
    });
    test("150 exhaustive four-variable systems",exhaustive);
    test("80 compatible NFP slices and proxy probes",[&]{ slices(p); });
    std::cout<<groups<<" discovered, "<<groups-failed<<" passed, "<<failed<<" failed, 0 skipped, "<<checks<<" checks\n";
    return failed!=0;
}
