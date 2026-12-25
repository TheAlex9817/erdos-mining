// Independent exact enumerator of unit-fraction violations in [1,N]:
// 1/a = sum_{i=1..k} 1/b_i, a < b1 < ... < bk <= N, for k=2..KMAX.
// Uses exact __int128 scaled weights L = lcm(1..N) and exact r-term
// max/min sum bounds (no floating point).
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
typedef __int128 i128;
static long long N, KMAX;
static i128 L;
static i128 W[200], pref[200];
static long long chosen[64];
static long long cnt;
static i128 gcd128(i128 a, i128 b){ if(a<0)a=-a; while(b){i128 t=a%b;a=b;b=t;} return a; }

static void dfs(long long a, int k, int r, long long start, i128 R, int depth) {
    if (r == 1) {
        // need R == W[b] = L/b for some b in [start,N]
        if (R <= 0) return;
        if (L % R != 0) return;
        i128 bq = L / R;
        if (bq < start || bq > N) return;
        long long b = (long long)bq;
        cnt++;
        printf("%lld", a);
        for (int i = 0; i < depth; i++) printf(" %lld", chosen[i]);
        printf(" %lld\n", b);
        return;
    }
    if (start + r - 1 > N) return;
    // exact bounds for r remaining distinct terms from [start,N]
    i128 maxs = pref[start + r - 1] - pref[start - 1];
    i128 mins = pref[N] - pref[N - r];
    if (maxs < R) return;
    if (mins > R) return;
    long long hi = N - r + 1;
    for (long long b = start; b <= hi; b++) {
        i128 w = W[b];
        if (w >= R) continue; // remaining terms positive
        i128 R2 = R - w;
        // quick bounds for r-1 terms from [b+1,N]
        int r2 = r - 1;
        if ((b + 1) + r2 - 1 > N) break;
        i128 maxs2 = pref[(b + 1) + r2 - 1] - pref[(b + 1) - 1];
        i128 mins2 = pref[N] - pref[N - r2];
        if (maxs2 < R2 || mins2 > R2) continue;
        chosen[depth] = b;
        dfs(a, k, r2, b + 1, R2, depth + 1);
    }
}

int main(int argc, char **argv) {
    N = atoll(argv[1]);
    KMAX = atoll(argv[2]);
    L = 1;
    for (long long i = 2; i <= N; i++) L = L / gcd128(L, (i128)i) * (i128)i;
    W[0] = 0; pref[0] = 0;
    for (long long i = 1; i <= N; i++) {
        W[i] = L / (i128)i;
        pref[i] = pref[i-1] + W[i];
    }
    cnt = 0;
    for (int k = 2; k <= KMAX; k++) {
        long long amax = N / k;
        for (long long a = 1; a <= amax; a++) {
            dfs(a, k, k, a + 1, W[a], 0);
        }
    }
    fprintf(stderr, "N=%lld KMAX=%lld total=%lld Lbits=%d\n", N, KMAX, cnt, (int)(sizeof(L)*8));
    return 0;
}
