// bitset_graph.hpp -- exact small-graph operations on at most 128 vertices.
//
// Header-only, C++17, no dependencies. The adjacency matrix is stored as one
// 128-bit bitset per vertex (two 64-bit words). Every operation is exact
// integer arithmetic: no floating point is used anywhere in this header.
//
// Subset-enumeration routines (clique, independence, triangle-free set) are
// exponential in the worst case; they are intended for the small n used by
// the Erdos workers and are documented where that matters.
#pragma once

#include <algorithm>
#include <array>
#include <cstddef>
#include <cstdint>
#include <sstream>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

namespace erdos {

namespace detail {
inline int popcount64(std::uint64_t x) { return __builtin_popcountll(x); }
inline int ctz64(std::uint64_t x) { return __builtin_ctzll(x); }
}  // namespace detail

// A fixed set of at most 128 elements. Bit i lives in word i / 64.
class Bits {
 public:
  static constexpr int kBits = 128;

  constexpr Bits() : lo_(0), hi_(0) {}
  constexpr Bits(std::uint64_t lo, std::uint64_t hi) : lo_(lo), hi_(hi) {}

  // Bits 0 .. n-1 (n is clamped to [0, kBits]).
  static Bits below(int n) {
    if (n <= 0) return Bits();
    if (n >= kBits) return Bits(~0ull, ~0ull);
    if (n < 64) return Bits((1ull << n) - 1, 0);
    if (n == 64) return Bits(~0ull, 0);
    return Bits(~0ull, (1ull << (n - 64)) - 1);
  }
  static Bits singleton(int i) {
    Bits b;
    b.set(i);
    return b;
  }
  // Bits lo .. hi-1.
  static Bits range(int lo, int hi) {
    if (hi <= lo) return Bits();
    return below(hi) & ~below(lo);
  }

  bool test(int i) const {
    check_index(i);
    return ((i < 64 ? lo_ : hi_) >> (i & 63)) & 1ull;
  }
  void set(int i) {
    check_index(i);
    (i < 64 ? lo_ : hi_) |= 1ull << (i & 63);
  }
  void reset(int i) {
    check_index(i);
    (i < 64 ? lo_ : hi_) &= ~(1ull << (i & 63));
  }
  void flip(int i) {
    check_index(i);
    (i < 64 ? lo_ : hi_) ^= 1ull << (i & 63);
  }

  bool any() const { return (lo_ | hi_) != 0; }
  bool none() const { return !any(); }
  int count() const { return detail::popcount64(lo_) + detail::popcount64(hi_); }

  // Lowest set bit, or -1 when empty.
  int first() const {
    if (lo_) return detail::ctz64(lo_);
    if (hi_) return 64 + detail::ctz64(hi_);
    return -1;
  }
  // Smallest set bit strictly greater than i, or -1.
  int next(int i) const { return (*this & range(i + 1, kBits)).first(); }

  std::uint64_t lo() const { return lo_; }
  std::uint64_t hi() const { return hi_; }

  Bits& operator&=(const Bits& o) { lo_ &= o.lo_; hi_ &= o.hi_; return *this; }
  Bits& operator|=(const Bits& o) { lo_ |= o.lo_; hi_ |= o.hi_; return *this; }
  Bits& operator^=(const Bits& o) { lo_ ^= o.lo_; hi_ ^= o.hi_; return *this; }
  Bits& operator-=(const Bits& o) { lo_ &= ~o.lo_; hi_ &= ~o.hi_; return *this; }

  friend Bits operator&(Bits a, const Bits& b) { return a &= b; }
  friend Bits operator|(Bits a, const Bits& b) { return a |= b; }
  friend Bits operator^(Bits a, const Bits& b) { return a ^= b; }
  friend Bits operator-(Bits a, const Bits& b) { return a -= b; }
  friend Bits operator~(Bits a) { return Bits(~a.lo_, ~a.hi_); }

  bool operator==(const Bits& o) const { return lo_ == o.lo_ && hi_ == o.hi_; }
  bool operator!=(const Bits& o) const { return !(*this == o); }

 private:
  static void check_index(int i) {
    if (i < 0 || i >= kBits) throw std::out_of_range("Bits: index out of range");
  }
  std::uint64_t lo_;
  std::uint64_t hi_;
};

// Simple undirected graph on n <= 128 vertices. Self-loops and multi-edges are
// rejected. All queries are exact.
class BitsetGraph {
 public:
  static constexpr int kMaxN = Bits::kBits;

