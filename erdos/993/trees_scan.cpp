// trees_scan.cpp -- exhaustive unimodality check for Erdos #993
// (independence polynomial of every tree / forest up to N vertices).
// Exact integer arithmetic (uint32 coefficients are safe up to n = 31).
// Compile: g++ -O3 -march=native -o trees_scan trees_scan.cpp
#include <bits/stdc++.h>
using namespace std;
using u8 = uint8_t; using u16 = uint16_t; using u32 = uint32_t; using u64 = uint64_t;

static const int MAXN = 28;

// one rooted tree: children (global ids) and the two polynomials
//   A = independence poly with the root excluded
//   P = full independence poly
struct Rec { u32 childStart, polyA, polyP; u16 childCount; u8 height, lenA, lenP, size; };

static vector<Rec> recs;
static vector<u32> childArena, polyArenaA, polyArenaP;

static vector<u32> curChildren, curA, curC;
static int curH1, curH2, curN;   // two deepest branch heights, current size

static vector<string> keys;      // canonical keys of centre-rooted trees of current size
static vector<u32> keyRec;       // one rec id per key
static vector<vector<u32>> freePoly[MAXN+1];
static u64 freeCount[MAXN+1], rootedCount[MAXN+1];

static bool selftest = false;
static bool foundCounter = false;
static vector<u32> counterPoly;
static int counterN = -1;
static vector<pair<int,int>> counterEdges;
static u64 centerRooted = 0;

static bool unimodal(const vector<u32>& p) {
  bool down = false;
  for (size_t i = 1; i < p.size(); ++i) {
    if (p[i] < p[i-1]) down = true;
    else if (p[i] > p[i-1] && down) return false;
  }
  return true;
}

static vector<u32> conv(const u32* a, int la, const u32* b, int lb) {
  vector<u32> c((size_t)la + lb - 1, 0);
  for (int i = 0; i < la; ++i) {
    u64 ai = a[i];
    if (!ai) continue;
    for (int j = 0; j < lb; ++j) c[(size_t)i + j] += (u32)(ai * b[j]);
  }
  return c;
}

// ---------------- expansion of a stored rooted tree ----------------
static vector<vector<int>> adjE;

static void expand(u32 gid, int par) {
  int me = (int)adjE.size();
  adjE.emplace_back();
  if (par >= 0) { adjE[me].push_back(par); adjE[par].push_back(me); }
  const Rec& r = recs[gid];
  for (u16 i = 0; i < r.childCount; ++i) expand(childArena[r.childStart + i], me);
}

// AHU canonical string of the component of v (parent excluded)
static string encode(int v, int parent) {
  vector<string> ch;
  for (int u : adjE[v]) if (u != parent) ch.push_back(encode(u, v));
  sort(ch.begin(), ch.end());
  string s; size_t tot = 2;
  for (auto& t : ch) tot += t.size();
  s.reserve(tot); s += '(';
  for (auto& t : ch) s += t;
  s += ')';
  return s;
}

// exhaustive independence polynomial of adjE (selftest only)
static vector<u32> brutePoly() {
  int n = (int)adjE.size();
  vector<pair<int,int>> edges;
  for (int v = 0; v < n; ++v) for (int u : adjE[v]) if (u > v) edges.push_back({v,u});
  vector<u32> c(n+1, 0);
  for (u32 mask = 0; mask < (1u << n); ++mask) {
    bool ok = true;
    for (auto& e : edges) if (((mask >> e.first) & 1) && ((mask >> e.second) & 1)) { ok = false; break; }
    if (ok) c[__builtin_popcount(mask)]++;
  }
  while (c.size() > 1 && c.back() == 0) c.pop_back();
  return c;
}

