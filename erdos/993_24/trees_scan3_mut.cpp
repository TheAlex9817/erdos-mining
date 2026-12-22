// trees_scan3.cpp -- exhaustive unimodality check for Erdos #993 with a
// relevance-filtered pool and compact records.  Exact integer arithmetic,
// no hashes, no floating point.
//
// Claim checked: the independence sequence i_0..i_alpha of every tree and of
// every forest is weakly unimodal (i_0 <= ... <= i_m >= i_m+1 >= ...).
//
// Memory design (vs trees_scan2, 7.88 GiB at n = 23):
//   * per rooted tree only A_v and P_v are stored, in one arena block
//     (8-byte record: u32 offset, u8 lenA, lenP, height, size);
//   * RELEVANCE FILTER (focus mode): a rooted tree of size s and height h is
//     stored only if h <= M-1-s.  Reason: a branch of size s in a centre of
//     size n <= M needs a partner of height >= h, which needs >= h+1
//     vertices; for a vertex centre s+h+1 <= n-1, for an edge centre
//     s+h+1 <= n.  Hence h <= n-1-s <= M-1-s.  The kept set is closed under
//     children (a child of a kept tree is kept), so the filtered pool is
//     generated completely by the same multiset recursion.
//   * at n = M a branch of size M-1 is the only one, so it is never a centre
//     and its pool is not stored (subsumed by h <= 0).
//   * free-tree polynomials go to a second chunked arena (no realloc peak)
//     only when the forest sweep is requested.
//
// Compile: g++ -O3 -march=native -o trees_scan3 trees_scan3.cpp
// Usage:   ./trees_scan3 [N [M]]          scan sizes N..M (default 20 20)
//          ./trees_scan3 --focus N M      relevance-filtered pool for M
//          ./trees_scan3 --no-forests N M skip the forest sweep
//          ./trees_scan3 --selftest       adversarial controls, n <= 10
//          ./trees_scan3 --no-prune N M   disable the centre pruning
#include <bits/stdc++.h>
#include <sys/resource.h>
using namespace std;
using u8 = uint8_t; using u16 = uint16_t; using u32 = uint32_t; using u64 = uint64_t;

static const int MAXN = 32;
static const int MAXH = MAXN + 2;

// ---------------- chunked coefficient arena ----------------
struct Arena {
  static const u32 BITS = 26;                  // 2^26 u32 = 256 MiB per chunk
  static const u32 CHUNK = 1u << BITS, MASK = CHUNK - 1;
  vector<u32*> chunks;
  u64 used = 0;
  u32 alloc(u32 len) {
    u64 c = used >> BITS, o = used & MASK;
    if (o + len > CHUNK) used = (c + 1) << BITS;   // never split a polynomial
    while ((used >> BITS) >= chunks.size())
      chunks.push_back((u32*)malloc((size_t)CHUNK * sizeof(u32)));
    u32 off = (u32)used;
    used += len;
    return off;
  }
  const u32* ptr(u64 off) const { return chunks[off >> BITS] + (off & MASK); }
  u32* ptr(u64 off) { return chunks[off >> BITS] + (off & MASK); }
  void release() { for (u32* p : chunks) free(p); chunks.clear();
                   chunks.shrink_to_fit(); used = 0; }
};

// 8-byte record: one offset; A at [off, off+lenA), P at [off+lenA, off+lenA+lenP)
struct Rec { u32 off; u8 lenA, lenP, height, size; };
static_assert(sizeof(Rec) == 8, "compact record");

static Arena arena;       // pool coefficients
static Arena polyArena;   // free-tree coefficients (forest sweep only)
static vector<Rec> recs;
static u32 sizeStart[MAXN + 2];

static inline const u32* Aof(const Rec& r) { return arena.ptr(r.off); }
static inline const u32* Pof(const Rec& r) { return arena.ptr((u64)r.off + r.lenA); }

static vector<u32> curA, curC, curChildren;
static int curH1, curH2;
static int curN = 0;
static int M = 0;

static u64 emitted = 0;
static u64 rootedCount[MAXN + 1], uniCount[MAXN + 1], biCount[MAXN + 1], freeCount[MAXN + 1];

static bool selftest = false;
static bool pruneEnabled = true;
static bool focusMode = false;
static bool wantForests = true;
static bool pruneNow = false;
static bool skipStoreNow = false;
static bool keepChildren = false;
static bool foundCounter = false;
static vector<u32> counterPoly;
static int counterN = -1;
static vector<u32> counterChildren;
static vector<vector<u32>> dbgChildren;         // only when selftest

