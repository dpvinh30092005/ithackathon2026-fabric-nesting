// Exercise the actual CLI publishers, including their private lock and metadata,
// without exporting test accessors from nest or running either search phase.
#define main nest_cli_main
#include "../src/main.cpp"
#undef main

#include <atomic>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <stdexcept>

#ifdef _WIN32
#ifndef NOMINMAX
#define NOMINMAX
#endif
#include <windows.h>
#include <process.h>
#else
#include <unistd.h>
#endif

namespace fs = std::filesystem;
namespace {
#define REQUIRE(x) do { if (!(x)) throw std::runtime_error(#x); } while (false)
const char* fault = "";
std::mutex gate;
std::condition_variable cv;
bool rendezvous = false, staged = false, exiting = false;
const char* input = R"({"L":100,"W":100,"pieces":[{"id":"disk","quantity":1,"radius":2}]})";

std::vector<validate::Placement> circles(int n) {
    std::vector<validate::Placement> result;
    for (int i = 0; i < n; ++i) result.push_back({0, 0, {5.0 + 10*i, 5}, i+1});
    return result;
}

template<class F> void fails(F action, const char* stage) {
    try {
        action();
    } catch (const std::system_error& e) {
        REQUIRE(std::strstr(e.what(), stage));
        std::printf("expected %s\n", e.what());
        return;
    }
    throw std::runtime_error("missing publication error");
}

void initial(Output& out) {
    std::lock_guard<std::mutex> lk(out.m);
    out.writeLocked(io::Problem{}, {});
}
}  // namespace

namespace io {
bool publicationFault(const char* stage) {
    if (rendezvous && !std::strcmp(stage, "replace")) {
        std::unique_lock<std::mutex> lock(gate);
        staged = true;
        cv.notify_one();
        cv.wait(lock, [] { return exiting; });
    }
    return !std::strcmp(fault, stage);
}
}  // namespace io

