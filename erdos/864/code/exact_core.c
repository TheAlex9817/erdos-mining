/* Program 1 (T-first, incremental bitsets).
   Decide whether there is a set A of m integers, diameter <= LMAX, with at most one
   repeated pair sum (a<=b, diagonal allowed).  Case split by the reflected core
   R = A ∩ (σ-A), normalised to min R = 0, max R = T (so σ = T).
   Usage: core1 m LMAX [rlo rhi] [Tlo Thi]
   Prints per (r,T) counts of valid cores and full solutions. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define OFF 200            /* element x stored at index x+OFF, x in [-OFF, OFF) */
#define EW 7               /* words for element bitset (448 bits) */
#define SW 13              /* words for sum bitset (832 bits) ; sum index = ix+iy */
typedef uint64_t u64;

static int m, LMAX, T, r, k, mid, nout;
static u64 Sbits[SW];      /* used sums (T counted as used) */
static int elems[64], ne;  /* current elements (actual values) */
static long long ncore, nsol, nodes_core, nodes_out;
static int printed = 0;

static inline int testbit(const u64 *b, int i){ return (b[i>>6]>>(i&63))&1; }
static inline void setbit(u64 *b, int i){ b[i>>6] |= 1ULL<<(i&63); }
static inline void clrbit(u64 *b, int i){ b[i>>6] &= ~(1ULL<<(i&63)); }

/* try to add element x: all sums x+e (e in elems) and 2x must be unused, and distinct among
   themselves (automatic since e distinct and x not in elems). If ok, set them and return 1. */
static int add_elem(int x, int *saved_n){
  int ix = x + OFF;
  int s2 = 2*ix;
  if (testbit(Sbits, s2)) return 0;
  for (int i=0;i<ne;i++){ int s = ix + elems[i] + OFF; if (testbit(Sbits, s)) return 0; }
  for (int i=0;i<ne;i++){ setbit(Sbits, ix + elems[i] + OFF); }
  setbit(Sbits, s2);
  elems[ne++] = x;
  *saved_n = ne;
  return 1;
}
static void remove_last(void){
  int x = elems[--ne]; int ix = x + OFF;
  for (int i=0;i<ne;i++) clrbit(Sbits, ix + elems[i] + OFF);
  clrbit(Sbits, 2*ix);
}

static void report(void){
  nsol++;
  if (printed < 20){
    printed++;
    int a[64]; int n=ne; memcpy(a, elems, sizeof(int)*n);
    for (int i=1;i<n;i++){ int v=a[i], j=i-1; while(j>=0 && a[j]>v){a[j+1]=a[j]; j--;} a[j+1]=v; }
    printf("SOLUTION r=%d T=%d :", r, T);
    for (int i=0;i<n;i++) printf(" %d", a[i]-a[0]);
    printf("\n"); fflush(stdout);
  }
}

/* outliers in increasing order; candidate filter: z is forbidden if z+e in S for some e,
   computed word-parallel as F = OR_e (S >> (e+OFF)), indexed by z+OFF. */
static inline void or_shr(u64 *F, const u64 *S, int sh, int w0, int w1){
  int q = sh >> 6, rr = sh & 63;
  for (int w = w0; w <= w1; w++){
    int a = w + q;
    u64 lo = (a < SW) ? S[a] : 0, hi = (a+1 < SW) ? S[a+1] : 0;
    F[w] |= rr ? ((lo >> rr) | (hi << (64-rr))) : lo;
  }
}
static void out_dfs(int need, int zmin, int curmin, int curmax){
  if (need == 0){ report(); return; }
  int hi = curmin + LMAX;
  int lo = curmax - LMAX; if (lo < zmin) lo = zmin;
  if (lo > hi) return;
  u64 F[EW+1]; memset(F, 0, sizeof F);
  int w0 = (lo+OFF)>>6, w1 = (hi+OFF)>>6;
  for (int i=0;i<ne;i++) or_shr(F, Sbits, elems[i]+OFF, w0, w1);
  for (int z = lo; z <= hi; z++){
    int iz = z + OFF;
    if ((F[iz>>6]>>(iz&63))&1) continue;
    nodes_out++;
    if (testbit(Sbits, 2*iz)) continue;
    int nmin = z < curmin ? z : curmin, nmax = z > curmax ? z : curmax;
    int dummy;
    if (!add_elem(z, &dummy)) { fprintf(stderr,"filter inconsistency\n"); exit(3); }
    out_dfs(need-1, z+1, nmin, nmax);
    remove_last();
  }
}

