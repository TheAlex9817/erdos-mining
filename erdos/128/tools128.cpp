// tools128.cpp -- computational tools for Erdos problem #128.
//
// Problem: G on n vertices, every induced subgraph on >= floor(n/2) vertices
// has more than n^2/50 edges.  Must G contain a triangle?
//
// Modes:
//   check <file>            exact verification of one graph
//   blowup <file> <m>       verify the blow-up of a triangle-free base graph
//   phi <file>              numeric min of sum y_u y_v over sum y = p/2, 0<=y<=1
//   sweep-blowup <p>        over all maximal triangle-free bases on p vertices:
//                           report the max of phi(B) (numeric)
//   exh <n>                 exhaustive search for a counterexample on n vertices
//   sat <n>                 enumerate maximal triangle-free graphs on n vertices
//                           and report the maximum of min_{|S|=k} e(S)
//
// Graph files: first line "n", then one "u v" edge per line (0-based).
#include <algorithm>
#include <atomic>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <functional>
#include <map>
#include <numeric>
#include <random>
#include <set>
#include <sstream>
#include <string>
#include <thread>
#include <tuple>
#include <unordered_set>
#include <vector>

using namespace std;
using u64 = uint64_t;
using i64 = long long;
using i128 = __int128_t;

static int pc(u64 x) { return __builtin_popcountll(x); }

// ---------------------------------------------------------------- graph I/O
struct Graph {
  int n = 0;
  vector<u64> adj;
  void init(int n_) { n = n_; adj.assign(n, 0); }
  void add_edge(int u, int v) { adj[u] |= (u64(1) << v); adj[v] |= (u64(1) << u); }
  bool has_edge(int u, int v) const { return (adj[u] >> v) & 1; }
  i64 m() const { i64 s = 0; for (auto a : adj) s += pc(a); return s / 2; }
};

static Graph read_graph(const string& path) {
  ifstream in(path);
  if (!in) { fprintf(stderr, "cannot open %s\n", path.c_str()); exit(2); }
  Graph g;
  string line;
  vector<pair<int, int>> edges;
  int n = -1;
  while (getline(in, line)) {
    auto h = line.find('#');
    if (h != string::npos) line = line.substr(0, h);
    istringstream ss(line);
    int a, b;
    if (!(ss >> a)) continue;
    if (n < 0) { n = a; continue; }
    ss >> b;
    edges.push_back({a, b});
  }
  if (n < 0) n = 0;
  g.init(n);
  for (auto [u, v] : edges) g.add_edge(u, v);
  return g;
}

// ------------------------------------------------------------- triangles
static i64 triangle_count(const Graph& g) {
  i64 t = 0;
  for (int v = 0; v < g.n; v++) {
    u64 nv = g.adj[v] & ~((u64(1) << (v + 1)) - 1);
    u64 w = nv;
    while (w) {
      int u = __builtin_ctzll(w);
      w &= w - 1;
      t += pc(g.adj[u] & nv);
    }
  }
  return t;
}

// ----------------------------------------------------- exact min over k-sets
// DFS over k-subsets in an order that puts high-degree vertices first; prune
// when the current edge count already reaches the best found.
struct MinK {
  const Graph* g;
  int k;
  i64 best;
  vector<int> bestS;
  vector<int> order;

  i64 run(int k_) {
    k = k_;
    best = INT64_MAX;
    bestS.clear();
    order.resize(g->n);
    iota(order.begin(), order.end(), 0);
    sort(order.begin(), order.end(), [&](int a, int b) { return pc(g->adj[a]) > pc(g->adj[b]); });
    vector<int> chosen;
    dfs(0, chosen, 0);
    return best;
  }

  void dfs(int pos, vector<int>& chosen, i64 cur) {
    int need = k - (int)chosen.size();
    if (need == 0) {
      if (cur < best) { best = cur; bestS = chosen; }
      return;
    }
    if (g->n - pos < need) return;
    if (cur >= best) return;
    int v = order[pos];
    // take
    i64 add = 0;
    for (int u : chosen) add += (g->adj[u] >> v) & 1;
    chosen.push_back(v);
    dfs(pos + 1, chosen, cur + add);
    chosen.pop_back();
    // skip
    dfs(pos + 1, chosen, cur);
  }
};

