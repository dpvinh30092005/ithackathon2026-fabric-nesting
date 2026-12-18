#include "io/publication.hpp"

#include <atomic>
#include <cerrno>
#include <cstdio>
#include <filesystem>
#include <system_error>

#include <fcntl.h>
#ifdef _WIN32
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <io.h>
#include <process.h>
#include <sys/stat.h>
#else
#include <unistd.h>
#endif

namespace io {
#ifdef NEST_PUBLICATION_TEST
// Linked only by the focused fixture. Production has no runtime fault switch.
bool publicationFault(const char* stage);
#else
static constexpr bool publicationFault(const char*) { return false; }
#endif

namespace {
using Path = std::filesystem::path;

[[noreturn]] void failure(const char* stage, int code = errno) {
    throw std::system_error(code ? code : EIO, std::generic_category(), stage);
}

// Own only a file we created exclusively. Never retry a failed close.
struct Staged {
    Path path;
    bool owned = false;

    ~Staged() {
        if (!owned) return;
#ifdef _WIN32
        const int rc = _wunlink(path.c_str());
#else
        const int rc = ::unlink(path.c_str());
#endif
        if (rc != 0) std::fprintf(stderr, "nest: temporary output cleanup failed (errno=%d)\n", errno);
    }

    std::FILE* create(const Path& target) {
        static std::atomic<unsigned long> serial{0};
#ifdef _WIN32
        const auto pid = _getpid();
#else
        const auto pid = ::getpid();
#endif
        for (int attempt = 0; attempt < 16; ++attempt) {
            path = target;
            path += ".tmp." + std::to_string(pid) + "." + std::to_string(serial.fetch_add(1));
            if (publicationFault("create")) failure("create temporary output", EIO);
#ifdef _WIN32
            const int fd = _wopen(path.c_str(), _O_CREAT | _O_EXCL | _O_WRONLY | _O_BINARY | _O_NOINHERIT,
                                  _S_IREAD | _S_IWRITE);
#else
            const int fd = ::open(path.c_str(), O_CREAT | O_EXCL | O_WRONLY | O_CLOEXEC, 0666);
#endif
            if (fd < 0) {
                if (errno == EEXIST) continue;
                failure("create temporary output");
            }
            owned = true;
#ifdef _WIN32
            if (auto* file = _fdopen(fd, "wb")) return file;
            const int error = errno;
            const int rc = _close(fd);
#else
            if (auto* file = ::fdopen(fd, "wb")) return file;
            const int error = errno;
            const int rc = ::close(fd);
#endif
            if (rc != 0) std::fprintf(stderr, "nest: descriptor close failed (errno=%d)\n", errno);
            failure("open temporary output stream", error);
        }
        failure("temporary output collisions", EEXIST);
    }
};
}  // namespace

void publishFile(const std::string& destination, const std::string& bytes) {
    const Path target(destination);
    Staged stage;
    auto* file = stage.create(target);
    const auto size = bytes.size();
    const auto requested = publicationFault("write") ? size / 2 : size;
    errno = 0;
    const bool written = std::fwrite(bytes.data(), 1, requested, file) == size && !std::ferror(file);
    const int writeError = errno;
    const bool flushed = written && std::fflush(file) == 0 && !publicationFault("flush");
    const int flushError = errno;
    const bool closed = std::fclose(file) == 0 && !publicationFault("close");
    const int closeError = errno;
    if (!written) failure("write temporary output", writeError);
    if (!flushed) failure("flush temporary output", flushError);
    if (!closed) failure("close temporary output", closeError);

    if (publicationFault("replace")) failure("replace output", EIO);
#ifdef _WIN32
    // Same directory. Never allow copy-and-delete or a direct write fallback.
    if (!MoveFileExW(stage.path.c_str(), target.c_str(), MOVEFILE_REPLACE_EXISTING))
        throw std::system_error(static_cast<int>(GetLastError()), std::system_category(), "replace output");
#else
    if (::rename(stage.path.c_str(), target.c_str()) != 0) failure("replace output");
#endif
    stage.owned = false;
}
}  // namespace io