static bool unimodal(const vector<u32>& p) {
  bool down = false;
  for (size_t i = 1; i < p.size(); ++i) {
    if (p[i] < p[i-1]) down = true;
    else if (p[i] > p[i-1] && down) return false;
  }
  return true;
}

static vector<u32> convRaw(const u32* a, int la, const u32* b, int lb) {
  vector<u32> c((size_t)la + lb - 1, 0);
  for (int i = 0; i < la; ++i) {
    u64 ai = a[i];
    if (!ai) continue;
    for (int j = 0; j < lb; ++j) c[(size_t)i + j] += (u32)(ai * b[j]);
  }
  return c;
}
static vector<u32> conv(const vector<u32>& a, const u32* b, int lb) {
  return convRaw(a.data(), (int)a.size(), b, lb);
}

// free-tree polynomials, flattened per size (used by the forest sweep)
struct FreeStore { vector<u32> off; vector<u8> len; };
static FreeStore freePoly[MAXN + 1];
static void addFree(int n, const vector<u32>& p) {
  FreeStore& f = freePoly[n];
  u32 off = polyArena.alloc((u32)p.size());
  memcpy(polyArena.ptr(off), p.data(), p.size() * sizeof(u32));
  f.off.push_back(off);
  f.len.push_back((u8)p.size());
}

// ---------------- emit one rooted tree ----------------
static void emit() {
  int la = (int)curA.size(), lc = (int)curC.size();
  int lp = max(la, lc + 1);
  vector<u32> P(lp, 0);
  for (int i = 0; i < la; ++i) P[i] += curA[i];
  for (int i = 0; i < lc; ++i) P[i+1] += curC[i];
  ++emitted;
  int height = curH1 + 1;
  bool centre = (curH1 == curH2);
  static bool mutated = false;
  if (curN == 8 && centre && !mutated) { P = {1,2,1,2}; mutated = true; } // MUTATION CONTROL
  if (centre) {
    ++uniCount[curN];
    if (wantForests) addFree(curN, P);
    if (!foundCounter && !unimodal(P)) {
      foundCounter = true; counterN = curN; counterPoly = P; counterChildren = curChildren;
    }
  }
  bool storeSize = (curN < M || selftest || keepChildren) && !skipStoreNow;
  if (focusMode && !selftest && !keepChildren)
    storeSize = storeSize && (height <= M - 1 - curN);
  if (!storeSize) return;
  u32 off = arena.alloc((u32)(la + lp));
  memcpy(arena.ptr(off), curA.data(), (size_t)la * sizeof(u32));
  memcpy(arena.ptr((u64)off + la), P.data(), (size_t)lp * sizeof(u32));
  recs.push_back(Rec{off, (u8)la, (u8)lp, (u8)height, (u8)curN});
  if (selftest) dbgChildren.push_back(curChildren);
}

// ---------------- canonical multiset generation ----------------
static void gen(u32 remaining, u32 minIdx, u32 limit) {
  if (remaining == 0) { emit(); return; }
  for (u32 idx = minIdx; idx < limit; ++idx) {
    const Rec& r = recs[idx];
    if (r.size > remaining) break;
    const u32* rp = Pof(r);
    const u32* ra = Aof(r);
    const int h = r.height;
    const u32 s = r.size;
    const u32 kmax = remaining / s;
    u32 kLim = kmax;
    if (pruneNow) {
      int nh1 = curH1, nh2 = curH2;
      for (u32 t = 1; t <= kmax; ++t) {
        if (h > nh1) { nh2 = nh1; nh1 = h; } else if (h > nh2) nh2 = h;
        if (nh1 > nh2 && (int)(remaining - t * s) <= nh1) { kLim = t - 1; break; }
      }
    }
    if (!kLim) continue;
    vector<u32> saveA = curA, saveC = curC;
    int sH1 = curH1, sH2 = curH2;
    size_t sCh = curChildren.size();
    for (u32 k = 1; k <= kLim; ++k) {
      curA = conv(curA, rp, r.lenP);
      curC = conv(curC, ra, r.lenA);
      if (h > curH1) { curH2 = curH1; curH1 = h; } else if (h > curH2) curH2 = h;
      if (selftest || keepChildren) curChildren.push_back(idx);
      gen(remaining - k * s, idx + 1, limit);
    }
    curA = move(saveA); curC = move(saveC); curH1 = sH1; curH2 = sH2;
    curChildren.resize(sCh);
  }
}

