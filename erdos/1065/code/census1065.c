// Exact counts A1(x), A2(x) for Erdos problem #1065.
//
// A1 = primes p <= x with p = 2^k q + 1, q prime, k >= 0.
// A2 = primes p <= x with p = 2^k 3^l q + 1, q prime, k,l >= 0.
// Each p is counted once, however many (k,l,q) representations it has.
//
// Canonical classification (equivalent to the definitions; proof in README):
//   p - 1 = 2^u m, m odd:        p in A1 iff m == 1 or m is prime.
//   p - 1 = 2^u 3^v r, gcd(r,6)=1: p in A2 iff r == 1 or r is prime.
// A1 is a subset of A2, so for each prime p we test exactly the {2,3}-free
// core r of p-1; A1 additionally requires no factor 3 in m.
//
// Implementation: segmented sieve over odd p, parallel over blocks of odd
// indices; deterministic 64-bit Miller-Rabin for cores (thresholds below);
// block counts stored and prefix-summed to checkpoint boundaries.
//
// Build:
//   gcc -O3 -march=native -funroll-loops -pthread -o census1065 census1065.c
// Usage:
//   ./census1065 N threads max_odd_block [checkpoint ...]
// (if no checkpoints are given, powers of ten up to N plus N are printed).
//
// Deterministic MR bases used (all proven deterministic in these ranges):
//   n < 4,759,123,141          bases 2, 7, 61
//   n < 1,122,004,669,633      bases 2, 13, 23, 1662803
//   n < 2,152,302,898,747      bases 2, 3, 5, 7, 11
//   n < 3,474,749,660,383      bases 2, 3, 5, 7, 11, 13
//   n < 341,550,071,728,321    bases 2, 3, 5, 7, 11, 13, 17
// The program aborts for n >= 341,550,071,728,321 rather than assuming a
// larger bound. For N = 2.2e12 every tested core satisfies n < 1.1e12, so
// the four-base row applies (after small-prime trial division up to 47).

#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <pthread.h>
#include <stdatomic.h>
#include <time.h>
#include <errno.h>

typedef uint64_t u64;
typedef __uint128_t u128;

static double now_sec(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec + 1e-9 * ts.tv_nsec;
}

// ---------- deterministic 64-bit primality (Montgomery Miller-Rabin) ----------

static inline u64 mulmod_mont(u64 a, u64 b, u64 n, u64 ninv) {
    u128 t = (u128)a * (u128)b;
    u64 m = (u64)t * ninv;
    u128 u = (t + (u128)m * (u128)n) >> 64;
    u64 r = (u64)u;
    if (r >= n) r -= n;
    return r;
}

// strong probable prime base a; Montgomery context precomputed
static int witness_mont(u64 a, u64 d, int s, u64 n, u64 ninv,
                        u64 r2, u64 one_m) {
    u64 x;
    if (a >= n) a %= n;
    // a_mont = mont(a, r2)
    x = mulmod_mont(a, r2, n, ninv);
    // exponentiate x^d in Montgomery domain
    u64 res = one_m; // 1 in Montgomery domain = R mod n
    u64 base = x;
    u64 e = d;
    while (e) {
        if (e & 1) res = mulmod_mont(res, base, n, ninv);
        e >>= 1;
        if (e) base = mulmod_mont(base, base, n, ninv);
    }
    // res is Montgomery form of a^d. Compare to 1 or n-1.
    u64 minus1_m = n - one_m; // (-1)*R mod n (one_m != 0 for odd n>1)
    if (res == one_m || res == minus1_m) return 0; // probably prime for this base
    for (int r = 1; r < s; r++) {
        res = mulmod_mont(res, res, n, ninv);
        if (res == minus1_m) return 0;
    }
    return 1; // composite witness
}

static int is_prime_odd(u64 n);

// small constant trial divisions, unrolled by X-macro so GCC uses magic multiply
#define SMALL_TRIAL_LIST \
    X(5) X(7) X(11) X(13) X(17) X(19) X(23) X(29) X(31) X(37) X(41) X(43) X(47)

static const uint8_t prime_small_lt_101[101] = {
    0,0,1,1,0,1,0,1,0,0,0,1,0,1,0,0,0,1,0,1,
    0,0,0,1,0,0,0,0,0,1,0,1,0,0,0,0,0,1,0,0,
    0,1,0,1,0,0,0,1,0,0,0,0,0,1,0,0,0,0,0,1,
    0,1,0,0,0,0,0,1,0,0,0,1,0,1,0,0,0,0,0,1,
    0,0,0,1,0,0,0,0,0,1,0,0,0,0,0,0,0,1,0,0,
    0
};

