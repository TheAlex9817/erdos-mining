/* sweep.c -- Erdos #366 exact sweep (C11, no external dependencies).
 *
 * Question: is there n > 0 such that n is 2-full and n+1 is 3-full?
 * (m is k-full iff every prime p | m satisfies p^k | m.)
 *
 * Every k-full number is generated without gaps from
 *     2-full: m = a^2 b^3       (e >= 2  <=>  e = 2a + 3b)
 *     3-full: m = a^3 b^4 c^5   (e >= 3  <=>  e = 3a + 4b + 5c)
 * and the neighbour is tested exactly with deterministic 64-bit
 * Miller-Rabin (fixed bases, valid below 2^64) and Pollard-Brent rho.
 *
 * Build: gcc -O2 -std=c11 -Wall -Wextra -o sweep sweep.c
 * Run:   ./sweep B 1000000000000000000   all 3-full m <= N, test m-1
 *        ./sweep A 1000000000000         all 2-full n <= N, test n+1
 *        ./sweep check 10000000          predicate vs SPF-sieve exponents
 */

#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

typedef uint64_t u64;
typedef unsigned __int128 u128;

/* ---------------- exact 64-bit arithmetic ---------------- */

static u64 mulmod(u64 a, u64 b, u64 m) { return (u64)((u128)a * b % m); }

static u64 powmod(u64 a, u64 e, u64 m) {
    u64 r = 1 % m;
    a %= m;
    while (e) {
        if (e & 1) r = mulmod(r, a, m);
        a = mulmod(a, a, m);
        e >>= 1;
    }
    return r;
}

static int is_prime(u64 n) {
    static const u64 sp[] = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37};
    if (n < 2) return 0;
    for (int i = 0; i < 12; i++)
        if (n % sp[i] == 0) return n == sp[i];
    u64 d = n - 1;
    int s = 0;
    while (!(d & 1)) { d >>= 1; s++; }
    for (int i = 0; i < 12; i++) {
        u64 x = powmod(sp[i], d, n);
        if (x == 1 || x == n - 1) continue;
        int composite = 1;
        for (int r = 1; r < s; r++) {
            x = mulmod(x, x, n);
            if (x == n - 1) { composite = 0; break; }
        }
        if (composite) return 0;
    }
    return 1;
}

static u64 gcd64(u64 a, u64 b) {
    while (b) { u64 t = a % b; a = b; b = t; }
    return a;
}

static u64 rng_state = 0x243F6A8885A308D3ULL;

static u64 rng64(void) { /* splitmix64 */
    u64 z = (rng_state += 0x9E3779B97F4A7C15ULL);
    z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
    z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL;
    return z ^ (z >> 31);
}

static u64 pollard_brent(u64 n) {
    if (!(n & 1)) return 2;
    if (n % 3 == 0) return 3;
    for (;;) {
        u64 y = rng64() % (n - 1) + 1;
        u64 c = rng64() % (n - 1) + 1;
        const u64 m = 128;
        u64 g = 1, r = 1, q = 1, x = 0, ys = 0;
        while (g == 1) {
            x = y;
            for (u64 i = 0; i < r; i++) y = (mulmod(y, y, n) + c) % n;
            for (u64 k = 0; k < r && g == 1; k += m) {
                ys = y;
                u64 lim = (r - k < m) ? r - k : m;
                for (u64 i = 0; i < lim; i++) {
                    y = (mulmod(y, y, n) + c) % n;
                    u64 d = x > y ? x - y : y - x;
                    q = mulmod(q, d, n);
                }
                g = gcd64(q, n);
            }
            r <<= 1;
        }
        if (g == n) {
            do {
                ys = (mulmod(ys, ys, n) + c) % n;
                u64 d = x > ys ? x - ys : ys - x;
                g = gcd64(d, n);
            } while (g == 1);
        }
        if (g != n) return g;
    }
}

static int factor_rec(u64 n, u64 *fac, int nf) {
    if (n == 1) return nf;
    if (is_prime(n)) { fac[nf++] = n; return nf; }
    u64 d = pollard_brent(n);
    nf = factor_rec(d, fac, nf);
    return factor_rec(n / d, fac, nf);
}

static u64 isqrt64(u64 n) {
    u64 x = 0, b = 1ULL << 62;
    while (b > n) b >>= 2;
    while (b) {
        if (n >= x + b) { n -= x + b; x = (x >> 1) + b; }
        else x >>= 1;
        b >>= 2;
    }
    return x;
}

static u64 icbrt64(u64 n) {
    u64 lo = 0, hi = 2642246;
    while (lo < hi) {
        u64 mid = lo + (hi - lo + 1) / 2;
        if ((u128)mid * mid * mid <= n) lo = mid;
        else hi = mid - 1;
    }
    return lo;
}

static int is_k_full(u64 n, int k) {
    static const u64 sp[] = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37,
                             41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97};
    if (n == 0) return 0;
    u64 r = n;
    for (int i = 0; i < 25; i++) {
        u64 p = sp[i];
        if (r % p == 0) {
            int e = 0;
            while (r % p == 0) { r /= p; e++; }
            if (e < k) return 0;
        }
    }
    if (r == 1) return 1;
    if (k == 2) {
        u64 s = isqrt64(r);
        if ((u128)s * s == r) return 1;     /* all exponents even, >= 2 */
        u64 c = icbrt64(r);
        if ((u128)c * c * c == r) return 1; /* all exponents multiples of 3 */
    } else if (k == 3) {
        u64 c = icbrt64(r);
        if ((u128)c * c * c == r) return 1;
    }
    u64 fac[64];
    int nf = factor_rec(r, fac, 0);
    for (int i = 0; i < nf; ) {
        int j = i, e = 0;
        while (j < nf && fac[j] == fac[i]) { j++; e++; }
        if (e < k) return 0;
        i = j;
    }
    return 1;
}