// ---------------------------------------------------------------- blow-up
static Graph blowup(const Graph& base, const vector<int>& parts) {
  int p = base.n;
  vector<int> off(p + 1, 0);
  for (int i = 0; i < p; i++) off[i + 1] = off[i] + parts[i];
  Graph g;
  g.init(off[p]);
  for (int i = 0; i < p; i++)
    for (int j = i + 1; j < p; j++)
      if (base.has_edge(i, j))
        for (int a = off[i]; a < off[i + 1]; a++)
          for (int b = off[j]; b < off[j + 1]; b++) g.add_edge(a, b);
  return g;
}

// numeric phi(B) = min { sum_{ij in E} y_i y_j : sum y = p/2, 0<=y<=1 }
static double phi_numeric(const Graph& B, int starts = 60, uint64_t seed = 12345) {
  int p = B.n;
  vector<pair<int, int>> E;
  for (int i = 0; i < p; i++)
    for (int j = i + 1; j < p; j++)
      if (B.has_edge(i, j)) E.push_back({i, j});
  if (E.empty()) return 0.0;
  double total = p / 2.0;
  mt19937_64 rng(seed);
  uniform_real_distribution<double> U(0, 1);
  double best = 1e18;
  vector<double> y(p);
  for (int it = 0; it < starts; it++) {
    if (it == 0) fill(y.begin(), y.end(), 0.5);
    else {
      for (auto& v : y) v = U(rng);
      // project onto sum = total, box
      for (int r = 0; r < 200; r++) {
        double s = accumulate(y.begin(), y.end(), 0.0);
        double d = (total - s) / p;
        for (auto& v : y) v = min(1.0, max(0.0, v + d));
        if (fabs(s - total) < 1e-13) break;
      }
    }
    // pairwise sweeps
    for (int sweep = 0; sweep < 500; sweep++) {
      bool moved = false;
      for (int i = 0; i < p; i++)
        for (int j = i + 1; j < p; j++) {
          double s = y[i] + y[j];
          double ai = 0, aj = 0;
          for (int t = 0; t < p; t++) {
            if (t == j) continue;
            if (B.has_edge(i, t)) ai += y[t];
          }
          for (int t = 0; t < p; t++) {
            if (t == i) continue;
            if (B.has_edge(j, t)) aj += y[t];
          }
          double aij = B.has_edge(i, j) ? 1.0 : 0.0;
          double lo = max(0.0, s - 1.0), hi = min(1.0, s);
          // f(t) = ai*t + aj*(s-t) + aij*t*(s-t) is concave in t (aij>=0),
          // so its minimum on [lo,hi] is at an endpoint.
          auto fval = [&](double t) { return ai * t + aj * (s - t) + aij * t * (s - t); };
          double t = (fval(lo) <= fval(hi)) ? lo : hi;
          if (fabs(t - y[i]) > 1e-15) {
            moved = true;
            y[i] = t;
            y[j] = s - t;
          }
        }
      if (!moved) break;
    }
    double val = 0;
    for (auto [i, j] : E) val += y[i] * y[j];
    best = min(best, val);
  }
  return best;
}

// --------------------------------------------------------------- commands
static void cmd_check(const string& path) {
  Graph g = read_graph(path);
  int n = g.n, k = n / 2;
  i64 thr = (i64)n * n / 50 + 1;  // e(S) > n^2/50  <=>  e(S) >= thr
  i64 tri = triangle_count(g);
  MinK mk;
  mk.g = &g;
  i64 mn = mk.run(k);
  printf("n=%d k=%d m=%lld triangles=%lld threshold=%lld min_k=%lld argmin=[", n, k,
         (long long)g.m(), (long long)tri, (long long)thr, (long long)mn);
  for (size_t i = 0; i < mk.bestS.size(); i++) printf("%s%d", i ? "," : "", mk.bestS[i]);
  printf("]\n");
  printf("triangle_free=%d condition=%d COUNTEREXAMPLE=%d\n", tri == 0, mn >= thr,
         tri == 0 && mn >= thr);
}