// ---------------- centre-edge (bicentre) pairs ----------------
static vector<vector<u32>> bucketA, bucketB;

static void heightBuckets(int s, vector<vector<u32>>& buckets) {
  buckets.assign(MAXH, {});
  for (u32 g = sizeStart[s]; g < sizeStart[s + 1]; ++g)
    buckets[recs[g].height].push_back(g);
}

// independence polynomial of the tree obtained by joining the two halves
static vector<u32> joinPoly(const Rec& x, const Rec& y) {
  const u32* Px = Pof(x); const u32* Ax = Aof(x);
  const u32* Py = Pof(y); const u32* Ay = Aof(y);
  vector<u32> pp = convRaw(Px, x.lenP, Py, y.lenP);
  vector<u32> bx(Px, Px + x.lenP), by(Py, Py + y.lenP);
  for (int i = 0; i < x.lenA; ++i) bx[i] -= Ax[i];   // B = P - A
  for (int i = 0; i < y.lenA; ++i) by[i] -= Ay[i];
  vector<u32> bb = convRaw(bx.data(), (int)bx.size(), by.data(), (int)by.size());
  for (size_t i = 0; i < bb.size(); ++i) pp[i] -= bb[i];   // P1 P2 - B1 B2
  while (pp.size() > 1 && pp.back() == 0) pp.pop_back();
  return pp;
}

static void processPairs(int n) {
  for (int a = 1; 2 * a <= n; ++a) {
    int b = n - a;
    heightBuckets(a, bucketA);
    heightBuckets(b, bucketB);
    for (int h = 0; h < MAXH; ++h) {
      auto& Ba = bucketA[h]; auto& Bb = bucketB[h];
      if (Ba.empty() || Bb.empty()) continue;
      for (size_t i = 0; i < Ba.size(); ++i)
        for (size_t j = (a == b ? i : 0); j < Bb.size(); ++j) {
          vector<u32> p = joinPoly(recs[Ba[i]], recs[Bb[j]]);
          ++biCount[n];
          if (wantForests) addFree(n, p);
          if (!foundCounter && !unimodal(p)) {
            foundCounter = true; counterN = n; counterPoly = p;
            counterChildren = { Ba[i], Bb[j] };
          }
        }
    }
  }
}

// ---------------- forests (multisets of free trees) ----------------
struct Type { u32 off; u8 len; u8 size; };
static vector<Type> types;
static u64 forestCount[MAXN + 1];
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
    const u32* tp = polyArena.ptr(types[i].off);
    vector<u32> q = p;
    for (int k = 1; k * s <= remaining; ++k) {
      q = conv(q, tp, types[i].len);
      fgen(i + 1, remaining - k * s, q, size + k * s);
    }
  }
}

// exact Euler transform (counts of multisets), __int128 intermediates
static vector<u64> eulerCounts(const vector<u64>& a, int N) {
  vector<__int128> c(N + 1); c[0] = 1;
  for (int n = 1; n <= N; ++n) {
    if (a[n] == 0) continue;
    vector<__int128> nc(N + 1);
    for (int i = 0; i <= N; ++i) {
      if (!c[i]) continue;
      __int128 mult = 1;
      for (int j = 0; i + j * n <= N; ++j) {
        nc[i + j * n] += c[i] * mult;
        mult = mult * (__int128)(a[n] + j) / (__int128)(j + 1);
      }
    }
    c = nc;
  }
  vector<u64> r(N + 1);
  for (int i = 0; i <= N; ++i) r[i] = (u64)c[i];
  return r;
}

// ---------------- selftest (adversarial controls) ----------------
static vector<vector<int>> adjE;

static int expand(u32 gid, int par) {
  int me = (int)adjE.size();
  adjE.emplace_back();
  if (par >= 0) { adjE[me].push_back(par); adjE[par].push_back(me); }
  for (u32 ch : dbgChildren[gid]) expand(ch, me);
  return me;
}

static string encode(int v, int parent) {
  vector<string> ch;
  for (int u : adjE[v]) if (u != parent) ch.push_back(encode(u, v));
  sort(ch.begin(), ch.end());
  string s = "(";
  for (auto& t : ch) s += t;
  s += ")";
  return s;
}

