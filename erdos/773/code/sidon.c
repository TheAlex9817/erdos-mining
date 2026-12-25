/* Erdos #773 / OEIS A390813: local search and exact small-n search for
 * square-Sidon subsets of {1,...,n}.
 *
 * A subset S of {1,...,n} is square-Sidon iff all unordered sums
 * i^2 + j^2 (i <= j, i,j in S) are distinct.
 */
#define _POSIX_C_SOURCE 199309L
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>

#define MAXN 140
#define MAXSUM (2*MAXN*MAXN + 5)

static int N;
static long long sq[MAXN+1];
static unsigned char cnt[MAXSUM];
static short pa[MAXSUM], pb[MAXSUM];
static unsigned char inS[MAXN+1];
static int S[MAXN+1], Slen;
static int bestS[MAXN+1], bestLen;
static unsigned char bestIn[MAXN+1];
static unsigned long long rngstate;
static long long iters;

static inline unsigned long long xrand(void) {
    unsigned long long x = rngstate;
    x ^= x << 13; x ^= x >> 7; x ^= x << 17;
    rngstate = x;
    return x;
}
static inline int rnd(int m) { return (int)(xrand() % (unsigned long long)m); }

static void clear_state(void) {
    memset(cnt, 0, (size_t)(2*N*N + 3));
    memset(inS, 0, (size_t)(N + 1));
    Slen = 0;
}
static inline void add_vertex(int v) {
    long long sv = sq[v];
    for (int k = 0; k < Slen; k++) {
        int u = S[k];
        int s = (int)(sv + sq[u]);
        cnt[s] = 1; pa[s] = (short)v; pb[s] = (short)u;
    }
    int s2 = (int)(2 * sv);
    cnt[s2] = 1; pa[s2] = (short)v; pb[s2] = (short)v;
    inS[v] = 1;
    S[Slen++] = v;
}
static inline void remove_vertex(int v) {
    long long sv = sq[v];
    for (int k = 0; k < Slen; k++) {
        int u = S[k];
        if (u == v) continue;
        int s = (int)(sv + sq[u]);
        cnt[s] = 0; pa[s] = pb[s] = 0;
    }
    int s2 = (int)(2 * sv);
    cnt[s2] = 0; pa[s2] = pb[s2] = 0;
    inS[v] = 0;
    for (int k = 0; k < Slen; k++) {
        if (S[k] == v) { S[k] = S[Slen-1]; Slen--; break; }
    }
}
static inline int can_add(int v) {
    long long sv = sq[v];
    if (cnt[2*sv]) return 0;
    for (int k = 0; k < Slen; k++) {
        int u = S[k];
        if (cnt[sv + sq[u]]) return 0;
    }
    return 1;
}
static void greedy_fill(void) {
    int cand[MAXN+1], nc = 0;
    for (int v = 1; v <= N; v++) if (!inS[v]) cand[nc++] = v;
    for (int i = nc - 1; i > 0; i--) {
        int j = rnd(i + 1);
        int t = cand[i]; cand[i] = cand[j]; cand[j] = t;
    }
    for (int i = 0; i < nc; i++) if (can_add(cand[i])) add_vertex(cand[i]);
}
static void save_best(void) {
    bestLen = Slen;
    for (int i = 0; i < Slen; i++) bestS[i] = S[i];
    memset(bestIn, 0, (size_t)(N+1));
    for (int i = 0; i < Slen; i++) bestIn[bestS[i]] = 1;
}
static void load_best(void) {
    clear_state();
    for (int i = 0; i < bestLen; i++) add_vertex(bestS[i]);
}
static void shuffle_S(void) {
    for (int i = Slen - 1; i > 0; i--) {
        int j = rnd(i + 1);
        int t = S[i]; S[i] = S[j]; S[j] = t;
    }
}
static int kick_add(int v) {
    if (inS[v]) return 0;
    int ca[2*MAXN], cb[2*MAXN], m = 0;
    long long sv = sq[v];
    for (int k = 0; k < Slen; k++) {
        int u = S[k];
        int s = (int)(sv + sq[u]);
        if (cnt[s]) { ca[m] = pa[s]; cb[m] = pb[s]; m++; }
    }
    int s2 = (int)(2 * sv);
    if (cnt[s2]) { ca[m] = pa[s2]; cb[m] = pb[s2]; m++; }
    if (m == 0) { add_vertex(v); return 1; }
    unsigned char hit[2*MAXN];
    unsigned char removed[MAXN+1];
    memset(hit, 0, (size_t)m);
    memset(removed, 0, (size_t)(N+1));
    for (;;) {
        int deg[MAXN+1];
        memset(deg, 0, (size_t)(N+1) * sizeof(int));
        int active = 0;
        for (int e = 0; e < m; e++) if (!hit[e]) {
            active = 1; deg[ca[e]]++; deg[cb[e]]++;
        }
        if (!active) break;
        int bestv = -1, bestd = -1;
        for (int x = 1; x <= N; x++) {
            if (deg[x] > bestd || (deg[x] == bestd && deg[x] > 0 && rnd(2))) {
                bestd = deg[x]; bestv = x;
            }
        }
        if (bestv < 0 || bestd <= 0) break;
        removed[bestv] = 1;
        for (int e = 0; e < m; e++)
            if (!hit[e] && (ca[e] == bestv || cb[e] == bestv)) hit[e] = 1;
    }
    for (int x = 1; x <= N; x++) if (removed[x] && inS[x]) remove_vertex(x);
    if (can_add(v)) { add_vertex(v); return 1; }
    return 0;
}