static void cmd_blowup(const string& path, int m) {
  Graph base = read_graph(path);
  // reject non-triangle-free base
  if (triangle_count(base) != 0) {
    printf("base has triangles, refusing\n");
    exit(1);
  }
  vector<int> parts(base.n, m);
  Graph g = blowup(base, parts);
  int n = g.n, k = n / 2;
  i64 thr = (i64)n * n / 50 + 1;
  MinK mk;
  mk.g = &g;
  i64 mn = mk.run(k);
  printf("blowup m=%d n=%d k=%d m_edges=%lld triangles=%lld threshold=%lld min_k=%lld\n", m, n,
         k, (long long)g.m(), (long long)triangle_count(g), (long long)thr, (long long)mn);
  printf("COUNTEREXAMPLE=%d\n", mn >= thr);
}

static void cmd_phi(const string& path) {
  Graph B = read_graph(path);
  double v = phi_numeric(B);
  printf("p=%d m=%lld phi~=%.9f phi/p^2~=%.9f vs 1/50=%.9f\n", B.n, (long long)B.m(), v,
         v / (B.n * B.n), 1.0 / 50);
}

// ------------------------------------------------------------------
// sweep over all triangle-free bases on p vertices: for each base try to
// certify phi(B) <= p^2/50 with an exact rational point y (denominator 1024):
//   y in [0,1]^p, sum y = p/2, and 50 * sum_{uv in E} y_u y_v <= p^2.
static double phi_with_y(const Graph& B, int starts, uint64_t seed, vector<double>& ybest) {
  int p = B.n;
  vector<pair<int, int>> E;
  for (int i = 0; i < p; i++)
    for (int j = i + 1; j < p; j++)
      if (B.has_edge(i, j)) E.push_back({i, j});
  if (E.empty()) { ybest.assign(p, 0.5); return 0.0; }
  double total = p / 2.0;
  mt19937_64 rng(seed);
  uniform_real_distribution<double> U(0, 1);
  double best = 1e18;
  vector<double> y(p);
  for (int it = 0; it < starts; it++) {
    if (it == 0 && ybest.size() == (size_t)p) y = ybest;
    else if (it == 1) fill(y.begin(), y.end(), 0.5);
    else {
      for (auto& v : y) v = U(rng);
      for (int r = 0; r < 200; r++) {
        double s = accumulate(y.begin(), y.end(), 0.0);
        double d = (total - s) / p;
        for (auto& v : y) v = min(1.0, max(0.0, v + d));
        if (fabs(s - total) < 1e-13) break;
      }
    }
    for (int sweep = 0; sweep < 500; sweep++) {
      bool moved = false;
      for (int i = 0; i < p; i++)
        for (int j = i + 1; j < p; j++) {
          double s = y[i] + y[j];
          double ai = 0, aj = 0;
          for (int t = 0; t < p; t++) if (t != j && B.has_edge(i, t)) ai += y[t];
          for (int t = 0; t < p; t++) if (t != i && B.has_edge(j, t)) aj += y[t];
          double aij = B.has_edge(i, j) ? 1.0 : 0.0;
          double lo = max(0.0, s - 1.0), hi = min(1.0, s);
          auto fv = [&](double t) { return ai * t + aj * (s - t) + aij * t * (s - t); };
          double t = (fv(lo) <= fv(hi)) ? lo : hi;
          if (fabs(t - y[i]) > 1e-15) { moved = true; y[i] = t; y[j] = s - t; }
        }
      if (!moved) break;
    }
    double val = 0;
    for (auto [i, j] : E) val += y[i] * y[j];
    if (val < best) { best = val; ybest = y; }
  }
  return best;
}

