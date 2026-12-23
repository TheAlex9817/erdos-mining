/* search672.c -- exact exhaustive search for Erdos problem #672.
 *
 * Problem: can the product of the k >= 4 positive terms of an arithmetic
 * progression n, n+d, ..., n+(k-1)d with gcd(n,d) = 1 be a perfect power?
 *
 * This program decides, for every (k,n,d) in a box
 *     KMIN <= k <= KMAX, 1 <= n <= N, 1 <= d <= D, gcd(n,d) = 1,
 * whether P = prod_{i=0}^{k-1} (n+i*d) is a perfect power, with no
 * heuristics and no randomness.
 *
 * Exact criterion. Factor every term (smallest-prime-factor sieve) and let
 * e_p = sum_i v_p(n+i*d). Then P = prod p^{e_p} and
 *     P is a perfect power  <=>  g := gcd_p(e_p) >= 2,   P >= 2.
 * (If g >= 2 then P = (prod p^{e_p/g})^g; if P = b^m then m | e_p for all p.)
 *
 * Exact pruning lemma (proved in README.md). If gcd(n,d) = 1 then
 * gcd(n+i*d, n+j*d) divides |i-j|. Hence a prime p > k-1 divides at most one
 * term, so its exponent in P is its exponent in that term. A perfect power
 * needs every exponent != 1, therefore an AP can only work if every term t
 * has no prime p > k-1 with v_p(t) = 1. Define
 *     Q(t) = max{ p prime : v_p(t) = 1 }   (Q(1) = 0).
 * Necessary condition for length k: max_i Q(n+i*d) <= k-1.
 * This is only used to prune; every survivor is decided by the exact check.
 *
 * Usage:
 *   search672 box N D KMIN KMAX OUTDIR [DUMPFILE]
 *       -- exhaustive run, writes OUTDIR files; if DUMPFILE is given, every
 *          exactly decided AP is written there as "X k=<k> n=<n> d=<d> g=<g>"
 *          (the dump is for independent re-verification; the box verdict does
 *          not depend on it)
 *   search672 selftest                  -- fixed control tuples
 *
 * Output files in OUTDIR:
 *   params.txt    run parameters
 *   counts_d.txt  "D d=<d> phi=<phi> cnt=<# n<=N coprime to d>"
 *   summary_k.txt "K k=<k> checked=<cnt> hits=<h> exact_checks=<c>"
 *   hits.txt      "H k=<k> n=<n> d=<d> g=<g>" sorted by (k,d,n)
 */

#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <inttypes.h>

#ifdef _OPENMP
#include <omp.h>
#endif

static uint32_t maxT = 0;
static uint32_t *spf = NULL;      /* smallest prime factor        */
static uint32_t *Qv = NULL;       /* Q(t) = max p with v_p(t) = 1  */

#define HSIZE 8192u               /* open-addressing table size   */

typedef struct { uint32_t p, e; } Slot;

static void die(const char *msg) {
    fprintf(stderr, "search672: %s\n", msg);
    exit(1);
}

static uint32_t gcd_u32(uint32_t a, uint32_t b) {
    while (b) { uint32_t t = a % b; a = b; b = t; }
    return a;
}

static void alloc_tables(uint32_t limit) {
    maxT = limit;
    spf = calloc((size_t)limit + 1, sizeof(uint32_t));
    Qv = calloc((size_t)limit + 1, sizeof(uint32_t));
    if (!spf || !Qv) die("out of memory");
}

static void sieve_spf(void) {
    for (uint32_t i = 2; i <= maxT; i++) {
        if (spf[i] == 0) {
            spf[i] = i;
            if ((uint64_t)i * i <= maxT)
                for (uint64_t j = (uint64_t)i * i; j <= maxT; j += i)
                    if (spf[j] == 0) spf[j] = i;
        }
    }
}

static void compute_Q(void) {
    Qv[0] = 0;
    if (maxT >= 1) Qv[1] = 0;
    for (uint32_t t = 2; t <= maxT; t++) {
        uint32_t x = t, q = 0;
        while (x > 1) {
            uint32_t p = spf[x], e = 0;
            do { x /= p; e++; } while (x > 1 && spf[x] == p);
            if (e == 1 && p > q) q = p;
        }
        Qv[t] = q;
    }
}

/* gcd of all prime exponents of prod_{i<k}(n+i*d).
 * tab must be all-zero on entry and is left all-zero on exit. */