static void run_search(double seconds, int seed, const char *outpath) {
    rngstate = (unsigned long long)seed * 0x9E3779B97F4A7C15ULL + 1234567ULL;
    if (!rngstate) rngstate = 1;
    struct timespec t0, t1;
    clock_gettime(CLOCK_MONOTONIC, &t0);
    clear_state();
    greedy_fill();
    save_best();
    iters = 0;
    double elapsed = 0.0;
    while (1) {
        if ((iters & 255) == 0) {
            clock_gettime(CLOCK_MONOTONIC, &t1);
            elapsed = (t1.tv_sec - t0.tv_sec) + 1e-9*(t1.tv_nsec - t0.tv_nsec);
            if (elapsed >= seconds) break;
        }
        iters++;
        if ((iters % 4000) == 0) {
            clear_state(); greedy_fill();
            if (Slen > bestLen || (Slen == bestLen && rnd(3) == 0)) save_best();
            continue;
        }
        load_best();
        shuffle_S();
        int mode = rnd(100);
        if (mode < 45) {
            int outside[MAXN+1], no = 0;
            for (int v = 1; v <= N; v++) if (!bestIn[v]) outside[no++] = v;
            if (no > 0) kick_add(outside[rnd(no)]);
        } else if (mode < 75) {
            int r = 1 + rnd(2);
            while (r-- > 0 && Slen > 0) {
                int idx = rnd(Slen);
                remove_vertex(S[idx]);
            }
        } else {
            int r = 3 + rnd(4);
            while (r-- > 0 && Slen > 0) {
                int idx = rnd(Slen);
                remove_vertex(S[idx]);
            }
        }
        greedy_fill();
        if (Slen > bestLen || (Slen == bestLen && rnd(3) == 0)) save_best();
    }
    for (int i = 0; i < bestLen; i++)
        for (int j = i+1; j < bestLen; j++)
            if (bestS[j] < bestS[i]) { int t = bestS[i]; bestS[i] = bestS[j]; bestS[j] = t; }
    FILE *f = fopen(outpath, "w");
    if (!f) { fprintf(stderr, "cannot write %s\n", outpath); exit(1); }
    for (int i = 0; i < bestLen; i++) fprintf(f, "%d%c", bestS[i], i+1==bestLen?'\n':' ');
    fclose(f);
    printf("SEARCH n=%d size=%d seconds=%.4f iters=%lld seed=%d out=%s\n",
           N, bestLen, elapsed, iters, seed, outpath);
}

