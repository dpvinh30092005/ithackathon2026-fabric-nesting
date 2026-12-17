// Fixed-target component harness. No production publication, bound pruning or GLS.
#include "lookahead.hpp"
#include "io/layout.hpp"
#include "place/portfolio.hpp"
#include <nlohmann/json.hpp>
#include <algorithm>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <limits>

namespace {
using namespace place;
using namespace place::l0;
using Json = nlohmann::json;
using Clock = Deadline::Clock;
using namespace std::chrono_literals;

double elapsed(Clock::time_point start) {
    return std::chrono::duration<double>(Clock::now() - start).count();
}

void save(const std::filesystem::path& file, const std::string& bytes) {
    std::ofstream out;
    out.exceptions(std::ios::badbit | std::ios::failbit);
    out.open(file, std::ios::binary);
    out << bytes;
    out.close();
}

Result attempt(const io::Problem& p, NfpCache& cache, int n, BlfConfig cfg, Deadline dl) {
#ifdef D3_LOOKAHEAD
    return construct(p, cache, n, cfg, dl);
#else
    Result r;
    auto layout = blf(p, cache, n, cfg, nullptr, 0, dl, &r.work);
    if (dl.expired()) r.status = Status::cancelled;
    else if (!layout) r.status = Status::exhausted;
    else { r.status = Status::complete; r.layout = std::move(*layout); }
    return r;
#endif
}

Json record(int v, const Result& r) {
    const auto& s = r.stats;
    return {{"variant",v},{"status",name(r.status)},{"error",r.error},
        {"construction_s",r.work.seconds},{"clips_s",r.work.clipSeconds},{"regions",r.work.regions},
        {"placements_including_trials",r.work.placements},{"rejected_vertices",r.work.rejected},
        {"copies",s.copies.count},{"copy_s",s.copies.seconds},{"copied_payload_lower_bytes",s.copies.payloadBytes},
        {"transitions",s.transitions},{"alternatives",s.alternatives},{"extra_orientations",s.orientations},
        {"equivalent",s.equivalent},{"adjacent",s.adjacent},{"probes",s.attempts},
        {"successful",s.successful},{"failed",s.failed},{"cancelled",s.cancelled},{"errors",s.errors},
        {"comparable_pairs",s.comparable},{"strict",s.strict},{"ties",s.ties},{"plateaus",s.plateaus},
        {"rescued",s.rescued},{"decisions",s.decisions},{"accepted",s.accepted},{"replayed",s.replayed},
        {"skipped_overlaps",s.skipped}};
}

std::string certify(const io::Problem& p, const std::vector<validate::Placement>& items, int sets) {
    const auto bytes = io::layoutJson(p, items);
    const auto parsed = io::parseLayout(p, bytes);
    const auto original = validate::check(p, items);
    const auto reread = validate::check(p, parsed.placements);
    if (!parsed.errors.empty() || !original.ok || !reread.ok || original.sets != sets || reread.sets != sets)
        throw std::runtime_error("invalid native layout or serialized round trip");
    return bytes;
}

// The strip has already passed validation. Discard out-of-sheet occurrences,
// then take the first n*q of each type without changing any transform.
int extract(const io::Problem& p, const Layout& layout, int n, std::vector<validate::Placement>& items) {
    std::vector<int> counts(p.types.size());
    for (const auto& item : layout.items) {
        if (usedLength(p, {item}) > p.L) continue;
        items.push_back(item);
        ++counts[item.type];
    }
    for (size_t t = 0; t < counts.size(); ++t) n = std::min(n, counts[t] / p.types[t].quantity);
    std::fill(counts.begin(), counts.end(), 0);
    items.erase(std::remove_if(items.begin(), items.end(), [&](const auto& item) {
        return ++counts[item.type] > n * p.types[item.type].quantity;
    }), items.end());
    assignSets(p, items);
    return n;
}

int run(Clock::time_point start, const std::string& mode, const std::string& input,
        int n, const std::filesystem::path& dir) {
#ifdef D3_LOOKAHEAD
    if (mode != "L") throw std::invalid_argument("expected L");
#else
    if (mode != "G" && mode != "P") throw std::invalid_argument("expected G or P");
#endif
    if (n < 1 || !std::filesystem::create_directory(dir)) throw std::invalid_argument("bad target or existing output");
    const auto dl = Deadline::at(start + 10s);
    const auto end = Deadline::at(start + 11500ms);
    Json results = {{"arm",mode},{"target",n},{"workers",1},{"seed",1},{"variants",Json::array()}};
    double shortest = std::numeric_limits<double>::infinity();
    int bestSets = -1;
    std::string stripBytes, sheetBytes, failure;
    {
        auto p = io::readProblem(input);
        Kinds kinds(p); NfpCache cache(kinds);
        auto domain = p;
        results["setup_s"] = elapsed(start);
        for (int v = 0; v < (mode == "G" ? 1 : 256) && !dl.expired(); ++v) {
            const auto cfg = variantConfig(v, 1);
            const auto r = attempt(p, cache, n, cfg, dl);
            auto& row = results["variants"].emplace_back(record(v, r));
            row["finish_s"] = elapsed(start);
            if (r.status == Status::error) { failure = "internal"; break; }
            if (r.status == Status::cancelled || dl.expired()) {
                row["status"] = "cancelled";
                row["finish_s"] = elapsed(start);
                break;
            }
            if (r.status == Status::exhausted) continue;
            const auto beforeCheck = Clock::now();
            const double len = usedLength(p, r.layout.items);
            if (!std::isfinite(len) || len <= 0 || len > 3*p.L || std::abs(len-r.layout.length) > 1e-8)
                throw std::runtime_error("inconsistent length");
            domain.L = len;
            auto strip = certify(domain, r.layout.items, n);
            if (end.expired()) { failure = "late_strip"; break; }
            std::vector<validate::Placement> subset;
            const int sets = extract(p, r.layout, n, subset);
            auto sheet = certify(p, subset, sets);
            if (end.expired()) { failure = "late_sheet"; break; }
            row["validation_s"] = elapsed(beforeCheck);
            row["certified_s"] = elapsed(start);
            row["length"] = len;
            row["sets"] = sets;
            if (len < shortest) {
                shortest = len;
                stripBytes = std::move(strip);
                results["strip_variant"] = v;
            }
            if (sets > bestSets) {
                bestSets = sets;
                sheetBytes = std::move(sheet);
                results["sheet_variant"] = v;
            }
        }
        results["search_stop_s"] = elapsed(start);
        results["ceiling"] = results["variants"].size() == 256 && !dl.expired();
        results["nfp_count"] = cache.computed();
        results["nfp_s"] = cache.computeSeconds();
    }
    if (failure.empty() && bestSets < 0) failure = "missing";
    if (bestSets >= 0) {
        results["length"] = shortest;
        results["sets"] = bestSets;
        save(dir/"strip.json", stripBytes);
        save(dir/"sheet.json", sheetBytes);
    }
    if (end.expired() && failure.empty()) failure = "late_export";
    results["error"] = failure;
    results["internal_s"] = elapsed(start);
    save(dir/"result.json", results.dump(2));
    return failure.empty() && elapsed(start) <= 12.0 ? 0 : 1;
}
}  // namespace

int main(int argc, char** argv) {
    const auto start = Clock::now();
    try {
        if (argc != 5) throw std::invalid_argument("ARM INPUT TARGET NEW_DIRECTORY");
        return run(start, argv[1], argv[2], std::stoi(argv[3]), argv[4]);
    } catch (const std::exception& ex) {
        std::cerr << ex.what() << '\n';
        return 2;
    }
}