static bool certify(const Graph& B, vector<double> y, const int SCALE = 1024) {
  int p = B.n;
  vector<i64> Y(p);
  i64 s = 0;
  for (int i = 0; i < p; i++) { Y[i] = llround(min(1.0, max(0.0, y[i])) * SCALE); s += Y[i]; }
  i64 need = (i64)p * SCALE / 2;
  int guard = 0;
  while (s != need && guard++ < 100000) {
    i64 d = need - s;
    int besti = -1;
    for (int i = 0; i < p; i++) {
      if (d > 0 && Y[i] < SCALE) { if (besti < 0 || Y[i] < Y[besti]) besti = i; }
      if (d < 0 && Y[i] > 0) { if (besti < 0 || Y[i] > Y[besti]) besti = i; }
    }
    if (besti < 0) return false;
    Y[besti] += (d > 0 ? 1 : -1);
    s += (d > 0 ? 1 : -1);
  }
  if (s != need) return false;
  i64 Q = 0;
  for (int i = 0; i < p; i++)
    for (int j = i + 1; j < p; j++)
      if (B.has_edge(i, j)) Q += Y[i] * Y[j];
  return 50 * Q <= (i64)p * p * SCALE * SCALE;
}

static void cmd_sweep_blowup(int p) {
  vector<u64> adj(p, 0);
  i64 count = 0, uncertified = 0;
  double global_best = -1;
  Graph bestB;
  auto t0 = chrono::steady_clock::now();
  vector<double> ybest;
  function<void(int)> dfs = [&](int v) {
    if (v == p) {
      count++;
      Graph B;
      B.init(p);
      B.adj = adj;
      vector<double> y;
      double ph = phi_with_y(B, 4, 999 + count, y);
      bool cert = certify(B, y);
      if (!cert) {
        y.clear();
        ph = phi_with_y(B, 120, 12345 + count, y);
        cert = certify(B, y);
        if (!cert) {
          uncertified++;
          printf("[sweep p=%d] UNCERTIFIED base (numeric phi=%.9f ratio=%.9f):", p, ph, ph / (p * p));
          for (int i = 0; i < p; i++) printf(" %llu", (unsigned long long)adj[i]);
          printf("\n");
          fflush(stdout);
        }
      }
      if (ph > global_best + 1e-12) {
        global_best = ph;
        bestB = B;
        ybest = y;
        printf("[sweep p=%d] new best phi=%.9f ratio=%.9f%s\n", p, ph, ph / (p * p),
               cert ? " (certified)" : "");
        fflush(stdout);
      }
      return;
    }
    vector<int> cur;
    u64 mask = 0;
    function<void(int)> enumIS = [&](int start) {
      adj[v] = mask;
      for (int u : cur) adj[u] |= (u64(1) << v);
      dfs(v + 1);
      for (int u : cur) adj[u] &= ~(u64(1) << v);
      adj[v] = 0;
      for (int u = start; u < v; u++) {
        if (adj[u] & mask) continue;
        cur.push_back(u);
        mask |= (u64(1) << u);
        enumIS(u + 1);
        mask &= ~(u64(1) << u);
        cur.pop_back();
      }
    };
    enumIS(0);
  };
  dfs(0);
  double secs = chrono::duration<double>(chrono::steady_clock::now() - t0).count();
  printf("sweep p=%d done: %lld triangle-free bases, best phi=%.9f ratio=%.9f (1/50=%.9f), uncertified=%lld time=%.1fs\n",
         p, (long long)count, global_best, global_best / (p * p), 1.0 / 50, (long long)uncertified,
         secs);
  printf("best base:");
  for (int i = 0; i < p; i++) printf(" %llu", (unsigned long long)bestB.adj[i]);
  printf("\nbest y:");
  for (double t : ybest) printf(" %.4f", t);
  printf("\n");
}

// exhaustive counterexample search on n vertices.
//
// Vertex-by-vertex DFS over graphs on [v].  At level v the neighbourhood of v
// ranges over ALL independent sets of the graph on [v] (correct and complete:
// no reduction is used).
//
// Pruning at level v: a k-set containing v is T u {v} with |T| = k-1; it needs
// e(T) + |T & N(v)| >= THR.  If e(T) + (k-1) < THR for some T, no completion
// can work and the whole node is pruned; otherwise only the T with
// need(T) = THR - e(T) >= 1 have to be checked against each candidate N(v).
struct Exh {
  int N, K;
  i64 THR;
  vector<u64> adj;
  i64 nodes = 0, leaves = 0, found = 0;
  vector<vector<u64>> solutions;
  bool stop = false;
  bool count_all = false;
  i64 time_limit_s;
  chrono::steady_clock::time_point t0;
  bool timeout = false;