static uint32_t exact_gcd(uint32_t n, uint32_t d, int k,
                          Slot *tab, uint32_t *touched, int *ntouch) {
    for (int i = 0; i < k; i++) {
        uint32_t t = n + (uint32_t)i * d;
        uint32_t x = t;
        while (x > 1) {
            uint32_t p = spf[x], e = 0;
            do { x /= p; e++; } while (x > 1 && spf[x] == p);
            uint32_t idx = (p * 2654435761u) & (HSIZE - 1);
            while (tab[idx].p != 0 && tab[idx].p != p)
                idx = (idx + 1) & (HSIZE - 1);
            if (tab[idx].p == 0) {
                if (*ntouch >= HSIZE - 1) die("hash table overflow");
                tab[idx].p = p;
                touched[(*ntouch)++] = idx;
            }
            tab[idx].e += e;
        }
    }
    uint32_t g = 0;
    for (int i = 0; i < *ntouch; i++) {
        uint32_t e = tab[touched[i]].e;
        g = (g == 0) ? e : gcd_u32(g, e);
        if (g == 1) break;
    }
    for (int i = 0; i < *ntouch; i++) {
        tab[touched[i]].p = 0;
        tab[touched[i]].e = 0;
    }
    *ntouch = 0;
    return g;
}

/* Euler phi and Moebius up to D */
static void phi_mu(uint32_t D, uint32_t *phi, int8_t *mu) {
    for (uint32_t i = 0; i <= D; i++) { phi[i] = i; mu[i] = 1; }
    uint8_t *is_comp = calloc((size_t)D + 1, 1);
    if (!is_comp) die("out of memory (phi_mu)");
    for (uint32_t p = 2; p <= D; p++) {
        if (is_comp[p]) continue;
        for (uint32_t j = p; j <= D; j += p) {
            phi[j] -= phi[j] / p;
            if (j % ((uint64_t)p * p) == 0) mu[j] = 0;
            else mu[j] = (int8_t)-mu[j];
            if (j > p) is_comp[j] = 1;
        }
    }
    mu[1] = 1;
    free(is_comp);
}

typedef struct { int k; uint32_t n, d; uint32_t g; } Hit;
static Hit *hits = NULL;
static size_t nhits = 0, caphits = 0;

static void add_hit(int k, uint32_t n, uint32_t d, uint32_t g) {
    if (nhits == caphits) {
        caphits = caphits ? caphits * 2 : 1024;
        Hit *nh = realloc(hits, caphits * sizeof(Hit));
        if (!nh) die("out of memory (hits)");
        hits = nh;
    }
    hits[nhits++] = (Hit){k, n, d, g};
}

static int hit_cmp(const void *va, const void *vb) {
    const Hit *a = va, *b = vb;
    if (a->k != b->k) return a->k < b->k ? -1 : 1;
    if (a->d != b->d) return a->d < b->d ? -1 : 1;
    if (a->n != b->n) return a->n < b->n ? -1 : 1;
    return 0;
}

static int selftest(void) {
    alloc_tables(4096);
    sieve_spf();
    compute_Q();
    Slot *tab = calloc(HSIZE, sizeof(Slot));
    uint32_t *touched = malloc(HSIZE * sizeof(uint32_t));
    int ntouch = 0;
    if (!tab || !touched) die("out of memory (selftest)");
    struct { uint32_t n, d; int k; uint32_t want; } cases[] = {
        {1, 3, 2, 2},      /* 1*4 = 2^2                     */
        {1, 8, 2, 2},      /* 1*9 = 3^2                     */
        {1, 24, 3, 2},     /* 1*25*49 = 35^2                */
        {1, 840, 3, 2},    /* 1*841*1681 = 1189^2           */
        {105, 210, 4, 5},  /* 105*315*525*735 = 105^5       */
        {120, 120, 5, 6},  /* 120*240*360*480*600 = 120^6   */
        {1, 1, 2, 1},      /* 1*2                           */
        {1, 1, 4, 1},      /* 1*2*3*4 = 24                  */
        {2, 1, 5, 1},      /* 2*3*4*5*6 = 720               */
        {2, 2, 4, 1},      /* 2*4*6*8 = 384                 */
        {1, 1, 100, 1},    /* 100! is not a perfect power   */
    };
    int fails = 0;
    for (size_t i = 0; i < sizeof cases / sizeof cases[0]; i++) {
        uint32_t g = exact_gcd(cases[i].n, cases[i].d, cases[i].k,
                               tab, touched, &ntouch);
        int ok = (g == cases[i].want);
        printf("%s control n=%u d=%u k=%d g=%u (want %u)\n",
               ok ? "PASS" : "FAIL", cases[i].n, cases[i].d, cases[i].k, g,
               cases[i].want);
        if (!ok) fails++;
    }
    struct { uint32_t t, want; } qs[] = {{4,0},{12,3},{18,2},{1,0},{8,0},{30,5},{72,0}};
    for (size_t i = 0; i < sizeof qs / sizeof qs[0]; i++) {
        int ok = Qv[qs[i].t] == qs[i].want;
        printf("%s Q(%u)=%u (want %u)\n", ok ? "PASS" : "FAIL",
               qs[i].t, Qv[qs[i].t], qs[i].want);
        if (!ok) fails++;
    }
    free(tab); free(touched);
    printf(fails ? "SELFTEST FAIL: %d\n" : "SELFTEST PASS\n", fails);
    return fails ? 1 : 0;
}

