/* erdos850.c -- exact search for collisions of the radical signature
 *
 *     S(n) = (rad(n), rad(n+1), rad(n+2)),   1 <= n <= N-2
 *
 * where rad(k) is the product of the distinct primes dividing k.
 * A collision S(x) = S(y), x != y, is exactly a pair as in Erdos-Woods
 * (problem 850): x,y have the same prime factors, and so do x+1,y+1 and
 * x+2,y+2.
 *
 * Method (exact, no heuristic step in the conclusion):
 *   1. rad(k) for k <= N by a sieve: rad <- 1; for every prime p <= N,
 *      multiply rad by p at every multiple of p.
 *   2. H(n) = 32-bit hash of S(n) for every n (stored, then sorted).
 *   3. Only hash values occurring at least twice can hide a collision,
 *      because equal signatures always have equal hashes.
 *   4. All n whose hash is repeated are collected and grouped.
 *   5. Every pair in a group is compared EXACTLY on the three radicals.
 * Hence the reported collision list is complete for n <= N-2.
 *
 * Build:  gcc -O2 -march=native -o erdos850 erdos850.c
 * Run:    ./erdos850 100000000
 * Test:   ./erdos850 --selftest
 * Check:  ./erdos850 --verify X Y
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>

/* ---------------- hashing ---------------- */
static inline uint64_t mix64(uint64_t x) {
    x += 0x9e3779b97f4a7c15ULL;
    x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ULL;
    x = (x ^ (x >> 27)) * 0x94d049bb133111ebULL;
    return x ^ (x >> 31);
}
typedef uint32_t (*hash_fn)(uint32_t, uint32_t, uint32_t);
static uint32_t hf_good(uint32_t a, uint32_t b, uint32_t c) {
    uint64_t h = mix64(((uint64_t)a << 32) | b);
    return (uint32_t)(mix64(h ^ c) >> 32);
}
static uint32_t hf_weak(uint32_t a, uint32_t b, uint32_t c) {
    return a ^ (b << 1) ^ (c << 2);
}
static uint32_t hf_const(uint32_t a, uint32_t b, uint32_t c) {
    (void)a; (void)b; (void)c; return 0x12345678u;
}

/* ---------------- radical sieve ---------------- */
static uint32_t *sieve_rad(uint32_t N) {
    size_t len = (size_t)N + 1;
    uint32_t *rad = malloc(len * sizeof *rad);
    if (!rad) { fprintf(stderr, "out of memory for rad (N=%u)\n", N); exit(1); }
    rad[0] = 0;
    if (N >= 1) rad[1] = 1;
    for (uint32_t i = 2; i <= N; i++) rad[i] = 1;
    for (uint32_t p = 2; p <= N; p++) {
        if (rad[p] == 1) {              /* p is prime */
            for (uint32_t j = p; j <= N; j += p) rad[j] *= p;
        }
    }
    return rad;
}

/* ---------------- trial-division radical (independent of the sieve) --- */
static uint32_t rad_trial(uint32_t n) {
    uint32_t r = 1, m = n;
    if (m % 2 == 0) { r *= 2; while (m % 2 == 0) m /= 2; }
    for (uint32_t p = 3; (uint64_t)p * p <= m; p += 2) {
        if (m % p == 0) { r *= p; while (m % p == 0) m /= p; }
    }
    if (m > 1) r *= m;
    return r;
}

/* ---------------- radix sort (LSD, 16-bit digits) ---------------- */
static void radix_sort_u32(uint32_t *a, uint32_t *tmp, size_t n) {
    static size_t cnt[65536];
    for (int pass = 0; pass < 2; pass++) {
        int shift = pass * 16;
        memset(cnt, 0, sizeof cnt);
        for (size_t i = 0; i < n; i++) cnt[(a[i] >> shift) & 0xFFFFu]++;
        size_t sum = 0;
        for (size_t k = 0; k < 65536; k++) { size_t c = cnt[k]; cnt[k] = sum; sum += c; }
        for (size_t i = 0; i < n; i++) {
            uint32_t v = a[i];
            tmp[cnt[(v >> shift) & 0xFFFFu]++] = v;
        }
        memcpy(a, tmp, n * sizeof *a);
    }
}

