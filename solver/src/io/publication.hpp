#pragma once

#include <string>

namespace io {

// Caller serializes access to the destination. Throws on failure. A successful
// same-directory replacement is the only commit point (no crash durability).
void publishFile(const std::string& destination, const std::string& bytes);

}  // namespace io