  BitsetGraph() = default;
  explicit BitsetGraph(int n) : n_(checked_n(n)) {}

  int order() const { return n_; }
  bool empty() const { return n_ == 0; }

  // Removes every edge, keeping the vertex count.
  void clear_edges() {
    for (int v = 0; v < n_; ++v) adj_[v] = Bits();
  }

  // Returns true iff the edge was added (false if it was already present).
  bool add_edge(int u, int v) {
    check_pair(u, v);
    if (adj_[u].test(v)) return false;
    adj_[u].set(v);
    adj_[v].set(u);
    return true;
  }
  // Returns true iff the edge was removed.
  bool remove_edge(int u, int v) {
    check_pair(u, v);
    if (!adj_[u].test(v)) return false;
    adj_[u].reset(v);
    adj_[v].reset(u);
    return true;
  }
  bool has_edge(int u, int v) const {
    check_vertex(u);
    check_vertex(v);
    return adj_[u].test(v);
  }
  int degree(int v) const {
    check_vertex(v);
    return adj_[v].count();
  }
  int edge_count() const {
    int sum = 0;
    for (int v = 0; v < n_; ++v) sum += adj_[v].count();
    return sum / 2;
  }
  Bits neighbors(int v) const {
    check_vertex(v);
    return adj_[v];
  }

  std::vector<std::pair<int, int>> edges() const {
    std::vector<std::pair<int, int>> out;
    out.reserve(static_cast<std::size_t>(edge_count()));
    for (int u = 0; u < n_; ++u) {
      Bits rest = adj_[u] & Bits::range(u + 1, n_);
      while (rest.any()) {
        int v = rest.first();
        rest.reset(v);
        out.emplace_back(u, v);
      }
    }
    return out;
  }

  BitsetGraph complement() const {
    BitsetGraph g(n_);
    const Bits all = Bits::below(n_);
    for (int v = 0; v < n_; ++v) {
      Bits c = all & ~adj_[v];
      c.reset(v);
      g.adj_[v] = c;
    }
    return g;
  }

  // True iff the vertex set spans a triangle.
  bool has_triangle_in(const Bits& set) const {
    Bits t = set & Bits::below(n_);
    while (t.any()) {
      int a = t.first();
      t.reset(a);
      Bits x = adj_[a] & t;
      while (x.any()) {
        int b = x.first();
        x.reset(b);
        if ((adj_[b] & x).any()) return true;
      }
    }
    return false;
  }
  bool has_triangle() const { return has_triangle_in(Bits::below(n_)); }
  bool is_triangle_free() const { return !has_triangle(); }

  // Number of triangles; each triangle is counted exactly once.
  int triangle_count() const {
    int total = 0;
    for (int u = 0; u < n_; ++u) {
      Bits rest = adj_[u] & Bits::range(u + 1, n_);
      while (rest.any()) {
        int v = rest.first();
        rest.reset(v);
        total += (adj_[v] & rest).count();
      }
    }
    return total;
  }

  bool has_clique(int k) const {
    if (k <= 0) return true;
    return has_clique_rec(Bits::below(n_), k);
  }
  // Exact maximum clique (exponential worst case).
  int clique_number() const {
    int best = 0;
    max_clique_rec(0, Bits::below(n_), best);
    return best;
  }
  bool has_independent_set(int k) const { return complement().has_clique(k); }
  int independence_number() const { return complement().clique_number(); }
  bool is_K_free(int t) const { return !has_clique(t); }

  // Is there a k-set spanning no triangle? (Equivalently: does some k-set
  // fail the "contains a triangle" property?) Exponential worst case.
  bool has_triangle_free_set(int k) const {
    if (k <= 0) return true;
    if (k > n_) return false;
    return triangle_free_rec(Bits(), Bits::below(n_), k);
  }
  // True iff every k-subset spans a triangle. Vacuously true for k > n.
  bool every_k_set_has_triangle(int k) const { return !has_triangle_free_set(k); }

  static BitsetGraph from_edges(int n, const std::vector<std::pair<int, int>>& es) {
    BitsetGraph g(n);
    for (const auto& e : es) {
      if (!g.add_edge(e.first, e.second))
        throw std::invalid_argument("BitsetGraph: duplicate edge");
    }
    return g;
  }

