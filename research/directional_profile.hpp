#pragma once

#include "opt/gls.hpp"
#include <array>
#include <cmath>
#include <cstdint>
#include <functional>
#include <stdexcept>
#include <vector>

namespace p0 {
using Clock = place::Deadline::Clock;
using Time = Clock::time_point;
inline double ms(Time from, Time to=Clock::now()) {
    return std::chrono::duration<double,std::milli>(to-from).count();
}
inline bool agrees(double x,double y) {
    return std::abs(x-y)<=1e-9*std::max({1.,std::abs(x),std::abs(y)});
}
struct Weight { int i,j; double w; };
struct Snapshot {
    int kind,call,iteration,index,selected,policy,strikes,noImp,nMax;
    long long move,evals,pairs;
    uint64_t rng;
    double Lc,W,z,zbest;
    bool improved;
    std::vector<int> order;
    std::vector<opt::Pose> best;
    std::vector<validate::Placement> items;
    std::vector<Weight> weights;
    double initial=0,result=0;
    opt::Pose after{};
    uint64_t rngAfter=0;
    long long evalsAfter=0;
};
struct Phase {
    // Exclusive samples of one evaluation followed by the gap until the next
    // evaluation or phase boundary. Inclusive clocks cover the entire phase.
    long long count=0, exits=0, samples=0, neighbours=0, tests=0, hits=0;
    double inclusive=0, transform=0, grid=0, collision=0, penalty=0, other=0, gap=0;
};
struct Observations {
    Phase phases[2];
    int phase=-1, call=0, iteration=0, stagnant=0;
    bool captured[3]={}, pending=false;
    Time phaseStart{}, gapStart{};
    long long moves=0, failed=0, negligible=0, zero=0, positive=0;
    double change=0, weights=0, load=0, restore=0, rotation=0, observation=0;
    double initial=0, result=0;
    std::function<void(opt::State&,const Snapshot&)> completed;
    void finishGap(Time now) {
        if (pending) phases[phase].gap+=ms(gapStart,now);
        pending=false;
    }
    void switchPhase(int next) {
        auto now=Clock::now();
        if (phase>=0) {
            finishGap(now);
            phases[phase].inclusive+=ms(phaseStart,now);
        }
        phase=next;
        phaseStart=now;
    }
    void record(double before,double after) {
        initial=before;
        result=after;
        ++moves;
        if (after>=before) ++failed;
        else if (before-after<.01*before) ++negligible;
        if (after==0) ++zero;
        else ++positive;
    }
    int select(long long pairs) {
        if (!captured[0]) return 0;
        if (!captured[1] && pairs>0 && pairs<=3) return 1;
        if (!captured[2] && stagnant>=10) return 2;
        return -1;
    }
};
inline thread_local Observations* active=nullptr;
struct Timer {
    double* sum;
    Time start;
    explicit Timer(double* p):sum(p) { if(sum) start=Clock::now(); }
    ~Timer() { if(sum) *sum+=ms(start); }
};
inline std::vector<Weight> weights(const opt::State& s) {
    std::vector<Weight> result;
    for(int i=0;i<s.size();++i) for(int j=i+1;j<s.size();++j) {
        double w=s.weight(i,j);
        if(w!=s.weight(j,i)) throw std::logic_error("asymmetric GLS weight");
        if(w!=1) result.push_back({i,j,w});
    }
    return result;
}

// Independent full sum in occurrence order. No grid, cutoff or move.
inline double full(const opt::State& s,int i,const opt::RotShape& rs,geom::Vec2 q) {
    auto a=collide::placed(rs.local,0,q);
    double v=0;
    for(int j=0;j<s.size();++j) if(i!=j) {
        const auto& b=s.item(j).world;
        if(collide::collide(a,b)) v+=s.weight(i,j)*collide::overlapProxy(a,b);
    }
    return v;
}
struct Probe {
    bool complete=false;
    int count=0;
    double initial=0,v0=0,best=0,elapsed=0;
    geom::Vec2 q{};
};
// Only for offline replay after the captured V0 outcome has matched.
// Other occurrences and weights are identical across this single move.
inline Probe probe(opt::State& s,const Snapshot& snap,double limit=1000) {
    auto begin=Clock::now();
    Probe out;
    const int i=snap.selected;
    const auto& base=snap.items.at(i);
    opt::RotShape tmp;
    const auto& rs=s.rot(base.type,base.theta,tmp);
    geom::AABB box;
    if(!s.ifp(rs,box)) throw std::logic_error("empty IFP");
    const auto& moved=s.item(i);
    out.initial=full(s,i,rs,base.p);
    out.v0=full(s,i,moved.rs,moved.p);
    if (!agrees(out.initial,snap.initial) || !agrees(out.v0,snap.result))
        throw std::logic_error("V0 independent score");
    const auto counter=s.evals;
    s.beginMove(i);
    auto score=[&](geom::Vec2 q) {
        return s.eval(i,rs,q,std::numeric_limits<double>::infinity());
    };
    out.q=base.p;
    out.best=score(out.q);
    out.count=1;
    bool ok=agrees(out.best,out.initial);
    for(int axis=0;axis<2 && ok;++axis) {
        double lo=axis?box.y0:box.x0, hi=axis?box.y1:box.x1;
        for(int k=0;k<256;++k) {
            if(ms(begin)>=limit-10) { ok=false; break; }
            auto p=base.p;
            (axis?p.y:p.x)=k==255?hi:lo+(hi-lo)*k/255.;
            double v=score(p);
            ++out.count;
            if(v<out.best) { out.best=v; out.q=p; }
        }
    }
    s.endMove(i);
    s.evals=counter;
    if(!agrees(out.best,full(s,i,rs,out.q))) throw std::logic_error("probe independent score");
    out.elapsed=ms(begin);
    out.complete=ok && out.count==513 && out.elapsed<=limit;
    return out;
}
} // namespace p0
