// verify813_witness.cpp -- integration example for erdos/lib.
//
// Re-verifies the Erdos #813 h(18) witnesses using erdos::BitsetGraph.
// This is a NEW file: it does not modify 813/h18/verify_h18.py or any other
// existing engine. See README.md for the future migration plan.
//
// Usage: ./verify813_witness [WITNESSES.txt]
//        (without an argument it looks for ../813/h18/WITNESSES.txt etc.)

#include <erdos/bitset_graph.hpp>
#include <erdos/stats.hpp>

#include <cstdint>
#include <fstream>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

using erdos::Bits;
using erdos::BitsetGraph;
using erdos::Stats;

namespace {

struct Witness {
  std::string name;
  int n = 0;
  BitsetGraph graph;
};

std::vector<Witness> load(const std::string& path) {
  std::ifstream in(path);
  if (!in) throw std::runtime_error("cannot open " + path);
  struct Raw {
    std::string name;
    int n = 0;
    std::string edges;
  };
  std::vector<Raw> raws;
  std::string line;
  while (std::getline(in, line)) {
    std::istringstream ls(line);
    std::string first;
    if (!(ls >> first)) continue;
    if (first[0] == '#') continue;
    if (first == "E17" || first == "E18K6") {
      Raw raw;
      raw.name = first;
      if (!(ls >> raw.n)) throw std::runtime_error("missing n in: " + line);
      raws.push_back(std::move(raw));
      continue;
    }
    if (raws.empty()) continue;
    raws.back().edges += " " + line;
  }
  std::vector<Witness> out;
  for (const auto& raw : raws)
    out.push_back(Witness{raw.name, raw.n, BitsetGraph::from_edge_list(raw.n, raw.edges)});
  return out;
}

// Enumerates all k-subsets of an n <= 63 vertex graph and counts those that
// span no triangle (the "bad7" count of 813/h18/verify_h18.py).
int count_bad_k_sets(const BitsetGraph& g, int k) {
  const int n = g.order();
  if (n > 63 || k <= 0 || k > n) return 0;
  std::uint64_t mask = (1ull << k) - 1;
  const std::uint64_t limit = 1ull << n;
  int bad = 0;
  while (mask < limit) {
    if (!g.has_triangle_in(Bits(mask, 0))) ++bad;
    const std::uint64_t c = mask & -mask;
    const std::uint64_t r = mask + c;
    mask = (((r ^ mask) >> 2) / c) | r;
  }
  return bad;
}

std::string find_witness_file(const std::string& argument) {
  std::vector<std::string> candidates;
  if (!argument.empty()) candidates.push_back(argument);
  candidates.push_back("../813/h18/WITNESSES.txt");
  candidates.push_back("../../813/h18/WITNESSES.txt");
  candidates.push_back("813/h18/WITNESSES.txt");
  for (const auto& path : candidates) {
    std::ifstream in(path);
    if (in) return path;
  }
  throw std::runtime_error("WITNESSES.txt not found (pass its path as argv[1])");
}

const Witness* find_witness(const std::vector<Witness>& ws, const std::string& name) {
  for (const auto& w : ws)
    if (w.name == name) return &w;
  throw std::runtime_error("missing witness " + name);
}

}  // namespace

int main(int argc, char** argv) {
  int failures = 0;
  Stats stats;
  auto check = [&](bool condition, const std::string& what) {
    std::cout << (condition ? "ok   " : "FAIL ") << what << "\n";
    if (!condition) ++failures;
  };

  std::vector<Witness> witnesses;
  try {
    witnesses = load(find_witness_file(argc > 1 ? argv[1] : ""));
  } catch (const std::exception& e) {
    std::cerr << "ERROR: " << e.what() << "\n";
    return 2;
  }
  const Witness* w17 = find_witness(witnesses, "E17");
  const Witness* w18 = find_witness(witnesses, "E18K6");

  std::cout << "== witnesses ==\n";
  const int bad17 = count_bad_k_sets(w17->graph, 7);
  const int bad18 = count_bad_k_sets(w18->graph, 7);
  check(bad17 == 0, "E17: every 7-set contains a triangle (bad7 == 0)");
  check(w17->graph.is_K_free(5), "E17: no K5");
  check(w17->graph.is_K_free(6), "E17: no K6");
  check(w17->graph.independence_number() == 3, "E17: alpha == 3");
  check(bad18 == 0, "E18K6: every 7-set contains a triangle (bad7 == 0)");
  check(!w18->graph.is_K_free(5), "E18K6: contains K5");
  check(w18->graph.is_K_free(6), "E18K6: no K6");
  check(w18->graph.independence_number() == 3, "E18K6: alpha == 3");

  stats.set("E17_edges", static_cast<std::uint64_t>(w17->graph.edge_count()));
  stats.set("E17_bad7", static_cast<std::uint64_t>(bad17));
  stats.set("E17_alpha", static_cast<std::uint64_t>(w17->graph.independence_number()));
  stats.set("E18_edges", static_cast<std::uint64_t>(w18->graph.edge_count()));
  stats.set("E18_bad7", static_cast<std::uint64_t>(bad18));
  stats.set("E18_alpha", static_cast<std::uint64_t>(w18->graph.independence_number()));

  std::cout << "== adversarial controls (each corrupted witness must be rejected) ==\n";
  auto mutate = [&](const BitsetGraph& base, int u, int v, bool add) {
    BitsetGraph h = base;
    if (add) {
      h.add_edge(u, v);
    } else {
      h.remove_edge(u, v);
    }
    const int bad = count_bad_k_sets(h, 7);
    const bool k5 = !h.is_K_free(5);
    const bool rejected = bad > 0 || k5;
    std::ostringstream what;
    what << (add ? "add " : "remove ") << u << '-' << v << "  bad7=" << bad
         << " K5=" << (k5 ? 1 : 0) << " -> " << (rejected ? "REJECTED" : "ACCEPTED (!!)");
    check(rejected, what.str());
    stats.add("controls");
    stats.add(rejected ? "controls_rejected" : "controls_accepted");
  };
  for (const auto& e : {std::pair<int, int>{0, 1}, {1, 8}, {12, 14}})
    mutate(w17->graph, e.first, e.second, false);
  for (const auto& e : {std::pair<int, int>{0, 7}, {0, 8}, {0, 9}})
    mutate(w17->graph, e.first, e.second, true);

  {
    BitsetGraph c17(17);
    for (int i = 0; i < 17; ++i) c17.add_edge(i, (i + 1) % 17);
    const int bad = count_bad_k_sets(c17, 7);
    const bool rejected = bad > 0 || !c17.is_K_free(5);
    check(rejected, "C17 garbage  bad7=" + std::to_string(bad) + " -> " +
                        (rejected ? "REJECTED" : "ACCEPTED (!!)"));
    stats.add("controls");
    stats.add(rejected ? "controls_rejected" : "controls_accepted");
  }

  stats.set("witnesses", static_cast<std::uint64_t>(witnesses.size()));
  stats.set("failures", static_cast<std::uint64_t>(failures));
  std::cout << "== stats ==\n" << stats.to_json() << "\n";
  std::cout << (failures == 0 ? "ALL CHECKS PASSED" : "FAILURES PRESENT") << "\n";
  return failures == 0 ? 0 : 1;
}