// n odd, >=3, coprime to 3; deterministic MR for n < 341550071728321
static int is_prime_odd_coprime3(u64 n) {
    if (n < 101) return prime_small_lt_101[n];
    if (n >= 341550071728321ULL) {
        fprintf(stderr, "primality input %llu exceeds deterministic bound\n",
                (unsigned long long)n);
        exit(3);
    }
#define X(p) if (n % (u64)(p) == 0) return 0;
    SMALL_TRIAL_LIST
#undef X
    if (n < 53ULL * 53ULL) return 1;
    static const u64 bases_std[] = {2,3,5,7,11,13,17};
    static const u64 bases_small[] = {2,7,61};
    static const u64 bases_alt4[] = {2,13,23,1662803};
    const u64 *bases;
    int nb;
    if (n < 4759123141ULL) {
        bases = bases_small; nb = 3;
    } else if (n < 1122004669633ULL) {
        bases = bases_alt4; nb = 4;
    } else if (n < 2152302898747ULL) {
        bases = bases_std; nb = 5;
    } else if (n < 3474749660383ULL) {
        bases = bases_std; nb = 6;
    } else {
        bases = bases_std; nb = 7;
    }

    // Montgomery setup
    u64 inv = 1;
    for (int i = 0; i < 6; i++) inv *= 2ULL - n * inv; // n^{-1} mod 2^64
    u64 ninv = -inv;
    // R mod n = (2^64 mod n); compute from UINT64_MAX % n
    u64 rem = UINT64_MAX % n;
    u64 one_m = rem + 1ULL;
    if (one_m == n) one_m = 0;
    // r2 = R^2 mod n = one_m^2 mod n
    u64 r2 = (u64)(((u128)one_m * (u128)one_m) % (u128)n);
    u64 nm1 = n - 1;
    int s = __builtin_ctzll(nm1);
    u64 d = nm1 >> s;
    for (int i = 0; i < nb; i++) {
        u64 a = bases[i];
        if (a >= n) {
            a %= n;
            if (a == 0) continue;
        }
        if (witness_mont(a, d, s, n, ninv, r2, one_m)) return 0;
    }
    return 1;
}

static inline int is_prime_odd(u64 n) {
    if (n < 3) return 0;
    if (n == 3) return 1;
    if (n % 3ULL == 0) return 0;
    return is_prime_odd_coprime3(n);
}

// check A1 and A2 canonical conditions for prime p
static inline void classify_prime(u64 p, u64 *a1, u64 *a2) {
    u64 n = p - 1;
    int u = __builtin_ctzll(n);
    u64 m = n >> u;
    if (m == 1 || m == 3) {
        (*a1)++; (*a2)++;
        return;
    }
    if (m % 3ULL == 0) {
        // m > 3 and divisible by 3 => composite, so not A1
        u64 r = m;
        do { r /= 3ULL; } while (r % 3ULL == 0);
        if (r == 1 || is_prime_odd_coprime3(r)) (*a2)++;
        return;
    }
    // m coprime to 6; A1 iff m prime, and then also A2
    if (is_prime_odd_coprime3(m)) {
        (*a1)++; (*a2)++;
    }
}

// ---------- base primes up to sqrt(N) ----------
typedef struct {
    uint32_t *primes;
    int count;
} BasePrimes;

static BasePrimes gen_base_primes(u64 limit) {
    // simple odd sieve
    size_t n = (size_t)((limit >> 1) + 1);
    uint8_t *comp = (uint8_t *)calloc(n, 1);
    if (!comp) { fprintf(stderr, "alloc fail base\n"); exit(2); }
    u64 root = (u64)sqrtl((long double)limit);
    while ((root + 1) * (root + 1) <= limit) root++;
    while (root * root > limit) root--;
    for (u64 i = 1; (2 * i + 1) <= root; i++) {
        if (!comp[i]) {
            u64 p = 2 * i + 1;
            for (u64 j = (p * p - 1) / 2; j < n; j += p) comp[j] = 1;
        }
    }
    int cnt = 1; // prime 2
    for (size_t i = 1; i < n; i++) if (!comp[i]) cnt++;
    uint32_t *pr = (uint32_t *)malloc((size_t)cnt * sizeof(uint32_t));
    if (!pr) { fprintf(stderr, "alloc fail primes\n"); exit(2); }
    pr[0] = 2;
    int k = 1;
    for (size_t i = 1; i < n; i++) if (!comp[i]) pr[k++] = (uint32_t)(2 * i + 1);
    free(comp);
    BasePrimes bp = {pr, k};
    return bp;
}

