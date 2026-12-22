// search813_k.c - exhaustive search: graphs on n vertices where every k-set
// contains a triangle and the clique number is < klim (i.e. K_klim-free).
// Vertex-by-vertex: vertex i chooses X = N(i) cap {0..i-1}.
// Pruning: X is (klim-1)-free; every triangle-free (k-1)-set T of the prefix
// must be hit by an edge of X; optional alpha<=4 prune (valid when k==6, or
// k==7 and klim<=5 and n>=10: an independent 5-set forces a clique on the
// remaining n-5 vertices); optional symmetry breaking (vertex 0 has degree
// exactly capd and N(0)={1..capd}).
// Usage: ./search813_k n k klim capd sym maxsol timeLimitSec alphap
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>

#define MAXN 20
#define MAXT 20000

static int n, k, klim, capd, sym, alphap;
static uint32_t adj[MAXN];
static int deg[MAXN];
static long long nodes, sols, levelNodes[MAXN+1], xcount[MAXN+1];
static int maxsol = 0;
static uint32_t solAdj[MAXN];
static int total0;
static double tlimit = 0;
static struct timespec t0g;

static int nT;
static uint32_t Tmask[MAXT];
static int Tlast[MAXT];
static uint32_t Tused[MAXT];
static unsigned char Thit[MAXT];
static int incStart[MAXN+1], incList[MAXT*7];
static int byLastStart[MAXN+1], byLastList[MAXT];
static int undoList[MAXN][MAXT];

static uint32_t *Xlist[MAXN];
static int *Xsz[MAXN];
static int nX[MAXN];
static int Xcap[MAXN];

static double elapsed(void) {
  struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t);
  return (t.tv_sec - t0g.tv_sec) + (t.tv_nsec - t0g.tv_nsec) / 1e9;
}