/* ---------------- search pipeline ---------------- */
typedef struct { uint32_t h, n; } hn_t;
static int cmp_hn(const void *pa, const void *pb) {
    const hn_t *a = pa, *b = pb;
    if (a->h != b->h) return a->h < b->h ? -1 : 1;
    return a->n < b->n ? -1 : (a->n > b->n ? 1 : 0);
}

typedef struct {
    uint64_t signatures;    /* N-2 */
    uint64_t distinct_hash; /* distinct hash values */
    uint64_t dup_hash_vals; /* hash values with multiplicity >= 2 */
    uint64_t dup_n;         /* n whose hash value is repeated */
    uint64_t exact_pairs;   /* true collisions (x<y) */
} stats_t;

/* Exact collision search.  Writes pairs while the count is < cap.
   st (optional) receives the counters.  Returns the exact pair count. */
static uint64_t search_pipeline(uint32_t **radp, uint32_t N, hash_fn hf,
                                uint32_t *ox, uint32_t *oy, size_t cap,
                                stats_t *st, int lean)
{
    uint32_t *rad = *radp;
    stats_t s = {0,0,0,0,0};
    size_t n = (N >= 3) ? (size_t)(N - 2) : 0;
    s.signatures = n;
    uint32_t *H = malloc((n ? n : 1) * sizeof *H);
    if (!H) { fprintf(stderr, "oom H\n"); exit(1); }
    for (size_t i = 0; i < n; i++) {
        uint32_t x = (uint32_t)(i + 1);
        H[i] = hf(rad[x], rad[x+1], rad[x+2]);
    }
    if (lean) { free(rad); rad = NULL; *radp = NULL; }
    uint32_t *tmp = malloc((n ? n : 1) * sizeof *tmp);
    if (!tmp) { fprintf(stderr, "oom tmp\n"); exit(1); }
    radix_sort_u32(H, tmp, n);
    free(tmp);

    for (size_t i = 0; i < n; ) {
        size_t j = i + 1;
        while (j < n && H[j] == H[i]) j++;
        s.distinct_hash++;
        if (j - i >= 2) { s.dup_hash_vals++; s.dup_n += (uint64_t)(j - i); }
        i = j;
    }

    uint32_t *cand = NULL;
    size_t ncand = 0;
    if (s.dup_hash_vals) {
        cand = malloc((size_t)s.dup_hash_vals * sizeof *cand);
        if (!cand) { fprintf(stderr, "oom cand\n"); exit(1); }
        for (size_t i = 0; i < n; ) {
            size_t j = i + 1;
            while (j < n && H[j] == H[i]) j++;
            if (j - i >= 2) cand[ncand++] = H[i];
            i = j;
        }
    }
    free(H);

    if (lean) { rad = sieve_rad(N); *radp = rad; }
    hn_t *V = NULL;
    size_t nv = 0;
    if (ncand) {
        V = malloc((size_t)s.dup_n * sizeof *V);
        if (!V) { fprintf(stderr, "oom V\n"); exit(1); }
        for (size_t i = 0; i < n; i++) {
            uint32_t x = (uint32_t)(i + 1);
            uint32_t h = hf(rad[x], rad[x+1], rad[x+2]);
            size_t lo = 0, hi = ncand;
            while (lo < hi) {
                size_t mid = lo + (hi - lo) / 2;
                if (cand[mid] < h) lo = mid + 1; else hi = mid;
            }
            if (lo < ncand && cand[lo] == h) { V[nv].h = h; V[nv].n = x; nv++; }
        }
    }
    free(cand);
    if (nv != s.dup_n) {
        fprintf(stderr, "internal error: nv=%zu dup_n=%llu\n", nv, (unsigned long long)s.dup_n);
        exit(1);
    }
    if (nv > 1) qsort(V, nv, sizeof *V, cmp_hn);

    for (size_t i = 0; i < nv; ) {
        size_t j = i + 1;
        while (j < nv && V[j].h == V[i].h) j++;
        for (size_t u = i; u < j; u++) {
            for (size_t v = u + 1; v < j; v++) {
                uint32_t x = V[u].n, y = V[v].n;
                if (rad[x] == rad[y] && rad[x+1] == rad[y+1] && rad[x+2] == rad[y+2]) {
                    if (s.exact_pairs < cap) { ox[s.exact_pairs] = x; oy[s.exact_pairs] = y; }
                    s.exact_pairs++;
                }
            }
        }
        i = j;
    }
    free(V);
    if (st) *st = s;
    return s.exact_pairs;
}

