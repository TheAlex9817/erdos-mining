#!/usr/bin/env python3
"""gen_search.py -- emit a self-contained C exhaustive DFS for one design
search instance, compile it, and run it.

This is a second, independent method for the UNSAT claims that the SAT
encoding produces: plain depth-first search with early cycle checks, no SAT.

Usage: python3 gen_search.py BASE(n) LIBN P1,P2,... [--order 0,1,2,...]
Prints the C program's output (UNSAT or the first design found).
"""
import sys, os, subprocess, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness64 as H

TEMPLATE = r"""
#include <stdio.h>
#include <stdint.h>
#include <string.h>
typedef unsigned __int128 u128;
#define MAXK 64
#define NB %(NB)d
#define NOPT %(NOPT)d
static const int OPT_SIZE[NOPT] = %(OPT_SIZE)s;
static const u128 OPT_M[NOPT][3] = %(OPT_M)s;
#define NCYC %(NCYC)d
static const int CYC_K[NCYC] = %(CYC_K)s;
static const int CYC_V[NCYC][MAXK] = %(CYC_V)s;
static const int CYC_PAIR[NCYC][MAXK] = %(CYC_PAIR)s;
static const u128 POWERS = %(POWERS)s;
static const int TRIG_START[NB + 1] = %(TRIG_START)s;
static const int TRIG_LIST[NCYC] = %(TRIG_LIST)s;
static int assign[NB];
static int solution[NB];
static int found = 0;
static int nodes = 0;
static inline int popcnt128(u128 x) { uint64_t a = (uint64_t)x, b = (uint64_t)(x >> 64);
  return __builtin_popcountll(a) + __builtin_popcountll(b); }
static inline int ctz128(u128 x) { uint64_t a = (uint64_t)x;
  return a ? __builtin_ctzll(a) : 64 + __builtin_ctzll((uint64_t)(x >> 64)); }
static inline u128 sumset(u128 A, u128 B) {
  if (popcnt128(A) > popcnt128(B)) { u128 t = A; A = B; B = t; }
  u128 out = 0;
  while (A) { int b = ctz128(A); out |= B << b; A &= A - 1; }
  return out;
}
static void dfs(int pos) {
  nodes++;
  if (pos == NB) { found = 1; memcpy(solution, assign, sizeof(assign)); return; }
  for (int o = 0; o < NOPT && !found; o++) {
    assign[pos] = o;
    int ok = 1;
    for (int ci = TRIG_START[pos]; ci < TRIG_START[pos + 1] && ok; ci++) {
      int c = TRIG_LIST[ci];
      u128 mask = 1;
      for (int i = 0; i < CYC_K[c]; i++) {
        mask = sumset(mask, OPT_M[assign[CYC_V[c][i]]][CYC_PAIR[c][i]]);
        if (!mask) break;
      }
      mask <<= CYC_K[c];
      if (mask & POWERS) ok = 0;
    }
    if (ok) dfs(pos + 1);
  }
}
int main(void) {
  dfs(0);
  if (found) {
    printf("SAT design: ");
    for (int i = 0; i < NB; i++) printf("%%d ", solution[i]);
    printf("\n");
  } else printf("UNSAT: no design (%%d nodes)\n", nodes);
  return 0;
}
"""

def u128c(x):
    hi, lo = x >> 64, x & ((1 << 64) - 1)
    return f"(((u128)0x{hi:x}ULL << 64) | (u128)0x{lo:x}ULL)"

def main():
    n = int(sys.argv[1])
    lib = H.load_library(sys.argv[2])
    P = set(int(x) for x in sys.argv[3].split(","))
    order = list(range(n))
    if "--order" in sys.argv:
        order = [int(x) for x in sys.argv[sys.argv.index("--order") + 1].split(",")]
    gs = H.geng(["-c", "-d3", "-D3", str(n)])
    worst = 0
    for gi, g in enumerate(gs):
        base = H.Base(g)
        pos = {v: i for i, v in enumerate(order)}
        opts = []
        for p in lib:
            for pm in p.portmaps:
                m = []
                for (ei, ej) in [(0, 1), (1, 2), (0, 2)]:
                    m.append(p.smask(pm[ei], pm[ej]))
                opts.append((p.size, m))
        trig = [[] for _ in range(n)]
        cyc_data = []
        for T in base.cycles:
            k = len(T)
            vs = [pos[v] for v in T]
            pairs = []
            for i in range(k):
                v = T[i]
                prev, nxt = T[i - 1], T[(i + 1) % k]
                ei = base.inc[v].index(prev)
                ej = base.inc[v].index(nxt)
                pairs.append({(0, 1): 0, (1, 2): 1, (0, 2): 2}[(min(ei, ej), max(ei, ej))])
            cid = len(cyc_data)
            cyc_data.append((k, vs, pairs))
            last = max(vs)
            trig[last].append(cid)
        trig_start = [0] * (n + 1)
        trig_list = []
        for i in range(n):
            trig_start[i] = len(trig_list)
            trig_list += trig[i]
        trig_start[n] = len(trig_list)
        maxlen = 0
        for p in lib:
            if p.cycles:
                maxlen = max(maxlen, max(p.cycles))
            for i in range(3):
                for j in range(3):
                    if p.S[i][j]:
                        maxlen = max(maxlen, max(p.S[i][j]))
        bound = n + n * maxlen
        powers = sum(1 << L for L in H.powers_up_to(bound))
        src = TEMPLATE % dict(
            NB=n, NOPT=len(opts),
            OPT_SIZE="{" + ",".join(str(s) for s, _ in opts) + "}",
            OPT_M="{" + ",".join("{" + ",".join(u128c(m) for m in ms) + "}" for _, ms in opts) + "}",
            NCYC=len(cyc_data),
            CYC_K="{" + ",".join(str(c[0]) for c in cyc_data) + "}",
            CYC_V="{" + ",".join("{" + ",".join(str(x) for x in c[1]) + "}" for c in cyc_data) + "}",
            CYC_PAIR="{" + ",".join("{" + ",".join(str(x) for x in c[2]) + "}" for c in cyc_data) + "}",
            POWERS=u128c(powers),
            TRIG_START="{" + ",".join(str(x) for x in trig_start) + "}",
            TRIG_LIST="{" + ",".join(str(x) for x in trig_list) + "}",
        )
        path = "/tmp/opencode/gen_search.c"
        exe = "/tmp/opencode/gen_search"
        open(path, "w").write(src)
        subprocess.run(["gcc", "-O2", "-o", exe, path], check=True)
        out = subprocess.run([exe], capture_output=True, text=True).stdout.strip()
        print(f"base {gi} (n={n}): {out}")
        if "SAT" in out:
            return
    print("all bases UNSAT by DFS")

if __name__ == "__main__":
    main()
