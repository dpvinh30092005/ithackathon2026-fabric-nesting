#include "opt/state.hpp"
#ifdef DIRECTIONAL_OBSERVE
#include "directional_profile.hpp"
#endif

#include <algorithm>
#include <cmath>
#include <limits>
#include <stdexcept>

#include "geom/polygon.hpp"

#ifdef PENALTY_SCREEN
namespace screen {
void start(const opt::State&,int,const opt::RotShape&,geom::Vec2,double);
void visit(int);
void hit(double,double,size_t);
void exact(size_t);
void complete(const opt::State&,int);
}
#endif

namespace opt {

namespace {
constexpr double kIfpMargin = 1e-7;   // ALGO §2: IFP shrunk by 1e-7 mm on every side
}

bool setParam(Params& P, const std::string& kv) {
    const size_t eq = kv.find('=');
    if (eq == std::string::npos) return false;
    const std::string k = kv.substr(0, eq), v = kv.substr(eq + 1);
    double x;
    try {
        size_t used = 0;
        x = std::stod(v, &used);
        if (used != v.size()) return false;
    } catch (const std::exception&) {
        return false;
    }
    int* ints[] = {&P.nDiv, &P.nFoc, &P.nRefine, &P.cdMaxEval, &P.kMax, &P.nMaxExplore, &P.nMaxFinal, &P.shrinkMode, &P.failMode, &P.maxContFails, &P.startSort, &P.startTop, &P.maxSepIters, &P.restartMode, &P.appendStart, &P.faMode, &P.faMaxPairs, &P.faPockets, &P.faMaxRelease, &P.faTries, &P.faRandom, &P.faRelease, &P.splitMode, &P.splitK, &P.nMaxSmall, &P.adoptR};
    const char* inames[] = {"nDiv", "nFoc", "nRefine", "cdMaxEval", "kMax", "nMaxExplore", "nMaxFinal", "shrinkMode", "failMode", "maxContFails", "startSort", "startTop", "maxSepIters", "restartMode", "appendStart", "faMode", "faMaxPairs", "faPockets", "faMaxRelease", "faTries", "faRandom", "faRelease", "splitMode", "splitK", "nMaxSmall", "adoptR"};
    for (size_t i = 0; i < sizeof ints / sizeof ints[0]; ++i)
        if (k == inames[i]) { *ints[i] = static_cast<int>(x); return true; }
    double* dbl[] = {&P.mU, &P.mL, &P.mD, &P.eps, &P.r0, &P.rMin, &P.rMax, &P.focusFrac, &P.cdStep0, &P.cdMinStep, &P.appendBack, &P.shareTol, &P.impFrac, &P.restartStall, &P.faDelta, &P.faMinPocket, &P.faWin, &P.faLocal, &P.faBudget, &P.splitBelow, &P.stepDiv, &P.rCapFail, &P.rJump};
    const char* dnames[] = {"mU", "mL", "mD", "eps", "r0", "rMin", "rMax", "focusFrac", "cdStep0", "cdMinStep", "appendBack", "shareTol", "impFrac", "restartStall", "faDelta", "faMinPocket", "faWin", "faLocal", "faBudget", "splitBelow", "stepDiv", "rCapFail", "rJump"};
    for (size_t i = 0; i < sizeof dbl / sizeof dbl[0]; ++i)
        if (k == dnames[i]) { *dbl[i] = x; return true; }
    if (k == "freeRot") { P.freeRot = x != 0; return true; }
    return false;
}

uint64_t mixSeed(uint64_t a, uint64_t b, uint64_t c) {
    Rng r(a * 0x100000001B3ULL ^ 0x5DEECE66DULL);
    uint64_t h = r.next();
    r.s ^= b * 0x9E3779B97F4A7C15ULL;
    h ^= r.next();
    r.s ^= c * 0xC2B2AE3D27D4EB4FULL;
    h ^= r.next();
    return h ? h : 1;
}

void makeRot(const io::Problem& pr, int type, double theta, RotShape& out) {
    const io::PieceType& T = pr.types[type];
    out.type = type;
    out.theta = theta;
    out.local = collide::placed(T.col, theta, {0, 0});
    if (T.isCircle) {
        out.obox = {-T.radius, -T.radius, T.radius, T.radius};
    } else {
        const double c = std::cos(theta), s = std::sin(theta);
        geom::AABB b{1e300, 1e300, -1e300, -1e300};
        for (const geom::Vec2& v : T.orig) {
            const geom::Vec2 q = geom::rotate(v, c, s);
            b.x0 = geom::fastMin(b.x0, q.x);
            b.y0 = geom::fastMin(b.y0, q.y);
            b.x1 = geom::fastMax(b.x1, q.x);
            b.y1 = geom::fastMax(b.y1, q.y);
        }
        out.obox = b;
    }
}

State::State(const io::Problem& pr, int policy) : pr_(pr) {
    std::vector<double> d;
    for (const auto& t : pr.types) d.push_back(t.col.diam);
    std::sort(d.begin(), d.end());
    const double med = d.empty() ? 80.0 : d[d.size() / 2];
    cell_ = geom::fastMax(40.0, 0.5 * med);
    for (const auto& t : pr.types) maxHalf_ = std::max(maxHalf_, 0.5 * t.col.diam);
    setPolicy(policy);
}

void State::setPolicy(int policy) {
#ifdef DIRECTIONAL_OBSERVE
    p0::Timer timer(p0::active?&p0::active->rotation:nullptr);
#endif
    policy_ = policy;
    table_.assign(pr_.types.size(), {});
    for (size_t t = 0; t < pr_.types.size(); ++t) {
        const std::vector<double>& A = pr_.types[t].angles[policy];
        table_[t].resize(A.size());
        for (size_t k = 0; k < A.size(); ++k) makeRot(pr_, static_cast<int>(t), A[k], table_[t][k]);
        if (A.empty()) {   // cannot happen (policyAngles is never empty); keep theta = 0 usable
            table_[t].resize(1);
            makeRot(pr_, static_cast<int>(t), 0.0, table_[t][0]);
        }
    }
}

const RotShape& State::rot(int type, double theta, RotShape& tmp) const {
    for (const RotShape& r : table_[type])
        if (r.theta == theta) return r;
    makeRot(pr_, type, theta, tmp);
    return tmp;
}

void State::translateInto(collide::Shape& dst, const collide::Shape& local, geom::Vec2 p) const {
    const size_t n = local.ring.size();
    dst.ring.resize(n);
    for (size_t k = 0; k < n; ++k) dst.ring[k] = {local.ring[k].x + p.x, local.ring[k].y + p.y};
    dst.box = {local.box.x0 + p.x, local.box.y0 + p.y, local.box.x1 + p.x, local.box.y1 + p.y};
    const size_t m = local.poles.size();
    dst.poles.resize(m);
    for (size_t k = 0; k < m; ++k) dst.poles[k] = {{local.poles[k].c.x + p.x, local.poles[k].c.y + p.y}, local.poles[k].r};
    dst.diam = local.diam;
    dst.lam = local.lam;
}

void State::load(const std::vector<validate::Placement>& pls, double Lc) {
#ifdef DIRECTIONAL_OBSERVE
    p0::Timer timer(p0::active?&p0::active->load:nullptr);
#endif
    Lc_ = Lc;
    const int n = static_cast<int>(pls.size());
    items_.assign(n, Item{});
    grid_ = std::make_unique<collide::Grid>(cell_, geom::AABB{0, 0, 3.0 * pr_.L, pr_.W});
    coll_.assign(n, {});
    w_.assign(n, {});
    wDense_.assign(n, 1.0);
    pairs_ = 0;
    RotShape tmp;
    for (int i = 0; i < n; ++i) {
        Item& it = items_[i];
        it.rs = rot(pls[i].type, pls[i].theta, tmp);
        it.p = pls[i].p;
        translateInto(it.world, it.rs.local, it.p);
        grid_->insert(i, it.world.box);
    }
    for (int i = 0; i < n; ++i) {
        grid_->query(items_[i].world.box, near_);
        std::sort(near_.begin(), near_.end());
        for (int j : near_) {
            if (j <= i) continue;
            if (!collide::collide(items_[i].world, items_[j].world)) continue;
            const double o = collide::overlapProxy(items_[i].world, items_[j].world);
#ifdef PENALTY_SCREEN
            screen::exact(items_[i].world.poles.size()*items_[j].world.poles.size());
#endif
            coll_[i].push_back({j, o});
            coll_[j].push_back({i, o});
            ++pairs_;
        }
    }
}

bool State::ifp(const RotShape& rs, geom::AABB& out) const {
    out = {-rs.obox.x0 + kIfpMargin, -rs.obox.y0 + kIfpMargin, Lc_ - rs.obox.x1 - kIfpMargin,
           pr_.W - rs.obox.y1 - kIfpMargin};
    return out.x0 <= out.x1 && out.y0 <= out.y1;
}

geom::Vec2 State::clampIfp(const RotShape& rs, geom::Vec2 p) const {
    geom::AABB b;
    if (!ifp(rs, b)) return p;
    return {geom::fastMin(geom::fastMax(p.x, b.x0), b.x1), geom::fastMin(geom::fastMax(p.y, b.y0), b.y1)};
}

void State::setLc(double Lc) {
    Lc_ = Lc;
    for (int i = 0; i < size(); ++i) {
        const geom::Vec2 q = clampIfp(items_[i].rs, items_[i].p);
        if (q != items_[i].p) move(i, items_[i].rs, q);
    }
}

void State::shrinkAt(double xSplit, double delta) {
    Lc_ -= delta;
    for (int i = 0; i < size(); ++i) {
        geom::Vec2 q = items_[i].p;
        if (q.x > xSplit) q.x -= delta;
        q = clampIfp(items_[i].rs, q);
        if (q != items_[i].p) move(i, items_[i].rs, q);
    }
}

double State::splitCost(double xSplit, double delta, double ub) {
    double sum = 0.0;
    for (int j = 0; j < size(); ++j) {
        const Item& J = items_[j];
        // only shifted items whose shifted colShape can reach x + maxHalf (the right edge of any unshifted item)
        if (!(J.p.x > xSplit) || J.world.box.x0 - delta > xSplit + maxHalf_) continue;
        translateInto(cand_, J.rs.local, {J.p.x - delta, J.p.y});
        grid_->query(cand_.box, near_);
        for (int i : near_) {
            if (i == j || items_[i].p.x > xSplit) continue;
            if (!collide::collide(cand_, items_[i].world)) continue;
            bool already = false;
            for (const Pair& e : coll_[j])
                if (e.j == i) { already = true; break; }
            if (already) continue;
            sum += collide::overlapProxy(cand_, items_[i].world);
            if (sum >= ub) return sum;
        }
    }
    return sum;
}

void State::beginMove(int i) {
    for (const WPair& e : w_[i]) wDense_[e.j] = e.w;
}

void State::endMove(int i) {
#ifdef PENALTY_SCREEN
    screen::complete(*this,i);
#endif
    for (const WPair& e : w_[i]) wDense_[e.j] = 1.0;
}

double State::eval(int i, const RotShape& rs, geom::Vec2 p, double ub) {
    ++evals;
#ifdef PENALTY_SCREEN
    screen::start(*this,i,rs,p,ub);
#endif
#ifdef DIRECTIONAL_OBSERVE
    auto* obs=p0::active;
    auto* phase=obs && obs->phase>=0 ? &obs->phases[obs->phase] : nullptr;
    if (phase) {
        ++phase->count;
        if (obs->pending) obs->finishGap(p0::Clock::now());
        // Sample one in 64 by a fixed hash of the evaluation ordinal.
        // This stream is independent of all optimizer random draws.
        if ((uint64_t(evals)*0x9e3779b97f4a7c15ULL >> 58)==0) {
            auto a=p0::Clock::now();
            translateInto(cand_,rs.local,p);
            auto b=p0::Clock::now();
            grid_->query(cand_.box,near_);
            auto c=p0::Clock::now();
            ++phase->samples;
            phase->neighbours+=near_.size();
            double sum=0, narrow=0, penalty=0;
            for (int j:near_) {
                if (j==i) continue;
                const auto& o=items_[j].world;
                ++phase->tests;
                auto t=p0::Clock::now();
                bool hit=collide::collide(cand_,o);
                auto u=p0::Clock::now();
                narrow+=p0::ms(t,u);
                if (!hit) continue;
                ++phase->hits;
                sum+=wDense_[j]*collide::overlapProxy(cand_,o);
                penalty+=p0::ms(u);
                if (sum>=ub) { ++phase->exits; break; }
            }
            auto end=p0::Clock::now();
            phase->transform+=p0::ms(a,b);
            phase->grid+=p0::ms(b,c);
            phase->collision+=narrow;
            phase->penalty+=penalty;
            phase->other+=p0::ms(c,end)-narrow-penalty;
            obs->gapStart=end;
            obs->pending=true;
            return sum;
        }
    }
#endif
    translateInto(cand_, rs.local, p);
    grid_->query(cand_.box, near_);
    double sum = 0.0;
    for (int j : near_) {
        if (j == i) continue;
        const collide::Shape& o = items_[j].world;
#ifdef PENALTY_SCREEN
        screen::visit(j);
#endif
        if (!collide::collide(cand_, o)) continue;
#if defined(PENALTY_SCREEN) || defined(DIRECTIONAL_OBSERVE)
        // The isolated observers account for a full pole-pair evaluation.
        sum += wDense_[j] * collide::overlapProxy(cand_, o);
#ifdef PENALTY_SCREEN
        screen::hit(wDense_[j],sum,cand_.poles.size()*o.poles.size());
#endif
#ifdef DIRECTIONAL_OBSERVE
        if (phase && sum >= ub) ++phase->exits;
#endif
#else
        // = sum + w * overlapProxy (bit-identical) while below ub; may stop the proxy early above it
        sum = collide::addOverlapBelow(cand_, o, wDense_[j], sum, ub);
#endif
        if (sum >= ub) return sum;
    }
    return sum;
}

void State::collidersAt(int i, const RotShape& rs, geom::Vec2 p, std::vector<int>& out) {
    out.clear();
    translateInto(cand_, rs.local, p);
    grid_->query(cand_.box, near_);
    for (int j : near_)
        if (j != i && collide::collide(cand_, items_[j].world)) out.push_back(j);
    std::sort(out.begin(), out.end());
}

void State::dropPairs(int i) {
    for (const Pair& e : coll_[i]) {
        std::vector<Pair>& v = coll_[e.j];
        for (size_t k = 0; k < v.size(); ++k)
            if (v[k].j == i) { v[k] = v.back(); v.pop_back(); break; }
        --pairs_;
    }
    coll_[i].clear();
}

void State::addPairs(int i) {
    const Item& it = items_[i];
    grid_->query(it.world.box, near_);
    for (int j : near_) {
        if (j == i) continue;
        if (!collide::collide(it.world, items_[j].world)) continue;
        const double o = collide::overlapProxy(it.world, items_[j].world);
#ifdef PENALTY_SCREEN
        screen::exact(it.world.poles.size()*items_[j].world.poles.size());
#endif
        coll_[i].push_back({j, o});
        coll_[j].push_back({i, o});
        ++pairs_;
    }
}

void State::move(int i, const RotShape& rs, geom::Vec2 p) {
    Item& it = items_[i];
    if (&rs != &it.rs) it.rs = rs;
    it.p = p;
    translateInto(it.world, it.rs.local, p);
    grid_->update(i, it.world.box);
    dropPairs(i);
    addPairs(i);
}

void State::collidingItems(std::vector<int>& out) const {
    out.clear();
    for (int i = 0; i < size(); ++i)
        if (!coll_[i].empty()) out.push_back(i);
}

double State::overlap() const {
    double z = 0.0;
    for (int i = 0; i < size(); ++i)
        for (const Pair& e : coll_[i])
            if (e.j > i) z += e.o;
    return z;
}

double State::maxPairOverlap() const {
    double m = 0.0;
    for (int i = 0; i < size(); ++i)
        for (const Pair& e : coll_[i]) m = geom::fastMax(m, e.o);
    return m;
}

void State::clearWeights() {
    for (auto& v : w_) v.clear();
    std::fill(wDense_.begin(), wDense_.end(), 1.0);
}

double* State::wfind(int i, int j) {
    for (WPair& e : w_[i])
        if (e.j == j) return &e.w;
    return nullptr;
}

double State::weight(int i, int j) const {
    for (const WPair& e : w_[i])
        if (e.j == j) return e.w;
    return 1.0;
}

void State::updateWeights(double mL, double mU, double mD) {
#ifdef DIRECTIONAL_OBSERVE
    p0::Timer timer(p0::active?&p0::active->weights:nullptr);
#endif
    const double emax = maxPairOverlap();
    // decay stored weights of pairs that do not collide now (each pair once, from its lower index)
    for (int i = 0; i < size(); ++i) {
        for (WPair& e : w_[i]) {
            if (e.j < i) continue;
            bool hit = false;
            for (const Pair& c : coll_[i])
                if (c.j == e.j) { hit = true; break; }
            if (hit) continue;
            e.w = geom::fastMax(1.0, mD * e.w);
            if (double* o = wfind(e.j, i)) *o = e.w;
        }
    }
    // grow the weights of colliding pairs
    if (emax > 0.0) {
        for (int i = 0; i < size(); ++i)
            for (const Pair& c : coll_[i]) {
                if (c.j < i) continue;
                double* a = wfind(i, c.j);
                const double w0 = a ? *a : 1.0;
                const double w1 = geom::fastMax(1.0, w0 * (mL + (mU - mL) * c.o / emax));
                if (a) *a = w1; else w_[i].push_back({c.j, w1});
                if (double* b = wfind(c.j, i)) *b = w1; else w_[c.j].push_back({i, w1});
            }
    }
    // drop weights back at 1
    for (auto& v : w_)
        v.erase(std::remove_if(v.begin(), v.end(), [](const WPair& e) { return e.w <= 1.0; }), v.end());
}

void State::poses(std::vector<Pose>& out) const {
    out.resize(items_.size());
    for (size_t i = 0; i < items_.size(); ++i) out[i] = {items_[i].rs.theta, items_[i].p};
}

void State::restore(const std::vector<Pose>& ps) {
#ifdef DIRECTIONAL_OBSERVE
    p0::Timer timer(p0::active?&p0::active->restore:nullptr);
#endif
    RotShape tmp;
    for (int i = 0; i < size(); ++i) {
        const Item& it = items_[i];
        if (it.rs.theta == ps[i].theta && it.p == ps[i].p) continue;
        if (it.rs.theta == ps[i].theta) move(i, it.rs, ps[i].p);
        else move(i, rot(it.rs.type, ps[i].theta, tmp), ps[i].p);
    }
}

double State::usedLength() const {
    double l = 0.0;
    for (const Item& it : items_) l = geom::fastMax(l, it.p.x + it.rs.obox.x1);
    return l;
}

std::vector<validate::Placement> State::placements() const {
    std::vector<validate::Placement> out(items_.size());
    for (size_t i = 0; i < items_.size(); ++i) out[i] = {items_[i].rs.type, items_[i].rs.theta, items_[i].p, 0};
    return out;
}

}  // namespace opt
