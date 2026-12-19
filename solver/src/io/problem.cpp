#include "io/problem.hpp"

#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <sstream>

#include <nlohmann/json.hpp>

#include "io/capacity.hpp"
#include "geom/fit.hpp"
#include "geom/offset.hpp"
#include "geom/poles.hpp"

namespace io {

using json = nlohmann::json;

namespace {

[[noreturn]] void bad(const std::string& msg) { throw InputError(msg); }

bool finiteNumber(const json& v) { return v.is_number() && std::isfinite(v.get<double>()); }

geom::Ring parseVertices(const json& verts, const std::string& id) {
    if (!verts.is_array() || verts.size() < 3) bad("piece " + id + ": vertices must be an array of >= 3 points");
    geom::Ring r;
    r.reserve(verts.size());
    for (size_t i = 0; i < verts.size(); ++i) {
        const json& a = verts[i];
        if (!a.is_array() || a.size() != 2 || !finiteNumber(a[0]) || !finiteNumber(a[1]))
            bad("piece " + id + ": vertex " + std::to_string(i) + " is not [x, y]");
        r.push_back({a[0].get<double>(), a[1].get<double>()});
    }
    return r;
}

// ALGO §14.14: a policy none of whose angles lets the piece fit the L x W sheet (rotated bounding
// box) would never place it. Such a policy gets the angle of largest slack and its 180-degree twin.
// When no angle at all fits, scanFit tries to prove it (then the type is marked noFit).
void addFallbackAngles(PieceType& t, double L, double W) {
    const geom::Ring hull = geom::convexHull(t.orig);
    bool missing[4] = {false, false, false, false};
    bool any = false;
    for (int k = 0; k < 4; ++k) {
        bool fits = false;
        for (double th : t.angles[k]) fits = fits || geom::fitSlack(hull, th, L, W) > kFitMargin;
        missing[k] = !fits;
        any = any || !fits;
    }
    if (!any) return;
    const geom::FitScan fs = geom::scanFit(hull, L, W, kFitFlatMargin * L);
    t.noFit = fs.provenNoFit;
    if (!(fs.slack > kFitMargin)) {
        std::fprintf(stderr, "nest: note: piece %s fits the sheet at no policy angle (best slack %.6f mm at %.4f deg)%s\n",
                     t.id.c_str(), fs.slack, fs.theta * 180.0 / M_PI, t.noFit ? ", proven in no orientation" : "");
        return;
    }
    for (int k = 0; k < 4; ++k) {
        if (!missing[k]) continue;
        t.angles[k].push_back(fs.theta);
        t.angles[k].push_back(fs.theta + M_PI);
    }
    std::fprintf(stderr, "nest: note: piece %s fits the sheet at no policy angle of %s%s%s%s; fallback angle %.4f deg "
                 "(%s, slack %.3f mm)\n", t.id.c_str(), missing[0] ? "in4 " : "", missing[1] ? "in2 " : "",
                 missing[2] ? "hull4 " : "", missing[3] ? "mbr4 " : "", fs.theta * 180.0 / M_PI,
                 fs.flat ? "flattest" : "largest slack", fs.slack);
}

void buildPolygonShapes(PieceType& t, double L, double W) {
    const geom::Ring inflated = geom::inflateMiter(t.orig, kColDelta);
    t.col = collide::makeShape(geom::simplifyOutward(inflated, kSimplifyFrac));
    // ALGO §14.14: cap the NFP shape's vertices (outward simplification of colShape, so the
    // nfpShape still contains colShape (+) 0.001; colShape itself stays as is for phase 2).
    if (static_cast<int>(t.col.ring.size()) > kNfpMaxVerts)
        t.nfpShape = geom::inflateMiter(geom::simplifyOutward(t.col.ring, 0.0, kNfpMaxVerts), kNfpExtra);
    else
        t.nfpShape = geom::inflateMiter(t.col.ring, kNfpExtra);
    for (int k = 0; k < 4; ++k) t.angles[k] = geom::policyAngles(t.orig, static_cast<geom::AnglePolicy>(k));
    addFallbackAngles(t, L, W);
}

void buildCircleShapes(PieceType& t, double L, double W) {
    const double rc = t.radius + kColDelta;
    t.col = collide::makeShape(geom::circumscribedPolygon({0, 0}, rc, kCircleSides), false);
    t.col.poles = {geom::Circle{{0, 0}, rc - 1e-6}};
    t.nfpShape = geom::circumscribedPolygon({0, 0}, t.radius + kColDelta + kNfpExtra, kCircleSides);
    for (int k = 0; k < 4; ++k) t.angles[k] = {0.0};
    t.noFit = 2.0 * t.radius > std::fmin(L, W) + 1e-6;   // ALGO §14.14
    if (t.noFit) std::fprintf(stderr, "nest: note: circle %s does not fit the sheet\n", t.id.c_str());
}

}  // namespace

int Problem::typeIndex(const std::string& id) const {
    for (size_t i = 0; i < types.size(); ++i)
        if (types[i].id == id) return static_cast<int>(i);
    return -1;
}

std::string readFile(const std::string& path) {
    std::ifstream in(path, std::ios::binary);
    if (!in) bad("cannot open input " + path);
    std::ostringstream ss;
    ss << in.rdbuf();
    return ss.str();
}

Problem parseProblem(const std::string& text, bool buildShapes) {
    json doc;
    try {
        doc = json::parse(text);
    } catch (const json::exception& e) {
        bad(std::string("invalid JSON: ") + e.what());
    }
    if (!doc.is_object() || !doc.contains("L") || !finiteNumber(doc["L"]) || !doc.contains("W") ||
        !finiteNumber(doc["W"]))
        bad("input needs numeric L and W");
    Problem pr;
    pr.L = doc["L"].get<double>();
    pr.W = doc["W"].get<double>();
    if (!(pr.L > 0 && pr.W > 0)) bad("L and W must be positive");
    if (!doc.contains("pieces") || !doc["pieces"].is_array() || doc["pieces"].empty())
        bad("input needs a non-empty pieces array");

    double offsetSum = 0.0;
    for (const json& p : doc["pieces"]) {
        if (!p.is_object() || !p.contains("id")) bad("piece without id");
        PieceType t;
        t.id = p["id"].is_string() ? p["id"].get<std::string>() : p["id"].dump();
        t.idJson = p["id"].dump();
        const std::string& id = t.id;
        if (pr.typeIndex(id) >= 0) bad("piece " + id + ": duplicate id");
        if (!p.contains("quantity") || !p["quantity"].is_number_integer() || p["quantity"].get<long long>() < 1 ||
            p["quantity"].get<long long>() > 1000000)
            bad("piece " + id + ": quantity must be a positive integer");
        t.quantity = static_cast<int>(p["quantity"].get<long long>());
        if (p.contains("vertices")) {
            t.P = parseVertices(p["vertices"], id);
            double sa = geom::signedArea(t.P);
            // A large common translation can corrupt even a positive raw sum.
            const auto range = capacity::polygonArea(t.P);
            if (!std::isfinite(sa) || sa == 0.0 || std::fabs(sa) < range.lo || std::fabs(sa) > range.hi) {
                auto local = t.P;
                for (auto& v : local) v = v - t.P.front();
                sa = geom::signedArea(local);
            }
            if (!std::isfinite(sa) || sa == 0.0) bad("piece " + id + ": zero or unrepresentable area");
            t.area = std::fabs(sa);
            t.c = geom::centroid(t.P);
            t.orig.resize(t.P.size());
            for (size_t i = 0; i < t.P.size(); ++i) t.orig[i] = t.P[i] - t.c;
            geom::makeCCW(t.orig);
            t.perimeter = geom::perimeter(t.orig);
            if (!geom::isSimple(t.orig))
                std::fprintf(stderr, "nest: warning: piece %s is not a simple polygon\n", id.c_str());
            if (buildShapes) {
                t.offsetArea = geom::offsetAreaLowerBound(t.orig, 0.5);
                buildPolygonShapes(t, pr.L, pr.W);
            } else {
                t.offsetArea = t.area;
            }
        } else if (p.contains("radius") && finiteNumber(p["radius"]) && p["radius"].get<double>() > 0) {
            t.isCircle = true;
            t.radius = p["radius"].get<double>();
            t.area = M_PI * t.radius * t.radius;
            t.perimeter = 2 * M_PI * t.radius;
            t.offsetArea = M_PI * (t.radius + 0.5) * (t.radius + 0.5);
            if (buildShapes) buildCircleShapes(t, pr.L, pr.W);
        } else {
            bad("piece " + id + ": needs vertices or positive radius");
        }
        pr.perSet += t.quantity;
        pr.setArea += t.area * t.quantity;
        offsetSum += t.offsetArea * t.quantity;
        pr.types.push_back(std::move(t));
    }
    if (!(pr.setArea > 0)) bad("total set area is zero");
    capacity::setBounds(pr, offsetSum);
    // Preserve main's separate noFit veto pending R2 review of the tolerated sheet.
    for (const PieceType& t : pr.types)
        if (t.noFit) {
            pr.ubGap = 0;
            pr.targetHint = 0;
        }
    return pr;
}

Problem readProblem(const std::string& path, bool buildShapes) { return parseProblem(readFile(path), buildShapes); }

Problem coarseCopy(const Problem& pr, int maxVerts) {
    Problem c = pr;
    for (PieceType& t : c.types) {
        if (t.isCircle || t.col.ring.size() < 3) continue;
        // hull of a CCW ring is CCW and convex; outward simplification of a convex ring only
        // extends edges, so it stays convex and contains the hull
        const geom::Ring hull = geom::simplifyOutward(geom::convexHull(t.col.ring), 0.0, maxVerts);
        t.col = collide::makeShape(hull, false);
        t.nfpShape = geom::inflateMiter(hull, kNfpExtra);
    }
    return c;
}

std::string fmt12(double v) {
    char buf[64];
    std::snprintf(buf, sizeof buf, "%.12f", v);
    return buf;
}

double round12(double v) {
    char buf[64];
    std::snprintf(buf, sizeof buf, "%.12f", v);
    return std::strtod(buf, nullptr);
}

geom::Ring outputVertices(const PieceType& t, double theta, geom::Vec2 p) {
    if (t.isCircle) return {geom::Vec2{round12(p.x), round12(p.y)}};
    const double c = std::cos(theta), s = std::sin(theta);
    geom::Ring q(t.P.size());
    for (size_t i = 0; i < t.P.size(); ++i) {
        const geom::Vec2 v = p + geom::rotate(t.P[i] - t.c, c, s);
        q[i] = {round12(v.x), round12(v.y)};
    }
    return q;
}

}  // namespace io