// ---------- block scheduling ----------
typedef struct {
    u64 i0, i1;  // odd indices [i0, i1), number = 2*i+1
    int cp_after; // checkpoint index ending at i1, or -1
} Block;

typedef struct {
    u64 pi, a1, a2;
} Counts;

typedef struct {
    u64 N;
    BasePrimes bp;
    Block *blocks;
    size_t nblocks;
    Counts *res;
    atomic_size_t next;
    size_t max_odd_block;
} Shared;

static void *worker(void *arg) {
    Shared *sh = (Shared *)arg;
    size_t maxL = sh->max_odd_block;
    uint8_t *buf = (uint8_t *)malloc(maxL);
    if (!buf) { fprintf(stderr, "alloc fail buf\n"); exit(2); }
    for (;;) {
        size_t bi = atomic_fetch_add(&sh->next, 1);
        if (bi >= sh->nblocks) break;
        Block b = sh->blocks[bi];
        u64 i0 = b.i0, i1 = b.i1;
        size_t L = (size_t)(i1 - i0);
        memset(buf, 0, L);
        u64 lo_num = 2 * i0 + 1;
        u64 hi_num = 2 * (i1 - 1) + 1;
        // mark odd composites
        int np = sh->bp.count;
        for (int j = 1; j < np; j++) { // skip 2
            u64 q = sh->bp.primes[j];
            u64 qq = q * q;
            if (qq > hi_num) break;
            u64 start = ((lo_num + q - 1) / q) * q;
            if (start < qq) start = qq;
            if ((start & 1ULL) == 0) start += q;
            if (start > hi_num) continue;
            u64 idx = (start - lo_num) >> 1;
            // q odd; odd multiples step in index by q
            for (u64 k = idx; k < L; k += q) buf[k] = 1;
        }
        u64 pi = 0, a1 = 0, a2 = 0;
        // scan for zero bytes (primes)
        size_t k = 0;
        for (; k + 8 <= L; k += 8) {
            u64 w;
            memcpy(&w, buf + k, 8);
            if (w == 0x0101010101010101ULL) continue;
            // find zero bytes
            for (int j = 0; j < 8; j++) {
                if (buf[k + j] == 0) {
                    u64 p = lo_num + 2 * (u64)(k + j);
                    if (p >= 3) {
                        pi++;
                        classify_prime(p, &a1, &a2);
                    }
                }
            }
        }
        for (; k < L; k++) {
            if (buf[k] == 0) {
                u64 p = lo_num + 2 * (u64)k;
                if (p >= 3) {
                    pi++;
                    classify_prime(p, &a1, &a2);
                }
            }
        }
        Counts c = {pi, a1, a2};
        sh->res[bi] = c;
    }
    free(buf);
    return NULL;
}

