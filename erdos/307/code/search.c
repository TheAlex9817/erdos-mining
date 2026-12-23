/*
 * search.c -- exact bounded search for Erdos #307.
 *
 * Problem: are there finite sets of primes P, Q with
 *     ( sum_{p in P} 1/p ) ( sum_{q in Q} 1/q ) = 1 ?
 *
 * Structural reduction used here (proved in README.md):
 * if P, Q is a solution, then P and Q are disjoint and
 *     prod Q = e_{|P|-1}(P) = prod P * sum_{p in P} 1/p ,
 *     prod P = e_{|Q|-1}(Q) = prod Q * sum_{q in Q} 1/q .
 * So enumerate P with prod P <= D, compute E = e_{|P|-1}(P); if E is
 * squarefree with prime set Q (disjoint from P), check e_{|Q|-1}(Q) == prod P.
 * For a solution one of the two products is the smaller one and that side
 * satisfies E > prod P, so checking only nodes with E > d is complete for
 * solutions with min(prod P, prod Q) <= D.
 *
 * All arithmetic is exact 64-bit integer arithmetic (E <= D*2.2 for D<=1e10,
 * so no overflow).
 *
 * usage: ./search D shard nshards
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>

#define MAXSET 32

static uint64_t D;
static int shard, nshards;
static int *primes;
static long nprimes;

static uint64_t stat_nodes, stat_checked, stat_squarefree, stat_disjoint_fail;
static uint64_t stat_solutions;
static int stat_max_union;
static double best_gap = 1e300;
static uint64_t best_F, best_d, best_E;
static int best_np, best_mq, bestP[MAXSET], bestQ[MAXSET];

static void record(uint64_t F, uint64_t d, uint64_t E, int np, const int *P,
                   int m, const int *Q) {
    double gap = fabs(log((double)F / (double)d));
    if (gap < best_gap) {
        best_gap = gap; best_F = F; best_d = d; best_E = E;
        best_np = np; best_mq = m;
        memcpy(bestP, P, sizeof(int) * np);
        memcpy(bestQ, Q, sizeof(int) * m);
    }
}

static void check(int np, uint64_t d, uint64_t E, const int *P) {
    stat_checked++;
    uint64_t rem = E;
    int Q[MAXSET], m = 0;
    for (long i = 0; i < nprimes && (uint64_t)primes[i] * (uint64_t)primes[i] <= rem; i++) {
        if (rem % (uint64_t)primes[i] == 0) {
            uint64_t p = (uint64_t)primes[i];
            rem /= p;
            if (rem % p == 0) return; /* p^2 | E: not squarefree */
            Q[m++] = (int)p;
        }
    }
    if (rem > 1) Q[m++] = (int)rem; /* rem prime */
    stat_squarefree++;
    if (np + m > stat_max_union) stat_max_union = np + m;
    for (int i = 0; i < m; i++)
        for (int j = 0; j < np; j++)
            if (Q[i] == P[j]) { stat_disjoint_fail++; return; }
    unsigned __int128 F = 0;
    for (int i = 0; i < m; i++) F += (unsigned __int128)E / (uint64_t)Q[i];
    if ((uint64_t)F == d) {
        stat_solutions++;
        printf("SOLUTION d=%llu E=%llu P=", (unsigned long long)d, (unsigned long long)E);
        for (int i = 0; i < np; i++) printf("%d,", P[i]);
        printf(" Q=");
        for (int i = 0; i < m; i++) printf("%d,", Q[i]);
        printf("\n"); fflush(stdout);
    } else {
        record((uint64_t)F, d, E, np, P, m, Q);
    }
}

static int P[MAXSET];

static void rec(int start, int np, uint64_t d, uint64_t E, int decided) {
    stat_nodes++;
    if (E > d && (decided || shard == 0)) check(np, d, E, P);
    for (long i = start; i < nprimes; i++) {
        uint64_t p = (uint64_t)primes[i];
        if (d > D / p) break; /* increasing primes: no larger p fits either */
        int nd = decided;
        if (!decided && p >= 7) {
            if ((int)(i % nshards) != shard) continue;
            nd = 1;
        }
        P[np] = (int)p;
        rec((int)i + 1, np + 1, d * p, d + p * E, nd);
    }
}

int main(int argc, char **argv) {
    if (argc != 4) { fprintf(stderr, "usage: %s D shard nshards\n", argv[0]); return 2; }
    D = strtoull(argv[1], 0, 10);
    shard = atoi(argv[2]); nshards = atoi(argv[3]);
    uint64_t L = D / 2; /* any prime in a >=2-element set with product <= D is <= D/2 */
    if (L < 2) L = 2;
    uint8_t *comp = calloc((L >> 3) + 1, 1);
    if (!comp) { fprintf(stderr, "alloc fail\n"); return 1; }
    for (uint64_t i = 2; i * i <= L; i++)
        if (!(comp[i >> 3] & (1 << (i & 7))))
            for (uint64_t j = i * i; j <= L; j += i) comp[j >> 3] |= (uint8_t)(1 << (j & 7));
    long cnt = 0;
    for (uint64_t i = 2; i <= L; i++) if (!(comp[i >> 3] & (1 << (i & 7)))) cnt++;
    primes = malloc(sizeof(int) * (size_t)cnt);
    if (!primes) { fprintf(stderr, "alloc fail primes\n"); return 1; }
    nprimes = 0;
    for (uint64_t i = 2; i <= L; i++)
        if (!(comp[i >> 3] & (1 << (i & 7)))) primes[nprimes++] = (int)i;
    free(comp);

    rec(0, 0, 1, 0, 0);

    printf("# shard %d/%d D=%llu primes<=%llu: %ld\n", shard, nshards,
           (unsigned long long)D, (unsigned long long)L, nprimes);
    printf("# max |P|+omega(E) over squarefree E = %d\n", stat_max_union);
    printf("# nodes=%llu checked(E>d)=%llu squarefreeE=%llu disjoint_fail=%llu solutions=%llu\n",
           (unsigned long long)stat_nodes, (unsigned long long)stat_checked,
           (unsigned long long)stat_squarefree, (unsigned long long)stat_disjoint_fail,
           (unsigned long long)stat_solutions);
    if (best_gap < 1e299) {
        printf("# best near miss: |log(F/d)|=%.6e  d=%llu E=%llu F=%llu  P=",
               best_gap, (unsigned long long)best_d, (unsigned long long)best_E,
               (unsigned long long)best_F);
        for (int i = 0; i < best_np; i++) printf("%d,", bestP[i]);
        printf(" Q=");
        for (int i = 0; i < best_mq; i++) printf("%d,", bestQ[i]);
        printf("\n");
    }
    return 0;
}