static string minRooting() {
  string best;
  for (int v = 0; v < (int)adjE.size(); ++v) {
    string s = encode(v, -1);
    if (best.empty() || s < best) best = s;
  }
  return best;
}

static vector<u32> brutePoly() {
  int n = (int)adjE.size();
  vector<pair<int,int>> edges;
  for (int v = 0; v < n; ++v) for (int u : adjE[v]) if (u > v) edges.push_back({v, u});
  vector<u32> c(n + 1, 0);
  for (u32 mask = 0; mask < (1u << n); ++mask) {
    bool ok = true;
    for (auto& e : edges) if (((mask >> e.first) & 1) && ((mask >> e.second) & 1)) { ok = false; break; }
    if (ok) c[__builtin_popcount(mask)]++;
  }
  while (c.size() > 1 && c.back() == 0) c.pop_back();
  return c;
}

static u64 comb(u64 n, u64 k) {
  if (k > n) return 0;
  u64 r = 1;
  for (u64 i = 0; i < k; ++i) r = r * (n - i) / (i + 1);
  return r;
}

static int failures = 0;
#define CHECK(cond, ...) do { if (!(cond)) { ++failures; \
  fprintf(stderr, "SELFTEST FAIL: "); fprintf(stderr, __VA_ARGS__); fprintf(stderr, "\n"); } } while (0)

static void runSelftest() {
  // (e) adversarial controls of the unimodality predicate
  CHECK(unimodal({1,2,3,2,1}), "unimodal([1,2,3,2,1])");
  CHECK(unimodal({1,1,1}), "unimodal([1,1,1])");
  CHECK(unimodal({1,3,2,2}), "unimodal([1,3,2,2])");
  CHECK(!unimodal({1,2,1,2}), "!unimodal([1,2,1,2])");
  CHECK(!unimodal({2,1,2}), "!unimodal([2,1,2])");
  CHECK(!unimodal({1,3,2,3}), "!unimodal([1,3,2,3])");
  // (a) DP polynomial vs exhaustive subset enumeration, every rooted tree n<=10
  // (b) path / star closed forms
  for (int n = 1; n <= 10; ++n) {
    for (u32 g = sizeStart[n]; g < sizeStart[n+1]; ++g) {
      adjE.clear(); expand(g, -1);
      vector<u32> bp = brutePoly();
      const Rec& r = recs[g];
      vector<u32> dp(Pof(r), Pof(r) + r.lenP);
      CHECK(bp == dp, "DP != brute force n=%d gid=%u", n, g);
      int maxdeg = 0; bool all2 = true;
      for (auto& v : adjE) { maxdeg = max(maxdeg, (int)v.size()); if ((int)v.size() > 2) all2 = false; }
      if (all2) {
        vector<u32> exp;
        for (int k = 0; k <= n; ++k) exp.push_back(n-k+1 >= k ? (u32)comb(n-k+1, k) : 0);
        while (exp.size() > 1 && exp.back() == 0) exp.pop_back();
        CHECK(exp == dp, "path formula n=%d gid=%u", n, g);
      } else if (maxdeg == n - 1) {
        int s = n - 1;
        vector<u32> exp = {1, (u32)(s+1)};
        for (int k = 2; k <= s; ++k) exp.push_back((u32)comb(s, k));
        CHECK(exp == dp, "star formula n=%d gid=%u", n, g);
      }
    }
  }
  // (d) centre enumeration vs min over all rootings: same set, no duplicates,
  //     same polynomials
  for (int n = 1; n <= 10; ++n) {
    map<string, vector<u32>> brute;
    for (u32 g = sizeStart[n]; g < sizeStart[n+1]; ++g) {
      adjE.clear(); expand(g, -1);
      string key = minRooting();
      if (!brute.count(key)) brute[key] = brutePoly();
    }
    map<string, vector<u32>> ours;
    for (u32 g = sizeStart[n]; g < sizeStart[n+1]; ++g) {
      int h1 = -1, h2 = -1;
      for (u32 ch : dbgChildren[g]) { int h = recs[ch].height; if (h > h1) { h2 = h1; h1 = h; } else if (h > h2) h2 = h; }
      if (h1 != h2) continue;
      adjE.clear(); expand(g, -1);
      string key = minRooting();
      CHECK(!ours.count(key), "duplicate free tree (unicentre) n=%d", n);
      ours[key] = vector<u32>(Pof(recs[g]), Pof(recs[g]) + recs[g].lenP);
    }
    for (int a = 1; 2 * a <= n; ++a) {
      int b = n - a;
      heightBuckets(a, bucketA);
      heightBuckets(b, bucketB);
      for (int h = 0; h < MAXH; ++h)
        for (size_t i = 0; i < bucketA[h].size(); ++i)
          for (size_t j = (a == b ? i : 0); j < bucketB[h].size(); ++j) {
            u32 x = bucketA[h][i], y = bucketB[h][j];
            adjE.clear();
            int rx = expand(x, -1), ry = expand(y, -1);
            adjE[rx].push_back(ry); adjE[ry].push_back(rx);
            string key = minRooting();
            CHECK(!ours.count(key), "duplicate free tree (bicentre) n=%d", n);
            ours[key] = joinPoly(recs[x], recs[y]);
          }
    }
    CHECK(ours.size() == brute.size(), "free count n=%d ours=%zu brute=%zu", n, ours.size(), brute.size());
    for (auto& kv : ours) {
      CHECK(brute.count(kv.first) != 0, "free tree absent from brute set n=%d", n);
      if (brute.count(kv.first)) CHECK(brute[kv.first] == kv.second, "free polynomial n=%d", n);
    }
    CHECK((u64)ours.size() == freeCount[n], "freeCount n=%d ours=%zu counter=%llu",
          n, ours.size(), (unsigned long long)freeCount[n]);
  }
  if (failures) { printf("SELFTEST FAILED (%d)\n", failures); exit(1); }
  printf("SELFTEST OK\n");
}

