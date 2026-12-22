// Exact search: K4-free graphs on n vertices where every k-set contains a triangle.
// Vertex-by-vertex construction: vertex i picks X = N(i) cap {0..i-1}.
// Per-level storage of the collected X list; per-depth undo logs.
// Pruning: degree cap (Delta <= k-1), K4-free (X triangle-free), and for each
// triangle-free (k-1)-set T of the prefix, X cap T must contain an edge.
// sym=1: vertex 0 is a maximum-degree vertex and N(0) = {1..capd} (WLOG by relabeling).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>

#define MAXN 20
#define MAXT 13000
#define MAXLIST 40000

static int n, k, capd, sym;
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
static int incStart[MAXN+1], incList[MAXT*6];
static int byLastStart[MAXN+1], byLastList[MAXT];
static int undoList[MAXN][MAXT];

static uint32_t Xlist[MAXN][MAXLIST];
static int Xsz[MAXN][MAXLIST];
static int nX[MAXN];

static void printSol(void) {
  printf("SOL %lld:", sols);
  for (int a = 0; a < n; a++) for (int b = a+1; b < n; b++) if (solAdj[a]>>b&1) printf(" %d-%d", a, b);
  printf("\n"); fflush(stdout);
}

static double elapsed(void) {
  struct timespec t; clock_gettime(CLOCK_MONOTONIC,&t);
  return (t.tv_sec-t0g.tv_sec)+(t.tv_nsec-t0g.tv_nsec)/1e9;
}

static void report(void) {
  printf("TIMEOUT nodes=%lld sols=%lld time=%.2fs\n", nodes, sols, elapsed());
  for (int i=0;i<=n;i++) if (levelNodes[i]) printf("level %d: dfs=%lld Xvalid=%lld\n", i, levelNodes[i], xcount[i]);
  fflush(stdout);
  exit(0);
}

static void buildT(int i) {
  nT = 0;
  for (int u = 0; u <= i; u++) { incStart[u] = 0; byLastStart[u] = 0; }
  int kk = k - 1;
  if (kk <= 0 || kk > i) return;
  uint32_t lim = 1u << i;
  for (uint32_t m = (1u<<kk) - 1; m < lim; ) {
    int tf = 1;
    uint32_t t = m;
    while (t && tf) {
      int a = __builtin_ctz(t); t &= t-1;
      uint32_t s = adj[a] & t;
      while (s) { int b = __builtin_ctz(s); s &= s-1; if (adj[b] & s) { tf = 0; break; } }
    }
    if (tf) { Tmask[nT] = m; Tlast[nT] = 31 - __builtin_clz(m); nT++; }
    uint32_t c = m & -m, r = m + c;
    if (!r) break;
    m = (((m ^ r) >> 2) / c) | r;
  }
  int pos = 0;
  for (int u = 0; u < i; u++) {
    incStart[u] = pos;
    for (int t = 0; t < nT; t++) if (Tmask[t] >> u & 1) incList[pos++] = t;
  }
  incStart[i] = pos;
  pos = 0;
  for (int u = 0; u < i; u++) {
    byLastStart[u] = pos;
    for (int t = 0; t < nT; t++) if (Tlast[t] == u) byLastList[pos++] = t;
  }
  byLastStart[i] = pos;
}

static void Xdfs(int i, int u, uint32_t X, int sz, int cnt0) {
  if (u == i) {
    for (int t = 0; t < nT; t++) if (!Thit[t]) return;
    if (sym && total0 + cnt0 + (n-1-i) < capd) return;
    Xlist[i][nX[i]] = X; Xsz[i][nX[i]] = sz; nX[i]++;
    return;
  }
  if (!(sym && u == 0 && i <= capd)) {
    int dead = 0;
    for (int p = byLastStart[u]; p < byLastStart[u+1]; p++) if (!Thit[byLastList[p]]) { dead = 1; break; }
    if (!dead) Xdfs(i, u+1, X, sz, cnt0);
  }
  if (sym && u == 0 && i > capd) return;
  if (sz < k-1 && deg[u] < capd) {
    uint32_t S = X & adj[u];
    int tri = 0;
    uint32_t s = S;
    while (s) { int a = __builtin_ctz(s); s &= s-1; if (adj[a] & s) { tri = 1; break; } }
    if (!tri) {
      int nundo = 0;
      for (int p = incStart[u]; p < incStart[u+1]; p++) {
        int t = incList[p];
        Tused[t] |= 1u<<u;
        if (!Thit[t] && (Tused[t] & adj[u])) { Thit[t] = 1; undoList[u][nundo++] = t; }
      }
      int dead = 0;
      for (int p = byLastStart[u]; p < byLastStart[u+1]; p++) if (!Thit[byLastList[p]]) { dead = 1; break; }
      if (!dead) Xdfs(i, u+1, X | (1u<<u), sz+1, cnt0 + (sym && u == 0));
      for (int p = incStart[u]; p < incStart[u+1]; p++) Tused[incList[p]] &= ~(1u<<u);
      for (int q = 0; q < nundo; q++) Thit[undoList[u][q]] = 0;
    }
  }
}

static void dfs(int i) {
  nodes++; levelNodes[i]++;
  if (tlimit > 0 && (nodes & 2047) == 0 && elapsed() > tlimit) report();
  buildT(i);
  nX[i] = 0;
  Xdfs(i, 0, 0, 0, 0);
  xcount[i] += nX[i];
  for (int q = 0; q < nX[i]; q++) {
    uint32_t X = Xlist[i][q]; int sz = Xsz[i][q];
    for (int v = 0; v < i; v++) if (X>>v&1) { adj[v] |= 1u<<i; deg[v]++; }
    deg[i] = sz; adj[i] = X;
    int add0 = (X & 1) ? 1 : 0;
    if (i == n-1) {
      sols++;
      if (maxsol == 0 || sols <= maxsol) { memcpy(solAdj, adj, sizeof(uint32_t)*n); printSol(); }
    } else {
      total0 += add0;
      dfs(i+1);
      total0 -= add0;
    }
    for (int v = 0; v < i; v++) if (X>>v&1) { adj[v] &= ~(1u<<i); deg[v]--; }
    deg[i] = 0; adj[i] = 0;
  }
}

int main(int argc, char **argv) {
  n = atoi(argv[1]); k = atoi(argv[2]); capd = argc > 3 ? atoi(argv[3]) : k-1;
  sym = argc > 4 ? atoi(argv[4]) : 0; maxsol = argc > 5 ? atoi(argv[5]) : 0;
  if (argc > 6) tlimit = atof(argv[6]);
  memset(adj,0,sizeof adj); memset(deg,0,sizeof deg);
  clock_gettime(CLOCK_MONOTONIC,&t0g);
  dfs(0);
  double dt = elapsed();
  printf("DONE n=%d k=%d capd=%d sym=%d nodes=%lld sols=%lld time=%.2fs\n", n,k,capd,sym,nodes,sols,dt);
  for (int i=0;i<=n;i++) if (levelNodes[i]) printf("level %d: dfs=%lld Xvalid=%lld\n", i, levelNodes[i], xcount[i]);
  return 0;
}