int main(int argc, char **argv) {
    if (argc < 2) {
        fprintf(stderr, "usage: %s N [threads] [max_block_odd] [checkpoint ...]\n", argv[0]);
        return 1;
    }
    u64 N = strtoull(argv[1], NULL, 10);
    int nthreads = (argc > 2) ? atoi(argv[2]) : 1;
    size_t max_odd = (argc > 3) ? (size_t)strtoull(argv[3], NULL, 10) : (1u << 24);
    if (nthreads < 1) nthreads = 1;

    // default checkpoints powers of ten up to N
    u64 cps[64]; int ncp = 0;
    if (argc > 4) {
        for (int i = 4; i < argc && ncp < 64; i++) cps[ncp++] = strtoull(argv[i], NULL, 10);
    } else {
        for (u64 x = 10; x <= N; ) {
            if (ncp < 64) cps[ncp++] = x;
            if (x > N / 10) break;
            x *= 10;
        }
        if (ncp == 0 || cps[ncp - 1] != N) cps[ncp++] = N;
    }

    double t0 = now_sec();
    u64 root = (u64)sqrtl((long double)N);
    while ((root + 1) * (root + 1) <= N) root++;
    while (root * root > N) root--;
    BasePrimes bp = gen_base_primes(root);

    // build boundary indices (odd index, number=2*i+1) for checkpoints
    // include p=3 at i=1. checkpoint x boundary b = floor((x+1)/2).
    u64 start_i = 1; // number 3
    u64 end_i = (N + 1) / 2; // exclusive; for even N includes odd <= N-1; for odd includes N
    // Actually for odd N: floor((N+1)/2) includes i max (N-1)/2 -> number N. correct.
    if (end_i <= start_i) { printf("N too small\n"); return 1; }

    // count blocks: we will allocate worst-case blocks
    size_t cap = (size_t)((end_i - start_i) / max_odd + 2) + (size_t)ncp + 8;
    Block *blocks = (Block *)malloc(cap * sizeof(Block));
    if (!blocks) { fprintf(stderr, "alloc fail blocks\n"); exit(2); }
    size_t nb = 0;
    u64 cur = start_i;
    // map checkpoint boundaries in increasing order
    int ci = 0;
    while (cur < end_i) {
        if (nb >= cap) { cap *= 2; blocks = (Block *)realloc(blocks, cap * sizeof(Block)); }
        u64 next_cp_i = end_i;
        if (ci < ncp) {
            u64 b = (cps[ci] + 1) / 2;
            if (b > end_i) b = end_i;
            if (b < cur) b = cur;
            next_cp_i = b;
        }
        u64 target = cur + max_odd;
        if (target > next_cp_i) {
            target = next_cp_i;
        }
        // If target == cur due to checkpoint <=cur, advance ci
        if (target == cur) {
            if (ci < ncp && next_cp_i == cur) { ci++; continue; }
            target = cur + max_odd;
        }
        int cpa = -1;
        if (ci < ncp && target == next_cp_i) cpa = ci;
        blocks[nb].i0 = cur;
        blocks[nb].i1 = target;
        blocks[nb].cp_after = cpa;
        nb++;
        cur = target;
        if (cpa >= 0) ci++;
    }

    Counts *res = (Counts *)calloc(nb, sizeof(Counts));
    if (!res) { fprintf(stderr, "alloc fail res\n"); exit(2); }
    Shared sh;
    sh.N = N; sh.bp = bp; sh.blocks = blocks; sh.nblocks = nb; sh.res = res;
    sh.max_odd_block = max_odd; sh.next = 0;

    pthread_t *th = (pthread_t *)malloc((size_t)nthreads * sizeof(pthread_t));
    double t1 = now_sec();
    for (int i = 0; i < nthreads; i++) {
        if (pthread_create(&th[i], NULL, worker, &sh) != 0) {
            fprintf(stderr, "pthread_create failed\n"); exit(2);
        }
    }
    for (int i = 0; i < nthreads; i++) pthread_join(th[i], NULL);
    double t2 = now_sec();

    // prefix sums; include prime 2 in pi if N>=2
    u64 spi = (N >= 2 ? 1 : 0), sa1 = 0, sa2 = 0;
    int cj = 0;
    // checkpoint counts arrays
    printf("# N=%llu threads=%d base_primes=%d blocks=%zu max_odd_block=%zu\n",
           (unsigned long long)N, nthreads, bp.count, nb, max_odd);
    printf("# checkpoint pi(x) A1(x) A2(x)\n");
    for (size_t i = 0; i < nb; i++) {
        spi += res[i].pi; sa1 += res[i].a1; sa2 += res[i].a2;
        if (blocks[i].cp_after >= 0 && blocks[i].cp_after == cj) {
            printf("%llu %llu %llu %llu\n",
                   (unsigned long long)cps[cj],
                   (unsigned long long)spi,
                   (unsigned long long)sa1,
                   (unsigned long long)sa2);
            cj++;
        }
    }
    // ensure all checkpoints printed (if boundary equal etc.)
    while (cj < ncp) {
        printf("%llu %llu %llu %llu\n",
               (unsigned long long)cps[cj],
               (unsigned long long)spi,
               (unsigned long long)sa1,
               (unsigned long long)sa2);
        cj++;
    }
    printf("# total_time_s=%.3f sieve_setup_s=%.3f work_s=%.3f\n",
           t2 - t0, t1 - t0, t2 - t1);
    // peak rss
    FILE *st = fopen("/proc/self/status", "r");
    if (st) {
        char line[256];
        while (fgets(line, sizeof line, st)) {
            if (strncmp(line, "VmHWM:", 6) == 0) printf("# %s", line);
        }
        fclose(st);
    }

    free(res); free(blocks); free(th); free(bp.primes);
    return 0;
}
