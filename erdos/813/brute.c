// Independent brute force: enumerate ALL graphs on n vertices, count those
// that are K4-free and where every k-set contains a triangle.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
static int n, k;
static uint32_t adj[20];
int main(int argc, char **argv) {
  n = atoi(argv[1]); k = atoi(argv[2]);
  int pa[200], pb[200], np = 0;
  for (int a = 0; a < n; a++) for (int b = a+1; b < n; b++) { pa[np]=a; pb[np]=b; np++; }
  long long cnt = 0;
  for (uint64_t mask = 0; mask < (1ull<<np); mask++) {
    for (int a = 0; a < n; a++) adj[a] = 0;
    for (int p = 0; p < np; p++) if (mask>>p&1) { int a=pa[p],b=pb[p]; adj[a]|=1u<<b; adj[b]|=1u<<a; }
    int ok = 1;
    for (int a = 0; a < n && ok; a++) for (int b = a+1; b < n && ok; b++) if (adj[a]>>b&1)
      for (int c = b+1; c < n && ok; c++) if ((adj[a]>>c&1) && (adj[b]>>c&1))
        for (int d = c+1; d < n; d++) if ((adj[a]>>d&1) && (adj[b]>>d&1) && (adj[c]>>d&1)) { ok = 0; break; }
    if (!ok) continue;
    for (uint32_t S = (1u<<k)-1; S < (1u<<n); ) {
      int tri = 0; uint32_t t = S;
      while (t) { int a = __builtin_ctz(t); t &= t-1; uint32_t s = adj[a]&t;
        while (s) { int b = __builtin_ctz(s); s &= s-1; if (adj[b]&s) { tri = 1; break; } } if (tri) break; }
      if (!tri) { ok = 0; break; }
      uint32_t c = S & -S, r = S + c; if (!r) break; S = (((S^r)>>2)/c)|r;
    }
    if (ok) cnt++;
  }
  printf("brute n=%d k=%d count=%lld\n", n, k, cnt);
  return 0;
}
