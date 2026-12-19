// Problem model, preprocessing per piece type, and JSON input/output (docs/ALGO.md §2, §6).
#pragma once

#include <array>
#include <stdexcept>
#include <string>
#include <vector>

#include "collide/collide.hpp"
#include "geom/polygon.hpp"
#include "geom/vec.hpp"

namespace io {

// Gap model constants (ALGO §2).
constexpr double kColDelta = 0.501;        // colShape offset
constexpr double kNfpExtra = 0.001;        // nfpShape = colShape offset by this
constexpr double kSimplifyFrac = 0.0025;   // outward simplification area budget
constexpr int kCircleSides = 32;
// ALGO §14.14: nfpShape vertex cap (NFP cost grows ~quadratically with the vertex counts; the
// training pieces have <= 43 colShape vertices, so the cap never binds there).
constexpr int kNfpMaxVerts = 48;
constexpr double kFitMargin = 1e-3;        // mm of slack a fallback angle needs in the sheet
constexpr double kFitFlatMargin = 0.01;    // fallback angle: flattest pose with L - w >= 0.01 L (geom::scanFit)

struct PieceType {
    std::string id;          // input id as a string (string ids verbatim, other JSON dumped)
    std::string idJson;      // the id re-serialised as JSON, echoed in the output
    int quantity = 0;
    bool isCircle = false;
    double radius = 0.0;
    geom::Ring P;            // input vertices, input order (polygons only)
    geom::Vec2 c;            // shoelace centroid of P (polygons); (0,0) for circles
    geom::Ring orig;         // P - c, made CCW; empty for circles (use radius)
    double area = 0.0;       // exact area (pi r^2 for circles)
    double perimeter = 0.0;
    double offsetArea = 0.0; // 0.5 mm offset estimate for the starting target only
    geom::Ring nfpShape;     // inflateMiter(col.ring capped at kNfpMaxVerts vertices, 0.001), local frame
    collide::Shape col;      // colShape = simplifyOutward(inflateMiter(orig, 0.501), 0.0025)
    // Indexed by geom::AnglePolicy. A policy none of whose angles fits the sheet gets the angle of
    // largest slack and its 180-degree twin appended (ALGO §14.14).
    std::array<std::vector<double>, 4> angles;
    bool noFit = false;      // main's fit test veto (tolerated-sheet proof pending R2)
};

struct Problem {
    double L = 0.0, W = 0.0;
    std::vector<PieceType> types;
    double setArea = 0.0;     // A_set
    long long perSet = 0;     // pieces per set
    long long ub = 0;         // tolerated sheet / original area (LLONG_MAX if unavailable)
    long long ubGap = 0;      // S2 capacity, then main's separate noFit veto
    long long targetHint = 0; // heuristic starting scale only, zero if unset
    int typeIndex(const std::string& id) const;   // -1 if absent
};

struct InputError : std::runtime_error {
    using std::runtime_error::runtime_error;
};

// Parse and preprocess. Throws InputError with a readable message on malformed input.
// buildShapes = false skips offsets, poles and angle lists (orig, c, areas are still set).
Problem parseProblem(const std::string& jsonText, bool buildShapes = true);
Problem readProblem(const std::string& path, bool buildShapes = true);
std::string readFile(const std::string& path);   // throws InputError

// ALGO §14.14 coarse floor: a copy whose polygon types have colShape = the convex hull of colShape,
// outward-simplified to <= maxVerts vertices (a superset, so a layout that keeps these shapes apart
// is valid for the original problem), no poles, and nfpShape from it. Convex shapes make every NFP
// cheap; orig, angles and the rest are unchanged.
Problem coarseCopy(const Problem&, int maxVerts);
constexpr int kCoarseMaxVerts = 12;

// %.12f, the output format (ALGO §2), and the double that a reader gets back from it.
std::string fmt12(double v);
double round12(double v);

// Output vertices Q_i = p + Rot(theta) (P_i - c) from the original input vertices, rounded
// exactly as written to the output file. Circles: one point, the centre p.
geom::Ring outputVertices(const PieceType&, double theta, geom::Vec2 p);

}  // namespace io