// centre-based canonical key of the free tree, exact deduplication
static void dedupe(u32 rootRec, const vector<u32>& P) {
  adjE.clear();
  expand(rootRec, -1);
  int n = (int)adjE.size();
  vector<int> par, q;
  auto bfs = [&](int src) {
    par.assign(n, -2); par[src] = -1; q.clear(); q.push_back(src);
    int last = src;
    for (size_t qi = 0; qi < q.size(); ++qi) {
      int v = q[qi]; last = v;
      for (int u : adjE[v]) if (par[u] == -2) { par[u] = v; q.push_back(u); }
    }
    return last;
  };
  int u = bfs(0), v = bfs(u);
  vector<int> path;
  for (int x = v; x != -1; x = par[x]) path.push_back(x);
  int D = (int)path.size() - 1;
  string key;
  if (D % 2 == 0) {
    key = encode(path[D/2], -1);
  } else {
    int c1 = path[D/2], c2 = path[D/2 + 1];
    string s1 = encode(c1, c2), s2 = encode(c2, c1);
    if (s2 < s1) swap(s1, s2);
    key = s1; key += '|'; key += s2;
  }
  keys.push_back(move(key));
  keyRec.push_back(rootRec);
}

// ---------------- one rooted tree ----------------
static void emit() {
  int n = curN;
  int la = (int)curA.size(), lc = (int)curC.size();
  int lp = max(la, lc + 1);
  vector<u32> P(lp, 0);
  for (int i = 0; i < la; ++i) P[i] += curA[i];
  for (int i = 0; i < lc; ++i) P[i+1] += curC[i];

  Rec r;
  r.childStart = (u32)childArena.size(); r.childCount = (u16)curChildren.size();
  for (u32 id : curChildren) childArena.push_back(id);
  r.polyA = (u32)polyArenaA.size(); r.lenA = (u8)la;
  for (u32 x : curA) polyArenaA.push_back(x);
  r.polyP = (u32)polyArenaP.size(); r.lenP = (u8)lp;
  for (u32 x : P) polyArenaP.push_back(x);
  r.height = (u8)(curH1 + 1); r.size = (u8)n;
  recs.push_back(r);
  u32 gid = (u32)recs.size() - 1;

  if (selftest && n <= 10) {
    adjE.clear(); expand(gid, -1);
    if (brutePoly() != P) { fprintf(stderr, "SELFTEST FAIL polynomial n=%d\n", n); exit(1); }
    int maxdeg = 0; bool all2 = true;
    for (auto& a : adjE) { maxdeg = max(maxdeg, (int)a.size()); if ((int)a.size() > 2) all2 = false; }
    if (all2) {                       // path: i_k = C(n-k+1,k)
      vector<u32> exp;
      for (int k = 0; k <= n; ++k) {
        if (n-k+1 < k) { exp.push_back(0); continue; }
        u64 c = 1;
        for (int i = 0; i < k; ++i) c = c * (u64)(n-k+1-i) / (u64)(i+1);
        exp.push_back((u32)c);
      }
      while (exp.size() > 1 && exp.back() == 0) exp.pop_back();
      if (exp != P) { fprintf(stderr, "SELFTEST FAIL path n=%d\n", n); exit(1); }
    } else if (maxdeg == n-1) {        // star K_{1,s}: 1, s+1, C(s,2), ..., C(s,s)
      int s = n-1;
      vector<u32> exp = {1, (u32)(s+1)};
      for (int k = 2; k <= s; ++k) {
        u64 c = 1;
        for (int i = 0; i < k; ++i) c = c * (u64)(s-i) / (u64)(i+1);
        exp.push_back((u32)c);
      }
      if (exp != P) { fprintf(stderr, "SELFTEST FAIL star n=%d\n", n); exit(1); }
    }
  }

  // centre-rooted presentation iff the two deepest branches differ by <= 1
  if (curH1 - curH2 <= 1) {
    ++centerRooted;
    if (!foundCounter && !unimodal(P)) {
      foundCounter = true; counterPoly = P; counterN = n;
      adjE.clear(); expand(gid, -1);
      counterEdges.clear();
      for (int v = 0; v < (int)adjE.size(); ++v)
        for (int u : adjE[v]) if (u > v) counterEdges.push_back({v, u});
    }
    dedupe(gid, P);
  }
}

