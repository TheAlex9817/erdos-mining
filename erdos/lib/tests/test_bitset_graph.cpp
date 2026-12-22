#include <erdos/bitset_graph.hpp>

#include "check.hpp"

#include <cstdint>
#include <random>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

using erdos::Bits;
using erdos::BitsetGraph;

namespace {

BitsetGraph cycle(int n) {
  BitsetGraph g(n);
  for (int i = 0; i < n; ++i) g.add_edge(i, (i + 1) % n);
  return g;
}

BitsetGraph complete(int n) {
  BitsetGraph g(n);
  for (int u = 0; u < n; ++u)
    for (int v = u + 1; v < n; ++v) g.add_edge(u, v);
  return g;
}

// E17: K5-free witness on 17 vertices (81 edges): every 7-set has a triangle.
const char* kWitnessE17 =
    "0-1 0-2 0-3 0-4 0-5 0-6 0-14 0-15 0-16 1-7 1-8 1-9 1-10 1-11 1-12 "
    "1-13 1-15 2-5 2-6 2-10 2-11 2-13 2-14 2-15 2-16 3-4 3-6 3-8 3-9 "
    "3-12 3-14 3-15 3-16 4-5 4-7 4-9 4-12 4-14 4-15 4-16 5-7 5-11 5-13 "
    "5-14 5-15 5-16 6-8 6-10 6-12 6-13 6-14 6-15 6-16 7-9 7-11 7-12 "
    "7-13 7-14 7-15 7-16 8-9 8-10 8-12 8-13 8-15 8-16 9-12 9-13 9-15 "
    "9-16 10-11 10-12 10-13 10-14 10-15 11-12 11-13 11-14 11-15 12-14 13-16";

// E18K6: witness on 18 vertices (98 edges): contains K5 and no K6.
const char* kWitnessE18K6 =
    "0-1 0-2 0-3 0-4 0-5 0-6 0-14 0-15 0-16 0-17 1-7 1-8 1-9 1-10 1-11 "
    "1-12 1-13 1-15 1-17 2-5 2-6 2-10 2-11 2-13 2-14 2-15 2-16 2-17 3-4 "
    "3-6 3-8 3-9 3-12 3-14 3-15 3-16 3-17 4-5 4-7 4-9 4-12 4-14 4-15 "
    "4-16 4-17 5-7 5-11 5-13 5-14 5-15 5-16 5-17 6-8 6-10 6-12 6-13 "
    "6-14 6-15 6-16 6-17 7-9 7-11 7-12 7-13 7-14 7-15 7-16 7-17 8-9 "
    "8-10 8-12 8-13 8-15 8-16 8-17 9-12 9-13 9-15 9-16 9-17 10-11 10-12 "
    "10-13 10-14 10-15 10-17 11-12 11-13 11-14 11-15 11-17 12-14 12-17 "
    "13-16 13-17 14-17 15-17 16-17";

std::pair<int, int> parse_edge(const char* e) {
  const std::string s(e);
  const std::size_t dash = s.find('-');
  return {std::stoi(s.substr(0, dash)), std::stoi(s.substr(dash + 1))};
}

}  // namespace

