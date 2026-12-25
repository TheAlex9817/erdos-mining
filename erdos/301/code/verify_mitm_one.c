// Independent feasibility checker for one a and a filtered denominator set B:
// checks whether any subset S of B of size k in [KMIN,KMAX] has sum_{b in S} 1/b = 1/a.
// Exact integer arithmetic scaled by L=lcm(1..85); sort-based meet-in-the-middle,
// exact r-term min/max bounds (no floating point).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned __int128 u128;

static long long B[256], m, m1, fa;
static u128 W[256], target, L;
static int KMIN, KMAX, found;
static u128 *arr; static size_t arrn, arrcap;
static int K1, K2; static u128 lo1, hi1, lo2, hi2;

static u128 gcd128(u128 a, u128 b){ while(b){ u128 t=a%b; a=b; b=t; } return a; }
static int cmp128(const void *x, const void *y){ u128 a=*(const u128*)x, b=*(const u128*)y; return a<b?-1:(a>b?1:0); }

static void gen1(int idx, int ch, u128 sum){
    if (ch == K1) {
        if (sum >= lo1 && sum <= hi1) {
            if (arrn == arrcap) { arrcap = arrcap ? arrcap*2 : (1<<16); arr = realloc(arr, arrcap*sizeof(u128)); }
            arr[arrn++] = sum;
        }
        return;
    }
    int r = K1 - ch;
    if (idx + r > m1) return;
    for (int i = idx; i <= m1 - r; i++) {
        u128 ns = sum + W[i];
        if (ns > hi1) continue; // W decreases with i; later may be smaller
        gen1(i+1, ch+1, ns);
    }
}
static void gen2(int idx, int ch, u128 sum){
    if (found) return;
    if (ch == K2) {
        if (sum < lo2 || sum > hi2) return;
        if (sum > target) return;
        u128 need = target - sum;
        if (bsearch(&need, arr, arrn, sizeof(u128), cmp128)) { found = 1; }
        return;
    }
    int r = K2 - ch;
    if (idx + (m - m1) - r > m - r) {} // no-op
    if (idx + r > m) return;
    for (int i = idx; i <= m - r; i++) {
        u128 ns = sum + W[i];
        if (ns > hi2) continue;
        gen2(i+1, ch+1, ns);
        if (found) return;
    }
}
static u128 maxsum(int start, int end, int k){
    u128 s=0; for(int i=0;i<k;i++) s+=W[start+i]; return s; // W sorted descending
}
static u128 minsum(int start, int end, int k){
    u128 s=0; for(int i=0;i<k;i++) s+=W[end-1-i]; return s;
}

int main(int argc, char **argv){
    if (argc < 4) { fprintf(stderr, "usage: %s a KMIN KMAX b1..bm\n", argv[0]); return 2; }
    fa = atoll(argv[1]); KMIN = atoi(argv[2]); KMAX = atoi(argv[3]);
    m = argc - 4;
    for (int i=0;i<m;i++) B[i] = atoll(argv[4+i]);
    // sort B ascending (W descending)
    for (int i=0;i<m;i++) for (int j=i+1;j<m;j++) if (B[j]<B[i]) { long long t=B[i];B[i]=B[j];B[j]=t; }
    L = 1; for (long long i=2;i<=85;i++) L = L/gcd128(L,(u128)i)*(u128)i;
    for (int i=0;i<m;i++) { if (L % (u128)B[i]) { fprintf(stderr,"bad L\n"); return 2; } W[i]=L/(u128)B[i]; }
    target = L/(u128)fa;
    m1 = m/2;
    for (int K=KMIN; K<=KMAX && !found; K++) {
        if (K > m) break;
        for (int i=0;i<=K && !found;i++) {
            K1=i; K2=K-i;
            if (K1>m1 || K2>m-m1) continue;
            if (K1==0) { if (0>=lo1 && 0<=hi1) {} }
            u128 mx1 = K1? maxsum(0,m1,K1):0;
            u128 mn1 = K1? minsum(0,m1,K1):0;
            u128 mx2 = K2? maxsum(m1,m,K2):0;
            u128 mn2 = K2? minsum(m1,m,K2):0;
            if (mx1+mx2 < target || mn1+mn2 > target) continue;
            // exact interval bounds
            u128 low1 = (target > mx2) ? target - mx2 : 0;
            u128 high1 = (target >= mn2) ? target - mn2 : 0;
            u128 low2 = (target > mx1) ? target - mx1 : 0;
            u128 high2 = (target >= mn1) ? target - mn1 : 0;
            lo1=low1; hi1=high1; lo2=low2; hi2=high2;
            arrn=0; gen1(0,0,0);
            if (arrn==0) continue;
            qsort(arr, arrn, sizeof(u128), cmp128);
            gen2(m1,0,0);
        }
    }
    if (found) { printf("VIOLATION a=%lld\n", fa); return 1; }
    printf("OK a=%lld m=%lld\n", fa, m);
    return 0;
}