static void run_box(uint32_t N, uint32_t D, int KMIN, int KMAX, const char *outdir,
                    const char *dumpfile) {
    if (KMIN < 2 || KMAX < KMIN) die("need 2 <= KMIN <= KMAX");
    uint64_t mt = (uint64_t)N + (uint64_t)(KMAX - 1) * D;
    if (mt > 0xFFFFFFFEull) die("range too large for 32-bit terms");
    alloc_tables((uint32_t)mt);
    sieve_spf();
    compute_Q();

    /* candidate first terms: Q(n) <= KMAX-1 (necessary for some k <= KMAX) */
    uint32_t *cand = malloc(((size_t)N + 1) * sizeof(uint32_t));
    if (!cand) die("out of memory (cand)");
    size_t ncand = 0;
    for (uint32_t n = 1; n <= N; n++)
        if (Qv[n] <= (uint32_t)(KMAX - 1)) cand[ncand++] = n;

    uint64_t *hitcount = calloc((size_t)KMAX + 1, sizeof(uint64_t));
    uint64_t *checks   = calloc((size_t)KMAX + 1, sizeof(uint64_t));
    if (!hitcount || !checks) die("out of memory (counters)");
    FILE *dump = NULL;
    if (dumpfile) {
        dump = fopen(dumpfile, "w");
        if (!dump) die("cannot write dump file");
    }

    double t0 = 0;
#ifdef _OPENMP
    t0 = omp_get_wtime();
#endif
#pragma omp parallel
    {
        Slot *tab = calloc(HSIZE, sizeof(Slot));
        uint32_t *touched = malloc(HSIZE * sizeof(uint32_t));
        int ntouch = 0;
        uint64_t *lchecks = calloc((size_t)KMAX + 1, sizeof(uint64_t));
        if (!tab || !touched || !lchecks) die("out of memory (thread)");

#pragma omp for schedule(dynamic, 16)
        for (uint32_t d = 1; d <= D; d++) {
            for (size_t ci = 0; ci < ncand; ci++) {
                uint32_t n = cand[ci];
                if (gcd_u32(n, d) != 1) continue;
                uint32_t maxQ = Qv[n];
                for (int L = 2; L <= KMAX; L++) {
                    uint32_t q = Qv[n + (uint32_t)(L - 1) * d];
                    if (q > maxQ) maxQ = q;
                    if (maxQ > (uint32_t)(KMAX - 1)) break;
                    if (maxQ <= (uint32_t)(L - 1)) {
                        uint32_t g = exact_gcd(n, d, L, tab, touched, &ntouch);
                        lchecks[L]++;
#pragma omp critical
                        {
                            if (g >= 2) { hitcount[L]++; add_hit(L, n, d, g); }
                            if (dump) fprintf(dump, "X k=%d n=%" PRIu32
                                             " d=%" PRIu32 " g=%" PRIu32 "\n",
                                             L, n, d, g);
                        }
                    }
                }
            }
        }
#pragma omp critical
        for (int k = 0; k <= KMAX; k++) checks[k] += lchecks[k];
        free(tab); free(touched); free(lchecks);
    }
    if (dump) fclose(dump);
#ifdef _OPENMP
    double t1 = omp_get_wtime();
    fprintf(stderr, "wall=%.3fs threads=%d\n", t1 - t0, omp_get_max_threads());
#endif

    /* exact count of primitive pairs: cnt(N,d) = sum_{e|d} mu(e) floor(N/e) */
    uint32_t *phi = malloc(((size_t)D + 1) * sizeof(uint32_t));
    int8_t *mu = malloc((size_t)D + 1);
    uint64_t *cnt = calloc((size_t)D + 1, sizeof(uint64_t));
    if (!phi || !mu || !cnt) die("out of memory (counts)");
    phi_mu(D, phi, mu);
    for (uint32_t e = 1; e <= D; e++) {
        if (!mu[e]) continue;
        for (uint32_t dd = e; dd <= D; dd += e)
            cnt[dd] += (uint64_t)(int64_t)mu[e] * (N / e);
    }
    uint64_t total_pairs = 0;
    for (uint32_t dd = 1; dd <= D; dd++) total_pairs += cnt[dd];

    qsort(hits, nhits, sizeof(Hit), hit_cmp);

    char path[4096];
    FILE *f;

    snprintf(path, sizeof path, "%s/params.txt", outdir);
    f = fopen(path, "w"); if (!f) die("cannot write params.txt");
    fprintf(f, "# Erdos 672 exhaustive box\n");
    fprintf(f, "N=%" PRIu32 "\nD=%" PRIu32 "\nKMIN=%d\nKMAX=%d\nmaxT=%" PRIu32 "\n",
            N, D, KMIN, KMAX, maxT);
    fprintf(f, "candidate_first_terms=%zu\n", ncand);
    fprintf(f, "primitive_pairs=%" PRIu64 "\n", total_pairs);
    fprintf(f, "hits_total=%zu\n", nhits);
    fclose(f);

    snprintf(path, sizeof path, "%s/counts_d.txt", outdir);
    f = fopen(path, "w"); if (!f) die("cannot write counts_d.txt");
    fprintf(f, "# d phi(d) cnt(N,d)=#{1<=n<=N: gcd(n,d)=1}\n");
    for (uint32_t dd = 1; dd <= D; dd++)
        fprintf(f, "D d=%" PRIu32 " phi=%" PRIu32 " cnt=%" PRIu64 "\n",
                dd, phi[dd], cnt[dd]);
    fclose(f);

    snprintf(path, sizeof path, "%s/summary_k.txt", outdir);
    f = fopen(path, "w"); if (!f) die("cannot write summary_k.txt");
    fprintf(f, "# k checked(=sum_d cnt(N,d)) hits exact_checks\n");
    for (int k = KMIN; k <= KMAX; k++)
        fprintf(f, "K k=%d checked=%" PRIu64 " hits=%" PRIu64
                   " exact_checks=%" PRIu64 "\n",
                k, total_pairs, hitcount[k], checks[k]);
    fclose(f);

    snprintf(path, sizeof path, "%s/hits.txt", outdir);
    f = fopen(path, "w"); if (!f) die("cannot write hits.txt");
    fprintf(f, "# H k n d g : product of n,n+d,...,n+(k-1)d has exponent gcd g >= 2\n");
    for (size_t i = 0; i < nhits; i++)
        fprintf(f, "H k=%d n=%" PRIu32 " d=%" PRIu32 " g=%" PRIu32 "\n",
                hits[i].k, hits[i].n, hits[i].d, hits[i].g);
    fclose(f);

    printf("box N=%" PRIu32 " D=%" PRIu32 " k=%d..%d maxT=%" PRIu32
           " primitive_pairs=%" PRIu64 "\n",
           N, D, KMIN, KMAX, maxT, total_pairs);
    for (int k = KMIN; k <= KMAX; k++)
        if (hitcount[k]) printf("k=%d hits=%" PRIu64 "\n", k, hitcount[k]);
    printf("hits_total=%zu\n", nhits);
    free(cand); free(hitcount); free(checks); free(phi); free(mu); free(cnt);
}

int main(int argc, char **argv) {
    if (argc >= 2 && strcmp(argv[1], "selftest") == 0) return selftest();
    if ((argc == 7 || argc == 8) && strcmp(argv[1], "box") == 0) {
        uint32_t N = (uint32_t)strtoul(argv[2], NULL, 10);
        uint32_t D = (uint32_t)strtoul(argv[3], NULL, 10);
        int KMIN = atoi(argv[4]);
        int KMAX = atoi(argv[5]);
        run_box(N, D, KMIN, KMAX, argv[6], argc == 8 ? argv[7] : NULL);
        return 0;
    }
    fprintf(stderr,
            "usage: %s box N D KMIN KMAX OUTDIR [DUMPFILE]\n"
            "       %s selftest\n", argv[0], argv[0]);
    return 64;
}
