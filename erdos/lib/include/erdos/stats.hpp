// stats.hpp -- integer counters and deterministic machine-readable JSON.
//
// Counts are uint64_t; JSON keys are emitted in sorted order so the output is
// byte-identical across runs and thread counts. No floating point.
#pragma once

#include <chrono>
#include <cstddef>
#include <cstdint>
#include <map>
#include <string>

namespace erdos {

// JSON string escaping (quotes, backslash, control characters).
inline std::string json_escape(const std::string& s) {
  std::string out;
  out.reserve(s.size() + 2);
  out.push_back('"');
  for (const unsigned char c : s) {
    switch (c) {
      case '"': out += "\\\""; break;
      case '\\': out += "\\\\"; break;
      case '\b': out += "\\b"; break;
      case '\f': out += "\\f"; break;
      case '\n': out += "\\n"; break;
      case '\r': out += "\\r"; break;
      case '\t': out += "\\t"; break;
      default:
        if (c < 0x20) {
          static const char kHex[] = "0123456789abcdef";
          out += "\\u00";
          out.push_back(kHex[c >> 4]);
          out.push_back(kHex[c & 15]);
        } else {
          out.push_back(static_cast<char>(c));
        }
    }
  }
  out.push_back('"');
  return out;
}

class Stats {
 public:
  void add(const std::string& key, std::uint64_t delta = 1) { counts_[key] += delta; }
  void set(const std::string& key, std::uint64_t value) { counts_[key] = value; }
  bool has(const std::string& key) const { return counts_.find(key) != counts_.end(); }
  std::uint64_t get(const std::string& key) const {
    const auto it = counts_.find(key);
    return it == counts_.end() ? 0 : it->second;
  }
  std::size_t size() const { return counts_.size(); }
  bool empty() const { return counts_.empty(); }
  std::uint64_t total() const {
    std::uint64_t sum = 0;
    for (const auto& kv : counts_) sum += kv.second;
    return sum;
  }
  void merge(const Stats& other) {
    for (const auto& kv : other.counts_) counts_[kv.first] += kv.second;
  }
  void clear() { counts_.clear(); }
  const std::map<std::string, std::uint64_t>& counts() const { return counts_; }

  // One-line JSON object, keys sorted.
  std::string to_json() const {
    std::string out = "{";
    bool first = true;
    for (const auto& kv : counts_) {
      if (!first) out.push_back(',');
      first = false;
      out += json_escape(kv.first);
      out.push_back(':');
      out += std::to_string(kv.second);
    }
    out.push_back('}');
    return out;
  }

  // Indented JSON object, keys sorted.
  std::string to_json_pretty() const {
    if (counts_.empty()) return "{}";
    std::string out = "{\n";
    bool first = true;
    for (const auto& kv : counts_) {
      if (!first) out += ",\n";
      first = false;
      out += "  ";
      out += json_escape(kv.first);
      out += ": ";
      out += std::to_string(kv.second);
    }
    out += "\n}";
    return out;
  }

 private:
  std::map<std::string, std::uint64_t> counts_;
};

inline Stats& operator+=(Stats& a, const Stats& b) {
  a.merge(b);
  return a;
}

// Wall-clock stopwatch with integer microsecond resolution.
class Stopwatch {
 public:
  Stopwatch() : start_(std::chrono::steady_clock::now()) {}
  std::uint64_t elapsed_us() const {
    const auto d = std::chrono::steady_clock::now() - start_;
    return static_cast<std::uint64_t>(
        std::chrono::duration_cast<std::chrono::microseconds>(d).count());
  }
  std::uint64_t elapsed_ms() const { return elapsed_us() / 1000; }
  void reset() { start_ = std::chrono::steady_clock::now(); }

 private:
  std::chrono::steady_clock::time_point start_;
};

}  // namespace erdos