/* ---------------- brute force over an in-memory rad array ------------ */
static uint64_t brute_collisions(const uint32_t *rad, uint32_t N,
                                 uint32_t *ox, uint32_t *oy, size_t cap)
{
    uint64_t c = 0;
    for (uint32_t x = 1; x + 2 <= N; x++)
        for (uint32_t y = x + 1; y + 2 <= N; y++)
            if (rad[x] == rad[y] && rad[x+1] == rad[y+1] && rad[x+2] == rad[y+2]) {
                if (c < cap) { ox[c] = x; oy[c] = y; }
                c++;
            }
    return c;
}

/* ---------------- pair-set comparison ---------------- */
static int cmp_u64(const void *pa, const void *pb) {
    uint64_t a = *(const uint64_t *)pa, b = *(const uint64_t *)pb;
    return a < b ? -1 : (a > b ? 1 : 0);
}
static int same_pairs(const uint32_t *ax, const uint32_t *ay, uint64_t na,
                      const uint32_t *bx, const uint32_t *by, uint64_t nb)
{
    if (na != nb) return 0;
    uint64_t *ka = malloc((na ? na : 1) * 8);
    uint64_t *kb = malloc((nb ? nb : 1) * 8);
    for (uint64_t i = 0; i < na; i++) ka[i] = ((uint64_t)ax[i] << 32) | ay[i];
    for (uint64_t i = 0; i < nb; i++) kb[i] = ((uint64_t)bx[i] << 32) | by[i];
    qsort(ka, na, 8, cmp_u64);
    qsort(kb, nb, 8, cmp_u64);
    int r = (memcmp(ka, kb, na * 8) == 0);
    free(ka); free(kb);
    return r;
}

/* ---------------- --verify X Y ---------------- */
static int verify_pair(uint32_t x, uint32_t y) {
    printf("pair x=%u y=%u\n", x, y);
    int ok = (x != y);
    for (int k = 0; k < 3; k++) {
        uint32_t a = x + k, b = y + k;
        uint32_t ra = rad_trial(a), rb = rad_trial(b);
        printf("  offset %d: %u rad=%u   %u rad=%u   %s\n",
               k, a, ra, b, rb, ra == rb ? "same" : "DIFFERENT");
        if (ra != rb) ok = 0;
    }
    printf(ok ? "VERIFIED: identical radical triples\n" : "NOT a collision\n");
    return ok ? 0 : 1;
}