static void core_dfs(int depth, int bprev){
  if (depth == k){
    ncore++;
    /* outliers: z in [T-LMAX, LMAX], increasing */
    out_dfs(nout, T - LMAX, 0, T);
    return;
  }
  /* next b in (bprev, T/2) strictly (b < T/2) */
  int blo = bprev+1, bhi = (T-1)/2;
  if (blo > bhi) return;
  u64 F[EW+1]; memset(F, 0, sizeof F);
  int w0 = (blo+OFF)>>6, w1 = (bhi+OFF)>>6;
  for (int i=0;i<ne;i++) or_shr(F, Sbits, elems[i]+OFF, w0, w1);
  for (int b = blo; b <= bhi; b++){
    int ib = b + OFF;
    if ((F[ib>>6]>>(ib&63))&1) continue;
    nodes_core++;
    int d1, d2;
    if (!add_elem(b, &d1)) continue;
    /* add T-b : its sum with b equals T which is marked used; handle specially */
    int x = T - b, ix = x + OFF;
    int ok = 1;
    if (testbit(Sbits, 2*ix)) ok = 0;
    for (int i=0;i<ne && ok;i++){ if (elems[i]==b) continue; if (testbit(Sbits, ix + elems[i] + OFF)) ok = 0; }
    if (!ok){ remove_last(); continue; }
    /* the new sums of T-b are mutually distinct (distinct partners) and 2x distinct from x+e (x!=e) */
    for (int i=0;i<ne;i++){ if (elems[i]==b) continue; setbit(Sbits, ix + elems[i] + OFF); }
    setbit(Sbits, 2*ix);
    elems[ne++] = x;
    core_dfs(depth+1, b);
    /* undo T-b */
    ne--;
    for (int i=0;i<ne;i++){ if (elems[i]==b) continue; clrbit(Sbits, ix + elems[i] + OFF); }
    clrbit(Sbits, 2*ix);
    remove_last(); /* undo b */
  }
}

int main(int argc, char **argv){
  if (argc < 3){ fprintf(stderr,"usage\n"); return 1; }
  m = atoi(argv[1]); LMAX = atoi(argv[2]);
  if (LMAX >= OFF){ fprintf(stderr,"LMAX too big\n"); return 1; }
  int rlo = 2, rhi = m, Tlo=-1, Thi=-1;
  if (argc >= 5){ rlo = atoi(argv[3]); rhi = atoi(argv[4]); }
  if (argc >= 7){ Tlo = atoi(argv[5]); Thi = atoi(argv[6]); }
  long long C = (long long)m*(m-1)/2;
  long long totsol = 0;
  for (r = rhi; r >= rlo; r--){
    k = r/2; mid = r%2; nout = m - r;
    if (r < 2) continue;
    long long p = mid ? (r-1)/2 : r/2;
    long long D = ((long long)r*(r-1)/2 - p)/2;
    if (C - D > LMAX) { continue; }  /* case impossible by difference counting */
    long long rc=0, rs=0;
    int t0 = (r*r)/4, t1 = LMAX;
    if (Tlo >= 0){ if (Tlo>t0) t0=Tlo; if (Thi<t1) t1=Thi; }
    for (T = t0; T <= t1; T++){
      if (mid && (T&1)) continue;
      memset(Sbits,0,sizeof Sbits); ne = 0; ncore = nsol = 0;
      int dummy;
      /* T itself is the exceptional sum: mark used so no other pair (and no outlier) hits it */
      setbit(Sbits, T + 2*OFF);
      /* element 0 */
      add_elem(0, &dummy);
      /* element T : sum 0+T = T is used -> add manually */
      { int x=T, ix=x+OFF; if (testbit(Sbits,2*ix)) continue; setbit(Sbits,2*ix); elems[ne++]=x; }
      if (mid){
        int x=T/2, ix=x+OFF; int ok=1;
        /* x+x = T (exceptional, fine); x+0 and x+T new */
        if (testbit(Sbits, ix+0+OFF) || testbit(Sbits, ix+T+OFF)) ok=0;
        if (!ok) continue;
        setbit(Sbits, ix+0+OFF); setbit(Sbits, ix+T+OFF); elems[ne++]=x;
      }
      core_dfs(1, 0);
      if (ncore || nsol) printf("r=%d T=%d cores=%lld sols=%lld\n", r, T, ncore, nsol);
      rc += ncore; rs += nsol;
    }
    printf("CASE r=%d outliers=%d D=%lld : valid cores %lld, solutions %lld\n", r, nout, D, rc, rs);
    fflush(stdout);
    totsol += rs;
  }
  printf("TOTAL solutions %lld  (nodes core %lld, out %lld)\n", totsol, nodes_core, nodes_out);
  return 0;
}