  Exh(int N_, i64 thr, i64 tl, chrono::steady_clock::time_point t0_)
      : N(N_), K(N_ / 2), THR(thr), adj(N_, 0), time_limit_s(tl), t0(t0_) {}

  bool dfs(int v) {
    if (stop) return true;
    if (time_limit_s >= 0 && (nodes & 1023) == 0) {
      double el = chrono::duration<double>(chrono::steady_clock::now() - t0).count();
      if (el > time_limit_s) { timeout = true; stop = true; return true; }
    }
    nodes++;
    if (v == N) {
      leaves++;
      found++;
      if (solutions.size() < 50) solutions.push_back(adj);
      return !count_all;
    }
    vector<pair<u64, int>> deficient;
    if (v + 1 >= K) {
      bool impossible = false;
      vector<int> Tv;
      function<void(int, i64)> enumT = [&](int start, i64 eT) {
        if (impossible) return;
        if ((int)Tv.size() == K - 1) {
          if (eT + (K - 1) < THR) { impossible = true; return; }
          if (eT < THR) {
            u64 m = 0;
            for (int u : Tv) m |= (u64(1) << u);
            deficient.push_back({m, (int)(THR - eT)});
          }
          return;
        }
        for (int u = start; u < v; u++) {
          int add = 0;
          for (int w : Tv) add += (adj[w] >> u) & 1;
          Tv.push_back(u);
          enumT(u + 1, eT + add);
          Tv.pop_back();
        }
      };
      enumT(0, 0);
      if (impossible) return false;
      sort(deficient.begin(), deficient.end(),
           [](auto& a, auto& b) { return a.second > b.second; });
    }
    bool local_stop = false;
    vector<int> cur;
    u64 mask = 0;
    function<void(int)> enumIS = [&](int start) {
      if (local_stop || stop) return;
      bool ok = true;
      for (auto [T, need] : deficient)
        if (pc(T & mask) < need) { ok = false; break; }
      if (ok) {
        adj[v] = mask;
        for (int u : cur) adj[u] |= (u64(1) << v);
        if (dfs(v + 1)) local_stop = true;
        for (int u : cur) adj[u] &= ~(u64(1) << v);
        adj[v] = 0;
        if (local_stop || stop) return;
      }
      for (auto [T, need] : deficient) {
        int have = pc(T & mask) + pc(T & ~((u64(1) << start) - 1) & ~mask);
        if (have < need) return;
      }
      for (int u = start; u < v; u++) {
        if (adj[u] & mask) continue;
        cur.push_back(u);
        mask |= (u64(1) << u);
        enumIS(u + 1);
        mask &= ~(u64(1) << u);
        cur.pop_back();
        if (local_stop || stop) return;
      }
    };
    enumIS(0);
    return local_stop;
  }
};