static int validate_file(int n, const char *path) {
    (void)n;
    FILE *f = fopen(path, "r");
    if (!f) { fprintf(stderr, "cannot read %s\n", path); return 2; }
    int vals[MAXN+1], m = 0, x;
    while (fscanf(f, "%d", &x) == 1) {
        if (m >= MAXN) return 3;
        vals[m++] = x;
    }
    fclose(f);
    static unsigned char used[MAXSUM];
    memset(used, 0, (size_t)(2*N*N + 3));
    unsigned char seen[MAXN+1];
    memset(seen, 0, (size_t)(N+1));
    for (int i = 0; i < m; i++) {
        if (vals[i] < 1 || vals[i] > N) { printf("INVALID range %d\n", vals[i]); return 1; }
        if (seen[vals[i]]) { printf("INVALID duplicate %d\n", vals[i]); return 1; }
        seen[vals[i]] = 1;
    }
    for (int i = 0; i < m; i++)
        for (int j = i; j < m; j++) {
            int s = (int)(sq[vals[i]] + sq[vals[j]]);
            if (used[s]) { printf("INVALID collision sum=%d\n", s); return 1; }
            used[s] = 1;
        }
    printf("VALID n=%d size=%d sums=%d\n", N, m, m*(m+1)/2);
    return 0;
}

static int exact_best;
static int exact_bestS[MAXN+1];
static void exact_dfs(int v) {
    if (Slen + v <= exact_best) return;
    if (v == 0) {
        if (Slen > exact_best) {
            exact_best = Slen;
            for (int i = 0; i < Slen; i++) exact_bestS[i] = S[i];
        }
        return;
    }
    if (can_add(v)) {
        add_vertex(v);
        exact_dfs(v - 1);
        remove_vertex(v);
    }
    exact_dfs(v - 1);
}

int main(int argc, char **argv) {
    if (argc < 3) {
        fprintf(stderr, "usage: %s validate n witness | search n seconds seed out | exact n [out]\n", argv[0]);
        return 2;
    }
    if (strcmp(argv[1], "validate") == 0) {
        N = atoi(argv[2]);
        for (int i = 1; i <= N; i++) sq[i] = 1LL*i*i;
        return validate_file(N, argv[3]);
    } else if (strcmp(argv[1], "search") == 0) {
        if (argc < 6) return 2;
        N = atoi(argv[2]);
        double seconds = atof(argv[3]);
        int seed = atoi(argv[4]);
        for (int i = 1; i <= N; i++) sq[i] = 1LL*i*i;
        run_search(seconds, seed, argv[5]);
        return 0;
    } else if (strcmp(argv[1], "exact") == 0) {
        N = atoi(argv[2]);
        for (int i = 1; i <= N; i++) sq[i] = 1LL*i*i;
        clear_state();
        greedy_fill();
        int heur_len = Slen;
        int heur_S[MAXN+1];
        for (int i = 0; i < Slen; i++) heur_S[i] = S[i];
        clear_state();
        exact_best = heur_len;
        for (int i = 0; i < heur_len; i++) exact_bestS[i] = heur_S[i];
        exact_dfs(N);
        printf("EXACT n=%d size=%d\n", N, exact_best);
        if (argc >= 4) {
            FILE *f = fopen(argv[3], "w");
            if (f) {
                int tmp[MAXN+1];
                for (int i = 0; i < exact_best; i++) tmp[i] = exact_bestS[i];
                for (int i = 0; i < exact_best; i++)
                    for (int j = i+1; j < exact_best; j++)
                        if (tmp[j] < tmp[i]) { int t = tmp[i]; tmp[i] = tmp[j]; tmp[j] = t; }
                for (int i = 0; i < exact_best; i++) fprintf(f, "%d%c", tmp[i], i+1==exact_best?'\n':' ');
                fclose(f);
            }
        }
        return 0;
    }
    fprintf(stderr, "unknown command\n");
    return 2;
}