/* ---------------- candidate generation ---------------- */

typedef struct { u64 *v; size_t len, cap; } vec;

static void die(const char *msg) { fprintf(stderr, "%s\n", msg); exit(1); }

static void vec_push(vec *a, u64 x) {
    if (a->len == a->cap) {
        a->cap = a->cap ? 2 * a->cap : 1024;
        a->v = realloc(a->v, a->cap * sizeof *a->v);
        if (a->v == NULL) die("out of memory");
    }
    a->v[a->len++] = x;
}

static int cmp_u64(const void *x, const void *y) {
    u64 a = *(const u64 *)x, b = *(const u64 *)y;
    return (a > b) - (a < b);
}

static void sort_unique(vec *a) {
    qsort(a->v, a->len, sizeof *a->v, cmp_u64);
    size_t w = 0;
    for (size_t i = 0; i < a->len; i++)
        if (w == 0 || a->v[w - 1] != a->v[i]) a->v[w++] = a->v[i];
    a->len = w;
}

static void gen_2full(vec *out, u64 N) {
    for (u64 b = 1; ; b++) {
        u128 b3 = (u128)b * b * b;
        if (b3 > N) break;
        for (u64 a = 1; ; a++) {
            u128 n = (u128)a * a * b3;
            if (n > N) break;
            vec_push(out, (u64)n);
        }
    }
}

static void gen_3full(vec *out, u64 N) {
    for (u64 c = 1; ; c++) {
        u128 c5 = (u128)c * c * c * c * c;
        if (c5 > N) break;
        for (u64 b = 1; ; b++) {
            u128 b4c5 = (u128)b * b * b * b * c5;
            if (b4c5 > N) break;
            for (u64 a = 1; ; a++) {
                u128 m = (u128)a * a * a * b4c5;
                if (m > N) break;
                vec_push(out, (u64)m);
            }
        }
    }
}

/* ---------------- modes ---------------- */

static int mode_A(u64 N) {
    vec v = {0};
    gen_2full(&v, N);
    size_t raw = v.len;
    sort_unique(&v);
    printf("mode A: bound %llu\n", (unsigned long long)N);
    printf("  2-full n generated: %zu entries, %zu distinct\n", raw, v.len);
    int w = 0;
    for (size_t i = 0; i < v.len; i++) {
        u64 n = v.v[i];
        if (is_k_full(n + 1, 3)) {
            printf("  WITNESS n=%llu (2-full), n+1=%llu (3-full)\n",
                   (unsigned long long)n, (unsigned long long)(n + 1));
            w++;
        }
    }
    printf("  witnesses: %d\n", w);
    free(v.v);
    return 0;
}

static int mode_B(u64 N) {
    vec v = {0};
    gen_3full(&v, N);
    size_t raw = v.len;
    sort_unique(&v);
    printf("mode B: bound %llu\n", (unsigned long long)N);
    printf("  3-full m generated: %zu entries, %zu distinct\n", raw, v.len);
    int w = 0;
    for (size_t i = 0; i < v.len; i++) {
        u64 m = v.v[i];
        if (m == 1) continue; /* n = 0 is not allowed */
        if (is_k_full(m - 1, 2)) {
            printf("  WITNESS n=%llu (2-full), n+1=%llu (3-full)\n",
                   (unsigned long long)(m - 1), (unsigned long long)m);
            w++;
        }
    }
    printf("  witnesses: %d\n", w);
    free(v.v);
    return 0;
}

static int mode_check(u64 N) {
    uint32_t *spf = malloc((size_t)(N + 1) * sizeof *spf);
    if (spf == NULL) die("out of memory");
    for (u64 i = 0; i <= N; i++) spf[i] = (uint32_t)i;
    for (u64 i = 2; i * i <= N; i++)
        if (spf[i] == i)
            for (u64 j = i * i; j <= N; j += i)
                if (spf[j] == j) spf[j] = (uint32_t)i;
    for (u64 x = 1; x <= N; x++) {
        int me = 64;
        u64 y = x;
        while (y > 1) {
            uint32_t p = spf[y];
            int e = 0;
            while (y % p == 0) { y /= p; e++; }
            if (e < me) me = e;
        }
        for (int k = 2; k <= 3; k++)
            if (is_k_full(x, k) != (me >= k)) {
                printf("MISMATCH x=%llu k=%d\n", (unsigned long long)x, k);
                free(spf);
                return 1;
            }
    }
    printf("check: agreement for all 1 <= x <= %llu, k in {2,3}\n",
           (unsigned long long)N);
    free(spf);
    return 0;
}

int main(int argc, char **argv) {
    if (argc < 3) {
        fprintf(stderr, "usage: %s {A|B|check} <bound>\n", argv[0]);
        return 2;
    }
    u64 N = strtoull(argv[2], NULL, 10);
    clock_t t0 = clock();
    int rc;
    if (!strcmp(argv[1], "A")) rc = mode_A(N);
    else if (!strcmp(argv[1], "B")) rc = mode_B(N);
    else if (!strcmp(argv[1], "check")) rc = mode_check(N);
    else { fprintf(stderr, "unknown mode %s\n", argv[1]); return 2; }
    printf("elapsed: %.2f s CPU\n", (double)(clock() - t0) / CLOCKS_PER_SEC);
    return rc;
}