// ---------------- canonical multiset generation ----------------
static void gen(u32 remaining, u32 minIdx, u32 limit) {
  if (remaining == 0) { emit(); return; }
  for (u32 idx = minIdx; idx < limit; ++idx) {
    u32 csize = recs[idx].size;
    if (csize > remaining) break;
    u32 cpa = recs[idx].polyA, cpp = recs[idx].polyP;
    int cla = recs[idx].lenA, clp = recs[idx].lenP;
    int ch = recs[idx].height;
    vector<u32> saveA = curA, saveC = curC;
    int sH1 = curH1, sH2 = curH2;
    size_t sCh = curChildren.size();
    for (u32 k = 1; k * csize <= remaining; ++k) {
      curA = conv(curA.data(), (int)curA.size(), &polyArenaP[cpp], clp);
      curC = conv(curC.data(), (int)curC.size(), &polyArenaA[cpa], cla);
      if (ch > curH1) { curH2 = curH1; curH1 = ch; }
      else if (ch > curH2) curH2 = ch;
      curChildren.push_back(idx);
      gen(remaining - k * csize, idx + 1, limit);
    }
    curA = move(saveA); curC = move(saveC);
    curH1 = sH1; curH2 = sH2;
    curChildren.resize(sCh);
  }
}

// ---------------- flush one size ----------------
static void flushSize(int n, u32 base) {
  u64 distinct = 0;
  vector<u32> idx(keys.size());
  iota(idx.begin(), idx.end(), 0u);
  sort(idx.begin(), idx.end(), [&](u32 a, u32 b) { return keys[a] < keys[b]; });
  for (size_t i = 0; i < idx.size(); ++i) {
    if (i == 0 || keys[idx[i]] != keys[idx[i-1]]) {
      ++distinct;
      const Rec& r = recs[keyRec[idx[i]]];
      freePoly[n].emplace_back(polyArenaP.begin() + r.polyP, polyArenaP.begin() + r.polyP + r.lenP);
    }
  }
  freeCount[n] = distinct;
  keys.clear(); keyRec.clear();
  keys.shrink_to_fit(); keyRec.shrink_to_fit();

  if (selftest && n <= 9) {
    // independent canonical form: min over all rootings
    set<string> brute;
    for (u32 g = base; g < (u32)recs.size(); ++g) {
      adjE.clear(); expand(g, -1);
      string best;
      for (int v = 0; v < (int)adjE.size(); ++v) {
        string s = encode(v, -1);
        if (best.empty() || s < best) best = s;
      }
      brute.insert(best);
    }
    if (brute.size() != distinct) {
      fprintf(stderr, "SELFTEST FAIL canonical count n=%d centre=%llu brute=%zu\n",
              n, (unsigned long long)distinct, brute.size());
      exit(1);
    }
  }
}

// ---------------- forests ----------------
struct Type { u8 size; const vector<u32>* poly; };
static vector<Type> types;
static u64 forestCount[MAXN+1];
static bool forestBad = false;
static vector<u32> forestBadPoly;
static int forestBadN = -1;

static void fgen(u32 typeIdx, int remaining, const vector<u32>& p, int size) {
  if (size > 0) {
    ++forestCount[size];
    if (!forestBad && !unimodal(p)) { forestBad = true; forestBadPoly = p; forestBadN = size; }
  }
  if (remaining == 0) return;
  for (u32 i = typeIdx; i < types.size(); ++i) {
    int s = types[i].size;
    if (s > remaining) break;
    vector<u32> q = p;
    for (int k = 1; k * s <= remaining; ++k) {
      q = conv(q.data(), (int)q.size(), types[i].poly->data(), (int)types[i].poly->size());
      fgen(i + 1, remaining - k * s, q, size + k * s);
    }
  }
}

// exact expected counts from the Euler transform (__int128 intermediates)
static vector<u64> eulerCounts(const vector<u64>& a, int N) {
  vector<__int128> c(N+1); c[0] = 1;
  for (int n = 1; n <= N; ++n) {
    if (a[n] == 0) continue;
    vector<__int128> nc(N+1);
    for (int i = 0; i <= N; ++i) {
      if (!c[i]) continue;
      __int128 mult = 1;
      for (int j = 0; i + j*n <= N; ++j) {
        nc[i + j*n] += c[i] * mult;
        mult = mult * (__int128)(a[n] + j) / (__int128)(j + 1);
      }
    }
    c = nc;
  }
  vector<u64> r(N+1);
  for (int i = 0; i <= N; ++i) r[i] = (u64)c[i];
  return r;
}

static u64 expectedFree(int n) {
  __int128 S = 0;
  for (int i = 1; i < n; ++i) S += (__int128)rootedCount[i] * rootedCount[n-i];
  if (n % 2 == 0) S -= rootedCount[n/2];
  return (u64)((__int128)rootedCount[n] - S/2);
}

