/* Independent verifier for Erdos #932.
 * Uses deterministic Miller-Rabin primality (bases 2..17, valid < 341,550,071,728,321)
 * and direct trial-division smoothness test; no segmented sieve.
 *
 * Usage:
 *   verify terms FILE [FILE...]      verify every listed (p, g, k) tuple
 *   verify enumerate LO HI           independently enumerate good primes p in [LO, HI)
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

typedef uint64_t u64;
typedef unsigned __int128 u128;

static u64 mulmod(u64 a, u64 b, u64 m) { return (u128)a * b % m; }
static u64 powmod(u64 a, u64 e, u64 m) {
    u64 r = 1; a %= m;
    while (e) {
        if (e & 1) r = mulmod(r, a, m);
        a = mulmod(a, a, m);
        e >>= 1;
    }
    return r;
}
static int isprime(u64 n) {
    if (n < 2) return 0;
    static const u64 sp[] = {2,3,5,7,11,13,17,19,23,29,31,37};
    for (int i = 0; i < 12; i++) {
        if (n % sp[i] == 0) return n == sp[i];
    }
    u64 d = n - 1; int s = 0;
    while (!(d & 1)) { d >>= 1; s++; }
    static const u64 bases[] = {2,3,5,7,11,13,17};
    for (int i = 0; i < 7; i++) {
        u64 a = bases[i];
        if (a >= n) continue;
        u64 x = powmod(a, d, n);
        if (x == 1 || x == n - 1) continue;
        int ok = 0;
        for (int r = 1; r < s; r++) {
            x = mulmod(x, x, n);
            if (x == n - 1) { ok = 1; break; }
        }
        if (!ok) return 0;
    }
    return 1;
}

/* all prime factors of n are < g, by dividing out every integer 2..g-1 */
static int smooth_below(u64 n, u64 g) {
    for (u64 d = 2; d < g && n > 1; d++) {
        while (n % d == 0) n /= d;
    }
    return n == 1;
}

/* count qualifying integers n with p < n < q; q is assumed next prime after p if g=q-p */
static int qualifiers(u64 p, u64 q, u64 g) {
    int k = 0;
    for (u64 n = p + 1; n < q; n++) {
        if (smooth_below(n, g)) k++;
    }
    return k;
}

static int verify_terms(int nfiles, char **files) {
    long long total = 0, bad = 0;
    u64 maxp = 0; int maxg = 0; int maxk = 0; u64 maxkp = 0;
    for (int fi = 0; fi < nfiles; fi++) {
        FILE *f = fopen(files[fi], "r");
        if (!f) { perror(files[fi]); return 2; }
        char line[256];
        long long file_terms = 0;
        while (fgets(line, sizeof(line), f)) {
            unsigned long long p0, g0; int k0;
            if (sscanf(line, "%llu %llu %d", &p0, &g0, &k0) != 3) {
                fprintf(stderr, "PARSE ERROR in %s: %s", files[fi], line);
                bad++; continue;
            }
            u64 p = p0, g = g0;
            int err = 0;
            if (g < 2) err = 1;
            u64 q = p + g;
            if (!isprime(p) || !isprime(q)) err = 1;
            /* verify q is the next prime after p */
            for (u64 m = p + 1; !err && m < q; m++) {
                if (isprime(m)) err = 1;
            }
            int k = qualifiers(p, q, g);
            if (k != k0 || k < 2) err = 1;
            if (err) {
                if (bad < 20)
                    fprintf(stderr, "BAD %llu %llu %d (computed k=%d)\n", p0, g0, k0, k);
                bad++;
            }
            if (p > maxp) maxp = p;
            if ((int)g > maxg) maxg = (int)g;
            if (k > maxk) { maxk = k; maxkp = p; }
            total++; file_terms++;
        }
        fclose(f);
        printf("VERIFY_FILE %s terms=%lld\n", files[fi], file_terms);
    }
    printf("VERIFY_TERMS_TOTAL %lld BAD %lld\n", total, bad);
    printf("VERIFY_MAX p=%llu max_g=%d max_qual=%d at_p=%llu\n",
           (unsigned long long)maxp, maxg, maxk, (unsigned long long)maxkp);
    return bad == 0 ? 0 : 1;
}

static u64 nextprime(u64 n) {
    if (n <= 2) return 2;
    if ((n & 1) == 0) n++;
    while (!isprime(n)) n += 2;
    return n;
}

static int enumerate_range(u64 LO, u64 HI) {
    long long terms = 0, primes = 0;
    u64 p = nextprime(LO < 2 ? 2 : LO);
    while (p < HI) {
        u64 q = nextprime(p + 1);
        u64 g = q - p;
        int k = qualifiers(p, q, g);
        primes++;
        if (k >= 2) {
            printf("%llu %llu %d\n", (unsigned long long)p,
                   (unsigned long long)g, k);
            terms++;
        }
        p = q;
    }
    fprintf(stderr, "ENUM_TOTAL_GOOD %lld PRIMES %lld\n", terms, primes);
    return 0;
}

int main(int argc, char **argv) {
    if (argc >= 2 && strcmp(argv[1], "terms") == 0) {
        if (argc < 3) { fprintf(stderr, "usage: verify terms FILE...\n"); return 1; }
        return verify_terms(argc - 2, argv + 2);
    }
    if (argc >= 4 && strcmp(argv[1], "enumerate") == 0) {
        u64 lo = strtoull(argv[2], 0, 10);
        u64 hi = strtoull(argv[3], 0, 10);
        return enumerate_range(lo, hi);
    }
    fprintf(stderr, "usage: verify terms FILE... | verify enumerate LO HI\n");
    return 1;
}