static void cmd_exh(int N, i64 time_limit_s = -1, i64 thr_override = -1, int nthreads = 1) {
  i64 THR = thr_override >= 0 ? thr_override : (i64)N * N / 50 + 1;
  auto t0 = chrono::steady_clock::now();
  Exh main_e(N, THR, -1, t0);
  bool count_all = getenv("COUNT_ALL") != nullptr;
  main_e.count_all = count_all;
  int split = max(1, min(N - 1, 4));
  vector<vector<u64>> tasks;
  function<void(int)> walk = [&](int v) {
    if (v == split) { tasks.push_back(main_e.adj); return; }
    Exh& e = main_e;
    vector<pair<u64, int>> deficient;
    if (v + 1 >= e.K) {
      bool impossible = false;
      vector<int> Tv;
      function<void(int, i64)> enumT = [&](int start, i64 eT) {
        if (impossible) return;
        if ((int)Tv.size() == e.K - 1) {
          if (eT + (e.K - 1) < e.THR) { impossible = true; return; }
          if (eT < e.THR) {
            u64 m = 0;
            for (int u : Tv) m |= (u64(1) << u);
            deficient.push_back({m, (int)(e.THR - eT)});
          }
          return;
        }
        for (int u = start; u < v; u++) {
          int add = 0;
          for (int w : Tv) add += (e.adj[w] >> u) & 1;
          Tv.push_back(u);
          enumT(u + 1, eT + add);
          Tv.pop_back();
        }
      };
      enumT(0, 0);
      if (impossible) return;
    }
    vector<int> cur;
    u64 mask = 0;
    function<void(int)> enumIS = [&](int start) {
      bool ok = true;
      for (auto [T, need] : deficient)
        if (pc(T & mask) < need) { ok = false; break; }
      if (ok) {
        e.adj[v] = mask;
        for (int u : cur) e.adj[u] |= (u64(1) << v);
        walk(v + 1);
        for (int u : cur) e.adj[u] &= ~(u64(1) << v);
        e.adj[v] = 0;
      }
      for (auto [T, need] : deficient) {
        int have = pc(T & mask) + pc(T & ~((u64(1) << start) - 1) & ~mask);
        if (have < need) return;
      }
      for (int u = start; u < v; u++) {
        if (e.adj[u] & mask) continue;
        cur.push_back(u);
        mask |= (u64(1) << u);
        enumIS(u + 1);
        mask &= ~(u64(1) << u);
        cur.pop_back();
      }
    };
    enumIS(0);
  };
  walk(0);
  vector<Exh> ws;
  for (int i = 0; i < nthreads; i++) ws.emplace_back(N, THR, time_limit_s, t0);
  for (int i = 0; i < nthreads; i++) ws[i].count_all = count_all;
  vector<thread> th;
  atomic<size_t> next(0);
  atomic<bool> gstop(false);
  vector<vector<vector<u64>>> sols(nthreads);
  vector<i64> fnodes(nthreads, 0), fleaves(nthreads, 0), ffound(nthreads, 0);
  vector<bool> ftimeout(nthreads, false);
  for (int i = 0; i < nthreads; i++) {
    th.emplace_back([&, i]() {
      Exh& e = ws[i];
      while (!gstop) {
        size_t idx = next++;
        if (idx >= tasks.size()) break;
        e.adj = tasks[idx];
        e.dfs(split);
        if (e.found && !e.count_all) gstop = true;
        if (e.stop) break;
      }
      fnodes[i] = e.nodes;
      fleaves[i] = e.leaves;
      ffound[i] = e.found;
      ftimeout[i] = e.timeout;
      sols[i] = e.solutions;
    });
  }
  for (auto& t : th) t.join();
  i64 nodes = 0, leaves = 0, found = 0;
  bool timeout = false;
  vector<vector<u64>> solutions;
  for (int i = 0; i < nthreads; i++) {
    nodes += fnodes[i];
    leaves += fleaves[i];
    found += ffound[i];
    timeout = timeout || ftimeout[i];
    for (auto& s : sols[i]) if (solutions.size() < 50) solutions.push_back(s);
  }
  double secs = chrono::duration<double>(chrono::steady_clock::now() - t0).count();
  printf("exh n=%d k=%d threshold=%lld threads=%d tasks=%zu nodes=%lld triangle_free_leaves=%lld counterexamples=%lld time=%.2fs%s\n",
         N, N / 2, (long long)THR, nthreads, tasks.size(), (long long)nodes, (long long)leaves,
         (long long)found, secs, timeout ? " TIMEOUT" : "");
  for (auto& s : solutions) {
    printf("  solution:");
    for (int i = 0; i < N; i++) printf(" %d", (int)s[i]);
    printf("\n");
  }
}

int main(int argc, char** argv) {
  if (argc < 2) {
    fprintf(stderr, "usage: %s check|blowup|phi|sweep-blowup|exh ...\n", argv[0]);
    return 2;
  }
  string mode = argv[1];
  if (mode == "check" && argc >= 3) cmd_check(argv[2]);
  else if (mode == "blowup" && argc >= 4) cmd_blowup(argv[2], atoi(argv[3]));
  else if (mode == "phi" && argc >= 3) cmd_phi(argv[2]);
  else if (mode == "sweep-blowup" && argc >= 3) cmd_sweep_blowup(atoi(argv[2]));
  else if (mode == "exh" && argc >= 3) cmd_exh(atoi(argv[2]), -1, argc >= 4 ? atoll(argv[3]) : -1, argc >= 5 ? atoi(argv[4]) : 1);
  else {
    fprintf(stderr, "bad arguments\n");
    return 2;
  }
  return 0;
}