int main() {
  {
    CHECK(Bits::below(0).none());
    CHECK(Bits::below(64).count() == 64);
    CHECK(Bits::below(65).count() == 65);
    CHECK(Bits::below(128).count() == 128);
    CHECK(Bits::range(60, 68).count() == 8);
    CHECK(Bits::range(60, 68).first() == 60);
    CHECK(Bits::range(60, 68).next(63) == 64);
    CHECK(Bits::range(60, 68).next(67) == -1);
    CHECK(Bits::range(10, 10).none());
    CHECK_THROW(Bits::singleton(128), std::out_of_range);
    CHECK_THROW(Bits::singleton(-1), std::out_of_range);
  }
  {
    // K4
    const BitsetGraph g = complete(4);
    CHECK(g.order() == 4);
    CHECK(g.edge_count() == 6);
    CHECK(g.triangle_count() == 4);
    CHECK(g.has_triangle());
    CHECK(!g.is_triangle_free());
    CHECK(g.has_clique(4));
    CHECK(!g.has_clique(5));
    CHECK(g.clique_number() == 4);
    CHECK(g.independence_number() == 1);
    CHECK(g.every_k_set_has_triangle(3));
    CHECK(g.every_k_set_has_triangle(4));
    CHECK(!g.has_triangle_free_set(3));
    CHECK(!g.is_K_free(4));
    CHECK(g.is_K_free(5));
    CHECK(g.degree(0) == 3);
  }
  {
    // C5
    const BitsetGraph g = cycle(5);
    CHECK(g.edge_count() == 5);
    CHECK(g.triangle_count() == 0);
    CHECK(g.is_triangle_free());
    CHECK(g.clique_number() == 2);
    CHECK(g.independence_number() == 2);
    CHECK(!g.has_clique(3));
    CHECK(g.has_independent_set(2));
    CHECK(!g.has_independent_set(3));
    CHECK(!g.every_k_set_has_triangle(3));
    CHECK(g.every_k_set_has_triangle(6));  // vacuous: no 6-subsets
    CHECK(g.has_triangle_free_set(5));     // C5 itself
    CHECK(g.is_K_free(3));
    CHECK(g.degree(0) == 2);
    CHECK(g.complement().complement() == g);
    CHECK(g.complement().clique_number() == g.independence_number());
  }
  {
    // empty graph
    const BitsetGraph g(3);
    CHECK(g.edge_count() == 0);
    CHECK(g.independence_number() == 3);
    CHECK(g.clique_number() == 1);
    CHECK(!g.every_k_set_has_triangle(3));
    CHECK(g.has_triangle_free_set(3));
    CHECK(g.is_K_free(2));
    CHECK(!g.is_K_free(1));
    BitsetGraph h = g;
    h.add_edge(0, 1);
    h.clear_edges();
    CHECK(h == g);
    CHECK(h.order() == 3);
  }
  {
    // K_{2,3}
    BitsetGraph g(5);
    for (int a = 0; a < 2; ++a)
      for (int b = 2; b < 5; ++b) g.add_edge(a, b);
    CHECK(g.edge_count() == 6);
    CHECK(g.triangle_count() == 0);
    CHECK(g.clique_number() == 2);
    CHECK(g.independence_number() == 3);
  }
  {
    // edge mutations and errors
    BitsetGraph g(4);
    CHECK(g.add_edge(0, 1));
    CHECK(!g.add_edge(0, 1));
    CHECK(g.has_edge(0, 1));
    CHECK(g.remove_edge(0, 1));
    CHECK(!g.remove_edge(0, 1));
    CHECK_THROW(g.add_edge(0, 0), std::invalid_argument);
    CHECK_THROW(g.add_edge(0, 4), std::out_of_range);
    CHECK_THROW(g.degree(-1), std::out_of_range);
    CHECK_THROW(BitsetGraph(-1), std::invalid_argument);
    CHECK_THROW(BitsetGraph(129), std::invalid_argument);
  }
  {
    // edge-list parsing and round trip
    const BitsetGraph g = BitsetGraph::from_edge_list(4, "0-1 1-2 2-3 3-0 0-2");
    CHECK(g.edge_count() == 5);
    CHECK(g.to_edge_list() == "0-1 0-2 0-3 1-2 2-3");
    CHECK(BitsetGraph::from_edge_list(4, g.to_edge_list()) == g);
    CHECK(BitsetGraph::from_edge_list(3, "0-1 # ignore 2-2\n 1-2").edge_count() == 2);
    CHECK_THROW(BitsetGraph::from_edge_list(3, "0-1 1-1"), std::invalid_argument);
    CHECK_THROW(BitsetGraph::from_edge_list(3, "0-1 0-1"), std::invalid_argument);
    CHECK_THROW(BitsetGraph::from_edge_list(3, "0-3"), std::out_of_range);
    CHECK_THROW(BitsetGraph::from_edge_list(3, "0-x"), std::invalid_argument);
    CHECK_THROW(BitsetGraph::from_edges(3, {{0, 1}, {1, 0}}), std::invalid_argument);
  }
  {
    // brute-force cross checks on deterministic random graphs
    std::mt19937 rng(12345);
    for (int trial = 0; trial < 25; ++trial) {
      const int n = 1 + trial % 11;
      BitsetGraph g(n);
      for (int u = 0; u < n; ++u)
        for (int v = u + 1; v < n; ++v)
          if (rng() % 3 == 0) g.add_edge(u, v);
      int tri = 0;
      for (int a = 0; a < n; ++a)
        for (int b = a + 1; b < n; ++b)
          for (int c = b + 1; c < n; ++c)
            if (g.has_edge(a, b) && g.has_edge(b, c) && g.has_edge(a, c)) ++tri;
      CHECK(g.triangle_count() == tri);
      int max_clique = 0, max_indep = 0;
      for (int mask = 0; mask < (1 << n); ++mask) {
        bool is_clique = true, is_indep = true;
        for (int a = 0; a < n; ++a) {
          if (!((mask >> a) & 1)) continue;
          for (int b = a + 1; b < n; ++b) {
            if (!((mask >> b) & 1)) continue;
            if (!g.has_edge(a, b)) is_clique = false;
            if (g.has_edge(a, b)) is_indep = false;
          }
        }
        const int k = __builtin_popcount(static_cast<unsigned>(mask));
        if (is_clique && k > max_clique) max_clique = k;
        if (is_indep && k > max_indep) max_indep = k;
      }
      CHECK(g.clique_number() == max_clique);
      CHECK(g.independence_number() == max_indep);
      for (int k = 3; k <= n; ++k) {
        bool all_have = true;
        for (int mask = 0; mask < (1 << n); ++mask) {
          if (__builtin_popcount(static_cast<unsigned>(mask)) != k) continue;
          if (g.has_triangle_in(Bits(mask, 0)) == false) {
            all_have = false;
            break;
          }
        }
        CHECK(g.every_k_set_has_triangle(k) == all_have);
      }
      for (int t = 1; t <= n + 2; ++t)
        CHECK(g.is_K_free(t) == (t > max_clique));
    }
  }
  {
    // Erdos #813 h(18) witnesses (same data as 813/h18/WITNESSES.txt)
    const BitsetGraph e17 = BitsetGraph::from_edge_list(17, kWitnessE17);
    CHECK(e17.edge_count() == 81);
    CHECK(e17.every_k_set_has_triangle(7));
    CHECK(e17.is_K_free(5));
    CHECK(e17.is_K_free(6));
    CHECK(e17.independence_number() == 3);
    CHECK(e17.triangle_count() > 0);
    for (const char* e : {"0-1", "1-8", "12-14"}) {
      BitsetGraph h = e17;
      const auto uv = parse_edge(e);
      CHECK(h.remove_edge(uv.first, uv.second));
      CHECK(!h.every_k_set_has_triangle(7));
    }
    for (const char* e : {"0-7", "0-8", "0-9"}) {
      BitsetGraph h = e17;
      const auto uv = parse_edge(e);
      CHECK(h.add_edge(uv.first, uv.second));
      CHECK(!h.is_K_free(5));
    }
    const BitsetGraph e18 = BitsetGraph::from_edge_list(18, kWitnessE18K6);
    CHECK(e18.edge_count() == 98);
    CHECK(e18.every_k_set_has_triangle(7));
    CHECK(!e18.is_K_free(5));
    CHECK(e18.is_K_free(6));
    CHECK(e18.independence_number() == 3);
  }
  {
    // C17 negative control: not every 7-set contains a triangle.
    const BitsetGraph c17 = cycle(17);
    CHECK(!c17.every_k_set_has_triangle(7));
    CHECK(c17.is_K_free(5));
  }
  return test::finish("test_bitset_graph");
}