  // Parse whitespace/comma separated "u-v" tokens. A token starting with '#'
  // skips the rest of its line. Throws std::invalid_argument on malformed or
  // duplicate edges and std::out_of_range on vertices outside [0, n).
  static BitsetGraph from_edge_list(int n, const std::string& text) {
    BitsetGraph g(n);
    std::istringstream in(text);
    std::string tok;
    while (in >> tok) {
      if (!tok.empty() && tok[0] == '#') {
        std::string rest;
        std::getline(in, rest);
        continue;
      }
      while (!tok.empty() && (tok.back() == ',' || tok.back() == ';')) tok.pop_back();
      if (tok.empty()) continue;
      const std::size_t dash = tok.find('-');
      if (dash == std::string::npos || tok.find('-', dash + 1) != std::string::npos)
        throw std::invalid_argument("BitsetGraph: bad edge token: " + tok);
      const int u = parse_vertex(tok.substr(0, dash));
      const int v = parse_vertex(tok.substr(dash + 1));
      if (!g.add_edge(u, v))
        throw std::invalid_argument("BitsetGraph: duplicate edge: " + tok);
    }
    return g;
  }

  // Lexicographically sorted "u-v" tokens, space separated.
  std::string to_edge_list() const {
    std::ostringstream os;
    bool first = true;
    for (const auto& e : edges()) {
      if (!first) os << ' ';
      first = false;
      os << e.first << '-' << e.second;
    }
    return os.str();
  }

  bool operator==(const BitsetGraph& o) const {
    if (n_ != o.n_) return false;
    for (int v = 0; v < n_; ++v)
      if (adj_[v] != o.adj_[v]) return false;
    return true;
  }
  bool operator!=(const BitsetGraph& o) const { return !(*this == o); }

 private:
  static int checked_n(int n) {
    if (n < 0 || n > kMaxN)
      throw std::invalid_argument("BitsetGraph: vertex count outside [0, 128]");
    return n;
  }
  void check_vertex(int v) const {
    if (v < 0 || v >= n_)
      throw std::out_of_range("BitsetGraph: vertex out of range");
  }
  void check_pair(int u, int v) const {
    check_vertex(u);
    check_vertex(v);
    if (u == v) throw std::invalid_argument("BitsetGraph: self-loop");
  }
  static int parse_vertex(const std::string& s) {
    if (s.empty()) throw std::invalid_argument("BitsetGraph: empty vertex");
    std::size_t pos = 0;
    long value = 0;
    try {
      value = std::stol(s, &pos);
    } catch (const std::exception&) {
      throw std::invalid_argument("BitsetGraph: bad vertex: " + s);
    }
    if (pos != s.size() || value < 0 || value > kMaxN)
      throw std::invalid_argument("BitsetGraph: bad vertex: " + s);
    return static_cast<int>(value);
  }

  bool has_clique_rec(Bits cand, int need) const {
    if (need == 0) return true;
    if (cand.count() < need) return false;
    while (cand.any()) {
      const int v = cand.first();
      cand.reset(v);
      if (has_clique_rec(cand & adj_[v], need - 1)) return true;
    }
    return false;
  }
  void max_clique_rec(int size, Bits cand, int& best) const {
    if (size + cand.count() <= best) return;
    if (cand.none()) {
      best = std::max(best, size);
      return;
    }
    while (cand.any()) {
      if (size + cand.count() <= best) return;
      const int v = cand.first();
      cand.reset(v);
      max_clique_rec(size + 1, cand & adj_[v], best);
    }
  }
  bool has_edge_in(const Bits& s) const {
    Bits t = s;
    while (t.any()) {
      const int v = t.first();
      t.reset(v);
      if ((adj_[v] & t).any()) return true;
    }
    return false;
  }
  bool triangle_free_rec(Bits chosen, Bits cand, int need) const {
    if (need == 0) return true;
    if (cand.count() < need) return false;
    while (cand.any()) {
      const int v = cand.first();
      cand.reset(v);
      // Adding v creates a triangle iff chosen & N(v) spans an edge.
      if (!has_edge_in(chosen & adj_[v])) {
        if (triangle_free_rec(chosen | Bits::singleton(v), cand, need - 1))
          return true;
      }
    }
    return false;
  }

  int n_ = 0;
  std::array<Bits, kMaxN> adj_{};
};

}  // namespace erdos