/* ---------------- --selftest ---------------- */
static int selftest(void) {
    const uint32_t M = 4096;
    uint32_t *rad = sieve_rad(M);
    int ok = 1;

    for (uint32_t i = 1; i <= M; i++) {
        uint32_t t = rad_trial(i);
        if (rad[i] != t) { printf("FAIL sieve rad(%u)=%u trial=%u\n", i, rad[i], t); ok = 0; }
    }
    printf("selftest: sieve vs trial division up to %u: %s\n", M, ok ? "OK" : "FAIL");

    size_t cap = 1u << 20;
    uint32_t *bx = malloc(cap*4), *by = malloc(cap*4);
    uint32_t *px = malloc(cap*4), *py = malloc(cap*4);
    uint64_t nb = brute_collisions(rad, M, bx, by, cap);
    hash_fn hfs[3] = { hf_good, hf_weak, hf_const };
    const char *names[3] = { "good", "weak", "constant" };
    for (int k = 0; k < 3; k++) {
        stats_t st;
        uint64_t np = search_pipeline(&rad, M, hfs[k], px, py, cap, &st, 0);
        int same = same_pairs(bx, by, nb, px, py, np);
        printf("selftest: hash=%-8s brute=%llu pipeline=%llu dup_hash_vals=%llu: %s\n",
               names[k], (unsigned long long)nb, (unsigned long long)np,
               (unsigned long long)st.dup_hash_vals, same ? "OK" : "FAIL");
        if (!same) ok = 0;
    }

    /* hand-built signatures: force two identical triples */
    uint32_t *rad2 = malloc((M + 1) * 4);
    memcpy(rad2, rad, (M + 1) * 4);
    rad2[1000] = 7; rad2[1001] = 11; rad2[1002] = 13;
    rad2[3000] = 7; rad2[3001] = 11; rad2[3002] = 13;
    uint64_t nb2 = brute_collisions(rad2, M, bx, by, cap);
    stats_t st2;
    uint64_t np2 = search_pipeline(&rad2, M, hf_good, px, py, cap, &st2, 0);
    int same2 = same_pairs(bx, by, nb2, px, py, np2);
    int found = 0;
    for (uint64_t i = 0; i < np2 && i < cap; i++)
        if (px[i] == 1000 && py[i] == 3000) found = 1;
    printf("selftest: injected (1000,3000): brute=%llu pipeline=%llu found=%d: %s\n",
           (unsigned long long)nb2, (unsigned long long)np2, found,
           (same2 && found) ? "OK" : "FAIL");
    if (!(same2 && found)) ok = 0;

    printf("SELFTEST %s\n", ok ? "PASSED" : "FAILED");
    return ok ? 0 : 1;
}

/* ---------------- main ---------------- */
int main(int argc, char **argv) {
    if (argc == 2 && strcmp(argv[1], "--selftest") == 0) return selftest();
    if (argc == 4 && strcmp(argv[1], "--verify") == 0)
        return verify_pair((uint32_t)strtoul(argv[2], 0, 10),
                           (uint32_t)strtoul(argv[3], 0, 10));
    if (argc != 2) {
        fprintf(stderr, "usage: %s N | --selftest | --verify X Y\n", argv[0]);
        return 2;
    }
    uint32_t N = (uint32_t)strtoul(argv[1], 0, 10);
    if (N < 5) { fprintf(stderr, "N too small\n"); return 2; }

    clock_t t0 = clock();
    uint32_t *rad = sieve_rad(N);
    clock_t t1 = clock();

    /* adversarial deterministic spot-check of the big sieve */
    uint64_t seed = 0x243F6A8885A308D3ULL;
    int bad = 0;
    for (int t = 0; t < 1000; t++) {
        seed = seed * 6364136223846793005ULL + 1442695040888963407ULL;
        uint32_t i = (uint32_t)(seed % N) + 1;
        if (rad[i] != rad_trial(i)) {
            printf("SIEVE MISMATCH at %u: %u vs %u\n", i, rad[i], rad_trial(i));
            bad++;
        }
    }
    printf("N=%u\n", N);
    printf("sieve_spotcheck_mismatches=%d/1000\n", bad);

    size_t cap = 1u << 20;
    uint32_t *ox = malloc(cap*4), *oy = malloc(cap*4);
    stats_t st;
    uint64_t ncol = search_pipeline(&rad, N, hf_good, ox, oy, cap, &st, 1);
    clock_t t2 = clock();

    printf("signatures=%llu distinct_hash=%llu duplicated_hash_values=%llu n_in_duplicated_hash_classes=%llu\n",
           (unsigned long long)st.signatures, (unsigned long long)st.distinct_hash,
           (unsigned long long)st.dup_hash_vals, (unsigned long long)st.dup_n);
    printf("exact_collisions=%llu\n", (unsigned long long)ncol);
    for (uint64_t i = 0; i < ncol && i < cap; i++)
        printf("COLLISION x=%u y=%u\n", ox[i], oy[i]);
    if (ncol > cap) printf("warning: collision list truncated to %zu\n", cap);
    printf("elapsed_sieve=%.2fs elapsed_search=%.2fs\n",
           (double)(t1-t0)/CLOCKS_PER_SEC, (double)(t2-t1)/CLOCKS_PER_SEC);
    free(rad); free(ox); free(oy);
    return 0;
}
