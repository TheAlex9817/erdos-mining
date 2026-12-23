// brute128.cpp -- independent brute force for Erdos #128 on small n.
//
// Enumerates ALL labeled triangle-free graphs on n vertices (no reductions,
// no pruning beyond triangle-freeness) and computes
//     max over G of min over |S| = k of e(S),  k = floor(n/2),
// together with the graphs attaining the maximum.  Deliberately simple and
// independent of tools128.cpp.
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <functional>
#include <vector>

using namespace std;
using u64 = uint64_t;

static int n, k;
static u64 adj[64];
static long long best_min = -1;
static vector<vector<u64>> best_graphs;
static long long graphs = 0, counterexamples = 0;
static long long threshold;  // floor(n^2/50)+1

static int pc(u64 x) { return __builtin_popcountll(x); }

// exact min over k-subsets
static int min_k() {
  int best = 1 << 30;
  vector<int> S;
  function<void(int, u64)> dfs = [&](int start, u64 mask) {
    if ((int)S.size() == k) {
      int e = 0;
      for (int v : S) e += pc(adj[v] & mask);
      best = min(best, e / 2);
      return;
    }
    for (int v = start; v < n; v++) {
      S.push_back(v);
      dfs(v + 1, mask | (u64(1) << v));
      S.pop_back();
    }
  };
  dfs(0, 0);
  return best;
}

static void leaf() {
  graphs++;
  int mn = min_k();
  if (mn >= threshold) {
    counterexamples++;
    if ((int)best_graphs.size() < 20) best_graphs.push_back(vector<u64>(adj, adj + n));
  }
  if (mn > best_min) {
    best_min = mn;
    best_graphs.clear();
    best_graphs.push_back(vector<u64>(adj, adj + n));
  } else if (mn == best_min) {
    if ((int)best_graphs.size() < 20) best_graphs.push_back(vector<u64>(adj, adj + n));
  }
}

static void rec(int v) {
  if (v == n) {
    leaf();
    return;
  }
  for (u64 mask = 0; mask < (1ull << v); mask++) {
    bool indep = true;
    u64 mm = mask;
    while (mm) {
      int u = __builtin_ctzll(mm);
      mm &= mm - 1;
      if (adj[u] & mask) {
        indep = false;
        break;
      }
    }
    if (!indep) continue;
    adj[v] = mask;
    for (int u = 0; u < v; u++)
      if ((mask >> u) & 1) adj[u] |= (u64(1) << v);
    rec(v + 1);
    for (int u = 0; u < v; u++)
      if ((mask >> u) & 1) adj[u] &= ~(u64(1) << v);
    adj[v] = 0;
  }
}

int main(int argc, char** argv) {
  n = argc > 1 ? atoi(argv[1]) : 10;
  k = n / 2;
  threshold = (long long)n * n / 50 + 1;
  memset(adj, 0, sizeof adj);
  rec(0);
  printf("n=%d k=%d threshold=%lld triangle_free_graphs=%lld counterexamples=%lld best_min=%lld\n",
         n, k, threshold, graphs, counterexamples, best_min);
  for (auto& g : best_graphs) {
    printf("  graph:");
    for (int i = 0; i < n; i++) printf(" %llu", (unsigned long long)g[i]);
    printf("\n");
  }
  return 0;
}