static int hasTriangleIn(uint32_t S) {
  uint32_t t = S;
  while (t) {
    uint32_t a = t & -t; t ^= a;
    int ai = __builtin_ctz(a);
    uint32_t x = adj[ai] & S;
    while (x) {
      uint32_t b = x & -x; x ^= b;
      int bi = __builtin_ctz(b);
      if (adj[bi] & x) return 1;
    }
  }
  return 0;
}
static int hasK4In(uint32_t S) {
  uint32_t t = S;
  while (t) {
    uint32_t a = t & -t; t ^= a;
    int ai = __builtin_ctz(a);
    uint32_t rest = S & ~((a << 1) - 1);
    if (hasTriangleIn(adj[ai] & rest)) return 1;
  }
  return 0;
}
static int hasEdgeIn(uint32_t S) {
  uint32_t t = S;
  while (t) { uint32_t a = t & -t; t ^= a; int ai = __builtin_ctz(a); if (adj[ai] & t) return 1; }
  return 0;
}
static int forbiddenClique(uint32_t S) {
  // adding u to X keeps X K_{klim-1}-free iff S = X cap N(u) is K_{klim-2}-free
  if (klim - 2 >= 4) return hasK4In(S);
  if (klim - 2 == 3) return hasTriangleIn(S);
  if (klim - 2 == 2) return hasEdgeIn(S);
  return 0;
}
static int hasIndep4(uint32_t Y) {
  uint32_t a_set = Y;
  while (a_set) {
    uint32_t a = a_set & -a_set; a_set ^= a;
    int ai = __builtin_ctz(a);
    uint32_t y2 = a_set & ~adj[ai];
    while (y2) {
      uint32_t b = y2 & -y2; y2 ^= b;
      int bi = __builtin_ctz(b);
      uint32_t y3 = y2 & ~adj[bi];
      while (y3) {
        uint32_t c = y3 & -y3; y3 ^= c;
        int ci = __builtin_ctz(c);
        if (y3 & ~adj[ci]) return 1;
      }
    }
  }
  return 0;
}
static void pushX(int i, uint32_t X, int sz) {
  if (nX[i] == Xcap[i]) {
    Xcap[i] = Xcap[i] ? Xcap[i] * 2 : 1024;
    Xlist[i] = realloc(Xlist[i], sizeof(uint32_t) * Xcap[i]);
    Xsz[i] = realloc(Xsz[i], sizeof(int) * Xcap[i]);
  }
  Xlist[i][nX[i]] = X; Xsz[i][nX[i]] = sz; nX[i]++;
}
static void buildT(int i) {
  nT = 0;
  for (int u = 0; u <= i; u++) { incStart[u] = 0; byLastStart[u] = 0; }
  int kk = k - 1;
  if (kk <= 0 || kk > i) return;
  uint32_t lim = 1u << i;
  for (uint32_t m = (1u << kk) - 1; m < lim; ) {
    if (!hasTriangleIn(m)) { Tmask[nT] = m; Tlast[nT] = 31 - __builtin_clz(m); nT++; }
    uint32_t c = m & -m, r = m + c;
    if (!r) break;
    m = (((m ^ r) >> 2) / c) | r;
  }
  int pos = 0;
  for (int u = 0; u < i; u++) { incStart[u] = pos; for (int t = 0; t < nT; t++) if (Tmask[t] >> u & 1) incList[pos++] = t; }
  incStart[i] = pos;
  pos = 0;
  for (int u = 0; u < i; u++) { byLastStart[u] = pos; for (int t = 0; t < nT; t++) if (Tlast[t] == u) byLastList[pos++] = t; }
  byLastStart[i] = pos;
}
static void printSol(void) {
  printf("SOL %lld:", sols);
  for (int a = 0; a < n; a++) for (int b = a + 1; b < n; b++) if (solAdj[a] >> b & 1) printf(" %d-%d", a, b);
  printf("\n"); fflush(stdout);
}
static void report(void) {
  printf("TIMEOUT nodes=%lld sols=%lld time=%.2fs\n", nodes, sols, elapsed());
  for (int i = 0; i <= n; i++) if (levelNodes[i]) printf("level %d: dfs=%lld Xvalid=%lld\n", i, levelNodes[i], xcount[i]);
  fflush(stdout);
  exit(0);
}
static void Xdfs(int i, int u, uint32_t X, int sz, int cnt0) {
  if (u == i) {
    for (int t = 0; t < nT; t++) if (!Thit[t]) return;
    if (alphap) { uint32_t Y = ((1u << i) - 1) & ~X; if (hasIndep4(Y)) return; }
    if (sym && total0 + cnt0 + (n - 1 - i) < capd) return;
    pushX(i, X, sz);
    return;
  }
  if (!(sym && u == 0 && i <= capd)) {
    int dead = 0;
    for (int p = byLastStart[u]; p < byLastStart[u+1]; p++) if (!Thit[byLastList[p]]) { dead = 1; break; }
    if (!dead) Xdfs(i, u + 1, X, sz, cnt0);
  }
  if (sym && u == 0 && i > capd) return;
  if (sz < capd && deg[u] < capd) {
    uint32_t S = X & adj[u];
    if (!forbiddenClique(S)) {
      int nundo = 0;
      for (int p = incStart[u]; p < incStart[u+1]; p++) {
        int t = incList[p];
        Tused[t] |= 1u << u;
        if (!Thit[t] && (Tused[t] & adj[u])) { Thit[t] = 1; undoList[u][nundo++] = t; }
      }
      int dead = 0;
      for (int p = byLastStart[u]; p < byLastStart[u+1]; p++) if (!Thit[byLastList[p]]) { dead = 1; break; }
      if (!dead) {
        int pruned = 0;
        if (alphap) { uint32_t Y = ((1u << i) - 1) & ~(X | (1u << u)); if (hasIndep4(Y)) pruned = 1; }
        if (!pruned) Xdfs(i, u + 1, X | (1u << u), sz + 1, cnt0 + (sym && u == 0));
      }
      for (int p = incStart[u]; p < incStart[u+1]; p++) Tused[incList[p]] &= ~(1u << u);
      for (int q = 0; q < nundo; q++) Thit[undoList[u][q]] = 0;
    }
  }
}
static void dfs(int i) {
  nodes++; levelNodes[i]++;
  if (tlimit > 0 && (nodes & 1023) == 0 && elapsed() > tlimit) report();
  buildT(i);
  nX[i] = 0;
  Xdfs(i, 0, 0, 0, 0);
  xcount[i] += nX[i];
  for (int q = 0; q < nX[i]; q++) {
    uint32_t X = Xlist[i][q]; int sz = Xsz[i][q];
    for (int v = 0; v < i; v++) if (X >> v & 1) { adj[v] |= 1u << i; deg[v]++; }
    deg[i] = sz; adj[i] = X;
    int add0 = (X & 1) ? 1 : 0;
    if (i == n - 1) {
      sols++;
      if (maxsol == 0 || sols <= maxsol) { memcpy(solAdj, adj, sizeof(uint32_t) * n); printSol(); }
    } else {
      total0 += add0; dfs(i + 1); total0 -= add0;
    }
    for (int v = 0; v < i; v++) if (X >> v & 1) { adj[v] &= ~(1u << i); deg[v]--; }
    deg[i] = 0; adj[i] = 0;
  }
}
int main(int argc, char **argv) {
  n = atoi(argv[1]); k = atoi(argv[2]); klim = atoi(argv[3]);
  capd = argc > 4 ? atoi(argv[4]) : n - 1;
  sym = argc > 5 ? atoi(argv[5]) : 0;
  maxsol = argc > 6 ? atoi(argv[6]) : 0;
  if (argc > 7) tlimit = atof(argv[7]);
  alphap = argc > 8 ? atoi(argv[8]) : 0;
  if (alphap && n < klim + 5) { fprintf(stderr, "alpha prune invalid for n < klim+5\n"); return 1; }
  if (klim > 5) { fprintf(stderr, "klim>5 unsupported\n"); return 1; }
  clock_gettime(CLOCK_MONOTONIC, &t0g);
  dfs(0);
  double dt = elapsed();
  printf("DONE n=%d k=%d klim=%d capd=%d sym=%d alpha=%d nodes=%lld sols=%lld time=%.2fs\n",
         n, k, klim, capd, sym, alphap, nodes, sols, dt);
  for (int i = 0; i <= n; i++) if (levelNodes[i]) printf("level %d: dfs=%lld Xvalid=%lld\n", i, levelNodes[i], xcount[i]);
  return 0;
}