// OEIS reference values (A000081 rooted trees, A000055 free trees)
static const u64 OEIS_A000081[] = {0, 1,1,2,4,9,20,48,115,286,719,1842,4766,12486,32973,87811,235381,634847,1721159,4688676,12826228,35221832,97055181,268282855,743724984};
static const u64 OEIS_A000055[] = {0, 1,1,1,2,3,6,11,23,47,106,235,551,1301,3159,7741,19320,48629,123867,317955,823065,2144505,5623756,14828074};

int main(int argc, char** argv) {
  int N = 20, M = -1;
  if (argc > 1 && string(argv[1]) == "--selftest") { selftest = true; N = 10; M = 10; }
  else {
    if (argc > 1) N = atoi(argv[1]);
    M = (argc > 2) ? atoi(argv[2]) : N;
  }
  if (N >= MAXN) N = MAXN - 1;
  if (M > N) M = N;
  auto t0 = chrono::steady_clock::now();
  const int NA81 = (int)(sizeof(OEIS_A000081)/sizeof(u64));
  const int NA55 = (int)(sizeof(OEIS_A000055)/sizeof(u64));
  for (int n = 1; n <= N; ++n) {
    curN = n;
    curChildren.clear();
    curA.assign(1, 1); curC.assign(1, 1);
    curH1 = curH2 = -1;
    u32 base = (u32)recs.size();
    gen((u32)(n - 1), 0, base);
    rootedCount[n] = (u64)recs.size() - base;
    flushSize(n, base);
    double secs = chrono::duration<double>(chrono::steady_clock::now() - t0).count();
    printf("n=%2d rooted=%llu free=%llu expected_free=%llu centre_rooted=%llu",
           n, (unsigned long long)rootedCount[n], (unsigned long long)freeCount[n],
           (unsigned long long)expectedFree(n), (unsigned long long)centerRooted);
    if (n < NA81) printf(" oeis_rooted=%llu", (unsigned long long)OEIS_A000081[n]);
    if (n < NA55) printf(" oeis_free=%llu", (unsigned long long)OEIS_A000055[n]);
    printf(" time=%.2fs\n", secs);
    fflush(stdout);
    if (foundCounter) {
      printf("COUNTEREXAMPLE tree n=%d poly=", counterN);
      for (u32 x : counterPoly) printf("%u ", x);
      printf("\n");
      for (auto& e : counterEdges) printf("  %d -- %d\n", e.first, e.second);
    }
  }

  // release the tree pools: forests only need one polynomial per free tree
  recs.clear(); recs.shrink_to_fit();
  childArena.clear(); childArena.shrink_to_fit();
  polyArenaA.clear(); polyArenaA.shrink_to_fit();
  polyArenaP.clear(); polyArenaP.shrink_to_fit();
  adjE.clear(); adjE.shrink_to_fit();

  for (int s = 1; s <= M; ++s)
    for (auto& p : freePoly[s]) types.push_back({(u8)s, &p});

  auto tf = chrono::steady_clock::now();
  vector<u32> one = {1};
  fgen(0, M, one, 0);
  double fsecs = chrono::duration<double>(chrono::steady_clock::now() - tf).count();
  vector<u64> a(freeCount, freeCount + MAXN + 1);
  vector<u64> expF = eulerCounts(a, M);
  printf("forests (multisets of free trees, %zu types):\n", types.size());
  for (int s = 1; s <= M; ++s)
    printf("  n=%2d forests=%llu expected=%llu %s\n", s,
           (unsigned long long)forestCount[s], (unsigned long long)expF[s],
           forestCount[s] == expF[s] ? "OK" : "MISMATCH");
  printf("forest sweep time=%.2fs\n", fsecs);
  printf("trees:   %s\n", foundCounter ? "COUNTEREXAMPLE FOUND" : "all trees in range unimodal");
  printf("forests: %s\n", forestBad ? "COUNTEREXAMPLE FOUND" : "all forests in range unimodal");
  if (forestBad) {
    printf("COUNTEREXAMPLE forest n=%d poly=", forestBadN);
    for (u32 x : forestBadPoly) printf("%u ", x);
    printf("\n");
  }
  if (selftest) printf("SELFTEST OK\n");
  return 0;
}