int main(int argc, char** argv) try {
    REQUIRE(argc == 2 || argc == 3);
    const fs::path dir(argv[1]);
    REQUIRE(fs::create_directory(dir));
    const auto pr = io::parseProblem(input);
    Output out;
    out.t0 = Clock::now();
    out.path = (dir / "output.json").string();
    const auto bytes = [&] { return io::readFile(out.path); };
    const auto expect = [&](int n) {
        REQUIRE(out.n == n);
        REQUIRE(bytes() == io::layoutJson(pr, circles(n)));
    };
    if (argc == 3) {
        // Separate process: drive the real watchdog exit during a staged write.
        initial(out);
        publish(out, pr, circles(1), 1, 7);
        if (std::string(argv[2]) == "failure") fault = "replace";
        rendezvous = true;
        std::thread watchdog([&] {
            {
                std::unique_lock<std::mutex> lock(gate);
                cv.wait(lock, [] { return staged; });
                if (bytes() != io::layoutJson(pr, circles(1))) std::_Exit(9);
                exiting = true;
                cv.notify_one();
            }
            out.watchdogExit();
        });
        try { publishStrict(out, pr, circles(2), 2); }
        catch (const std::system_error&) {}
        watchdog.join();
        return 8;
    }

    // The first exclusive-create candidate already exists and must survive.
#ifdef _WIN32
    const auto pid = _getpid();
#else
    const auto pid = ::getpid();
#endif
    const auto foreign = out.path + ".tmp." + std::to_string(pid) + ".0";
    std::ofstream(foreign) << "foreign";
    initial(out);
    REQUIRE(io::readFile(foreign) == "foreign");
    REQUIRE(fs::remove(foreign));
    io::publishFile((dir / "input.json").string(), input);
    expect(0);
    fs::copy_file(out.path, dir / "empty.json");
    publish(out, pr, circles(1), 1, 7);
    expect(1);
    const auto old = bytes();
    REQUIRE(!publishStrict(out, pr, circles(1), 1));
    REQUIRE(!publishStrict(out, pr, circles(1), 2));
    auto invalid = circles(2);
    invalid[1].p = invalid[0].p;
    REQUIRE(!publishStrict(out, pr, invalid, 2));
    publish(out, pr, invalid, 2, 9);  // repaired to a tie
    REQUIRE(!out.publicationFailed);
    expect(1);

    for (auto stage : {"create", "write", "flush", "close", "replace"}) {
        fault = stage;
        // Each failure is checked against both real publishers.
        fails([&] { publish(out, pr, circles(2), 2, 9); }, stage);
        REQUIRE(out.publicationFailed && out.n0 == 1 && out.variant == 7);
        expect(1);
        fails([&] { publishStrict(out, pr, circles(2), 2); }, stage);
        REQUIRE(out.n0 == 1 && out.variant == 7 && bytes() == old);
        expect(1);
        Output fresh;
        fresh.path = (dir / "never.json").string();
        fails([&] { initial(fresh); }, stage);
        REQUIRE(!fs::exists(fresh.path) && fresh.publicationFailed);
        for (const auto& e : fs::directory_iterator(dir))
            REQUIRE(e.path().filename().string().find(".tmp.") == std::string::npos);
    }
    fault = "";
    fails([&] { io::publishFile((dir / "absent" / "x").string(), old); }, "create");
    const auto blocked = dir / "blocked";
    REQUIRE(fs::create_directory(blocked));
    fails([&] { io::publishFile(blocked.string(), old); }, "replace");
    REQUIRE(fs::is_directory(blocked));
#ifdef _WIN32
    // Allow writes but deny deletion. A truncate-on-rename-error fallback
    // would be able to overwrite this file.
    HANDLE held = CreateFileW(fs::path(out.path).c_str(), GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE,
                              nullptr, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, nullptr);
    REQUIRE(held != INVALID_HANDLE_VALUE);
    fails([&] { publishStrict(out, pr, circles(2), 2); }, "replace");
    REQUIRE(CloseHandle(held));
    expect(1);
#endif
    fs::copy_file(out.path, dir / "retained.json");
    // Synthetic already-fitting starts reach the real callback without search.
    place::Kinds kinds(pr);
    place::NfpCache cache(kinds);
    place::PortfolioResult p1;
    p1.n = 1;
    p1.bestVariant = 0;
    p1.best.items = circles(1);
    p1.variants.resize(2);
    for (auto& v : p1.variants) v.res.strips[2].items = circles(2);
    std::atomic<bool> cancelled{true};
    opt::ImproveConfig cfg;
    cfg.threads = 2;
    cfg.dl.cancel = &cancelled;
    std::atomic<int> calls{0};
    const auto callback = [&](const auto& placements, int n) {
        ++calls;
        const bool advanced = publishStrict(out, pr, placements, n);
        cancelled = true;
        return advanced;
    };
    const auto stopped = opt::improve(pr, cache, p1, cfg, callback);
    REQUIRE(stopped.n == 1 && calls == 0 && stopped.gains.empty() && stopped.error.empty());
    expect(1);
    cancelled = false;
    fault = "replace";
    const auto failed = opt::improve(pr, cache, p1, cfg, callback);
    REQUIRE(failed.n == 1 && calls == 2 && failed.gains.empty() && !failed.error.empty());
    expect(1);
    fault = "";
    const auto success = opt::improve(pr, cache, p1, cfg, callback);
    REQUIRE(success.n == 2 && calls == 3 && success.gains.size() == 1 && success.error.empty());
    expect(2);
    REQUIRE(out.publicationFailed);  // subsequent success cannot mask the error
    std::vector<std::thread> workers;
    std::atomic<int> winners{0};
    for (int n : {3, 5, 4, 6, 5, 6, 3, 4}) workers.emplace_back([&, n] {
        if (publishStrict(out, pr, circles(n), n) && n == 6) ++winners;
    });
    for (auto& t : workers) t.join();
    REQUIRE(winners == 1 && out.n0 == 1 && out.variant == 7);
    expect(6);
    for (const auto& e : fs::directory_iterator(dir))
        REQUIRE(e.path().filename().string().find(".tmp.") == std::string::npos);
    out.summaryLocked("");
    std::puts("PASS publication, metadata, faults, cleanup and competing workers");
    return 0;
} catch (const std::exception& e) {
    std::fprintf(stderr, "FAIL %s\n", e.what());
    return 1;
}