// ---------------- main ----------------
// OEIS reference values: A000081 rooted trees, A000055 free trees
static const u64 OEIS_A000081[] = {0,1,1,2,4,9,20,48,115,286,719,1842,4766,12486,
  32973,87811,235381,634847,1721159,4688676,12826228,35221832,97055181,
  268282855,743724984};
static const u64 OEIS_A000055[] = {0,1,1,1,2,3,6,11,23,47,106,235,551,1301,3159,
  7741,19320,48629,123867,317955,823065,2144505,5623756,14828074,39299897};

static u64 expectedFreeFromArr(const u64* R, int n) {
  __int128 S = 0;
  for (int i = 1; i < n; ++i) S += (__int128)R[i] * R[n - i];
  if (n % 2 == 0) S -= R[n / 2];
  return (u64)((__int128)R[n] - S / 2);
}
static u64 expectedFree(int n) { return expectedFreeFromArr(rootedCount, n); }

static double peakRssGiB() {
  struct rusage ru;
  getrusage(RUSAGE_SELF, &ru);
  return ru.ru_maxrss / 1048576.0;    // ru_maxrss is KiB on Linux
}

int main(int argc, char** argv) {
  int N = 20, MM = -1, argi = 1;
  for (; argi < argc; ++argi) {
    string s = argv[argi];
    if (s == "--selftest") { selftest = true; N = 10; MM = 10; }
    else if (s == "--no-prune") pruneEnabled = false;
    else if (s == "--children") keepChildren = true;
    else if (s == "--focus") focusMode = true;
    else if (s == "--no-forests") wantForests = false;
    else break;
  }
  if (!selftest) {
    if (argi < argc) N = atoi(argv[argi++]);
    MM = (argi < argc) ? atoi(argv[argi++]) : N;
  }
  if (MM >= MAXN) MM = MAXN - 1;
  if (N < 1) N = 1;
  if (N > MM) N = MM;
  M = MM;
  const int NA81 = (int)(sizeof(OEIS_A000081) / sizeof(u64));
  const int NA55 = (int)(sizeof(OEIS_A000055) / sizeof(u64));

  if (focusMode) {
    recs.reserve(4u << 20);
  } else {
    u64 expectPool = 0;
    for (int s = 1; s < M && s < NA81; ++s) expectPool += OEIS_A000081[s];
    if ((selftest || keepChildren) && M < NA81) expectPool += OEIS_A000081[M];
    recs.reserve(expectPool);
  }

  auto t0 = chrono::steady_clock::now();
  for (int n = 1; n <= M; ++n) {
    curN = n;
    skipStoreNow = pruneEnabled && n == M - 1 && !selftest && !keepChildren && !focusMode;
    // at n == M a size-(M-1) child is the only branch, so h1 > h2 always: such
    // trees are pruned and their polynomials are never needed (M-1 pool skipped)
    pruneNow = pruneEnabled && n == M && !selftest && !keepChildren;
    sizeStart[n] = (u32)recs.size();
    curA.assign(1, 1); curC.assign(1, 1);
    curH1 = curH2 = -1;
    curChildren.clear();
    u64 before = emitted;
    gen((u32)(n - 1), 0, sizeStart[n]);
    rootedCount[n] = emitted - before;
    processPairs(n);
    sizeStart[n + 1] = (u32)recs.size();
    freeCount[n] = uniCount[n] + biCount[n];
    u64 expFree;
    if (focusMode) expFree = (n < NA81) ? expectedFreeFromArr(OEIS_A000081, n) : 0;
    else expFree = pruneNow ? (n < NA81 ? expectedFreeFromArr(OEIS_A000081, n) : 0)
                           : expectedFree(n);
    double secs = chrono::duration<double>(chrono::steady_clock::now() - t0).count();
    printf("n=%2d rooted=%llu%s free=%llu expected_free=%llu uni=%llu bi=%llu",
           n, (unsigned long long)rootedCount[n],
           (pruneNow || focusMode) ? "(kept)" : "",
           (unsigned long long)freeCount[n], (unsigned long long)expFree,
           (unsigned long long)uniCount[n], (unsigned long long)biCount[n]);
    if (!pruneNow && !focusMode && n < NA81) printf(" oeis_rooted=%llu", (unsigned long long)OEIS_A000081[n]);
    if (n < NA55) printf(" oeis_free=%llu", (unsigned long long)OEIS_A000055[n]);
    printf(" time=%.2fs\n", secs);
    fflush(stdout);
  }

  if (foundCounter) {
    printf("COUNTEREXAMPLE tree n=%d poly=", counterN);
    for (u32 x : counterPoly) printf("%u ", x);
    printf("\n  centre branches:");
    for (u32 id : counterChildren) printf(" %u(sz%u,h%u)", id, recs[id].size, recs[id].height);
    printf("\n");
  }
  printf("trees:   %s\n", foundCounter ? "COUNTEREXAMPLE FOUND" : "all trees in range unimodal");
  printf("pool: %zu rooted trees, arena %.2f GiB, peak RSS so far %.2f GiB\n",
         recs.size(), (double)arena.used * 4 / (1 << 30), peakRssGiB());

  if (selftest) runSelftest();

  // release the tree pool: the forest sweep only needs one polynomial per free tree
  arena.release();
  recs.clear(); recs.shrink_to_fit();
  dbgChildren.clear(); dbgChildren.shrink_to_fit();
  bucketA.clear(); bucketB.clear();
  curA.clear(); curC.clear();

  if (wantForests) {
    { u64 tot = 0; for (int s = 1; s <= M; ++s) tot += freeCount[s]; types.reserve(tot); }
    for (int s = 1; s <= M; ++s)
      for (size_t i = 0; i < freePoly[s].off.size(); ++i)
        types.push_back(Type{freePoly[s].off[i], freePoly[s].len[i], (u8)s});
    auto tf = chrono::steady_clock::now();
    vector<u32> one = {1};
    fgen(0, M, one, 0);
    double fsecs = chrono::duration<double>(chrono::steady_clock::now() - tf).count();
    vector<u64> a(freeCount, freeCount + MAXN + 1);
    vector<u64> expF = eulerCounts(a, M);
    printf("forests (multisets of free trees, %zu types):\n", types.size());
    bool forestMismatch = false;
    for (int s = 1; s <= M; ++s) {
      if (forestCount[s] != expF[s]) forestMismatch = true;
      printf("  n=%2d forests=%llu expected=%llu %s\n", s,
             (unsigned long long)forestCount[s], (unsigned long long)expF[s],
             forestCount[s] == expF[s] ? "OK" : "MISMATCH");
    }
    printf("forest sweep time=%.2fs\n", fsecs);
    if (forestBad) {
      printf("COUNTEREXAMPLE forest n=%d poly=", forestBadN);
      for (u32 x : forestBadPoly) printf("%u ", x);
      printf("\n");
    }
    printf("forests: %s\n", forestBad ? "COUNTEREXAMPLE FOUND" : "all forests in range unimodal");
    if (forestMismatch) return 1;
    if (forestBad) return 1;
  }
  double total = chrono::duration<double>(chrono::steady_clock::now() - t0).count();
  printf("total time=%.2fs  peak RSS=%.2f GiB\n", total, peakRssGiB());
  return foundCounter ? 1 : 0;
}
