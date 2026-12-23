// powerful_search.cpp -- exact exhaustive search for powerful products of k
// consecutive positive integers (Erdos problem 137).
//
// N is powerful when every prime p | N also satisfies p^2 | N.
//
// Lemma (exactness of the test).  Let P(n,k) = n(n+1)...(n+k-1) and let p be a
// prime with p | P(n,k).  Two distinct factors n+i, n+j have
// gcd(n+i, n+j) | |i-j| < k.  Hence:
//   * if p > k-1, p divides exactly one factor n+i, so P powerful requires
//     v_p(n+i) >= 2 for that factor;
//   * if p <= k-1, the condition is v_p(P) = sum_i v_p(n+i) != 1.
// Conversely these conditions (for every prime dividing P) are exactly
// "P is powerful".
//
// Algorithm.  One segmented sieve over m in [1, N+kmax] computes
//   rem[m] = m with every prime power p^e (p <= sqrt(N+kmax), e maximal)
//            divided out, visiting only multiples of p^2.
// Then rem[m] == 1 iff every prime p > kmax-1 dividing m appears at least
// twice (a prime q > sqrt(N+kmax) survives in rem, a prime with exponent 1 is
// never divided out).  For each k the program scans n and checks
//   (all i < k: rem[n+i] == 1)  and  (for p <= k-1: v_p(P) != 1),
// which by the lemma is exactly "P(n,k) is powerful".  All arithmetic is on
// uint64 (< 2^37), hence exact.
//
// Build: g++ -O2 -march=native -pthread -o powerful_search powerful_search.cpp
// Run:   ./powerful_search --nmax 100000000000 --kmin 2 --kmax 12 --threads 16
//        ./powerful_search --nmax 1000000 --kmin 2 --kmax 10 --brute

#include <algorithm>
#include <atomic>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <mutex>
#include <thread>
#include <vector>

typedef uint64_t u64;
typedef unsigned __int128 u128;

static u64 isqrt(u64 x) {
    u64 r = (u64)std::sqrt((long double)x);
    while ((u128)(r + 1) * (r + 1) <= x) r++;
    while ((u128)r * r > x) r--;
    return r;
}

static std::vector<int> primesUpTo(u64 lim) {
    std::vector<char> comp(lim + 1, 0);
    std::vector<int> pr;
    for (u64 i = 2; i <= lim; i++) {
        if (comp[i]) continue;
        pr.push_back((int)i);
        for (u64 j = i * i; j <= lim; j += i) comp[j] = 1;
    }
    return pr;
}

// v_p(x)
static int vp(u64 x, u64 p) {
    int e = 0;
    while (x % p == 0) { x /= p; e++; }
    return e;
}

struct Hit {
    int k;
    u64 n;
    bool operator<(const Hit& o) const { return k != o.k ? k < o.k : n < o.n; }
};

// exact check of the small-prime condition for a candidate n, k
static bool smallPrimesOk(u64 n, int k, const std::vector<int>& small) {
    for (int p : small) {
        if (p > k - 1) break;
        int tot = 0;
        for (int i = 0; i < k; i++) tot += vp(n + i, (u64)p);
        if (tot == 1) return false;
    }
    return true;
}

int main(int argc, char** argv) {

    u64 N = 100000000000ULL;
    int kmin = 2, kmax = 12, threads = 16;
    u64 segLog = 23;

    if (argc > 1 && !strcmp(argv[1], "--check-n")) {
        // cross-check mode: --check-n n1,n2,... ; prints the test's verdict for
        // each n and each k in [kmin,kmax], using a local sieve window.
        const char* list = argv[2];
        while (*list) {
            u64 n = strtoull(list, (char**)&list, 10);
            while (*list == ',') list++;
            u64 Mx = n + (u64)kmax;
            u64 sqx = isqrt(Mx) + 1;
            std::vector<int> pr = primesUpTo(sqx);
            std::vector<u64> rem((size_t)kmax + 2);
            for (int i = 0; i <= kmax; i++) rem[i] = n + i;
            for (int p : pr) {
                u64 pp = (u64)p * (u64)p;
                for (int i = 0; i <= kmax; i++)
                    if (rem[i] % pp == 0)
                        while (rem[i] % p == 0) rem[i] /= p;
            }
            for (int k = kmin; k <= kmax; k++) {
                bool ok = true;
                for (int i = 0; i < k; i++)
                    if (rem[i] != 1) { ok = false; break; }
                if (ok) {
                    std::vector<int> sm;
                    for (int p : pr) if (p <= k - 1) sm.push_back(p);
                    ok = smallPrimesOk(n, k, sm);
                }
                printf("n=%llu k=%d verdict=%s rem=", (unsigned long long)n, k, ok ? "POWERFUL" : "no");
                for (int i = 0; i < k; i++) printf("%llu%s", (unsigned long long)rem[i], i + 1 < k ? "," : "");
                printf("\n");
            }
        }
        return 0;
    }
    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "--nmax") && i + 1 < argc) N = strtoull(argv[++i], nullptr, 10);
        else if (!strcmp(argv[i], "--kmin") && i + 1 < argc) kmin = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--kmax") && i + 1 < argc) kmax = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--threads") && i + 1 < argc) threads = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--seglog") && i + 1 < argc) segLog = strtoull(argv[++i], nullptr, 10);

        else { fprintf(stderr, "unknown option %s\n", argv[i]); return 1; }
    }
    if (kmin < 2) kmin = 2;

    u64 M = N + (u64)kmax;
    u64 sq = isqrt(M) + 1;
    std::vector<int> primes = primesUpTo(sq);
    std::vector<int> small;  // primes <= kmax-1
    for (int p : primes) if (p <= kmax - 1) small.push_back(p);
    fprintf(stderr, "N=%llu kmax=%d primes<=%llu: %zu threads=%d\n",
            (unsigned long long)N, kmax, (unsigned long long)sq, primes.size(), threads);

    u64 segLen = 1ULL << segLog;
    u64 nseg = (M + segLen - 1) / segLen;

    std::vector<std::vector<Hit>> out((size_t)threads);
    std::vector<u64> powerfulCount((size_t)threads, 0);  // m with rem[m] == 1
    std::atomic<u64> cursor(0);

    auto work = [&](int t) {
        std::vector<u64> rem(segLen + kmax + 2);
        while (true) {
            u64 seg = cursor.fetch_add(1);
            if (seg >= nseg) break;
            u64 A = seg * segLen + 1;  // first m of the window
            u64 W = std::min(segLen + (u64)kmax + 1, M - A + 1);
            if (A > M) break;
            for (u64 j = 0; j < W; j++) rem[j] = A + j;
            for (int p : primes) {
                u64 pp = (u64)p * (u64)p;
                if (pp >= A + W && A > 0) {
                    // first multiple of pp >= A
                }
                u64 first = ((A + pp - 1) / pp) * pp;
                if (first < pp) first = pp;
                for (u64 x = first; x < A + W; x += pp) {
                    u64& r = rem[x - A];
                    while (r % (u64)p == 0) r /= (u64)p;
                }
            }
            for (u64 j = 0; j < W; j++)
                if (rem[j] == 1) powerfulCount[t]++;
            u64 nHi = std::min(A + segLen - 1, N);  // no overlap between segments
            for (u64 n = A; n <= nHi; n++) {
                u64 base = n - A;
                for (int k = kmin; k <= kmax; k++) {
                    if (n + (u64)k - 1 > N) break;
                    bool ok = true;
                    for (int i = 0; i < k; i++)
                        if (rem[base + i] != 1) { ok = false; break; }
                    if (!ok) continue;
                    if (!smallPrimesOk(n, k, small)) continue;
                    out[t].push_back({k, n});
                }
            }
        }
    };
    std::vector<std::thread> th;
    for (int t = 0; t < threads; t++) th.emplace_back(work, t);
    for (auto& x : th) x.join();

    std::vector<Hit> hits;
    u64 pc = 0;
    for (int t = 0; t < threads; t++) {
        hits.insert(hits.end(), out[t].begin(), out[t].end());
        pc += powerfulCount[t];
    }
    std::sort(hits.begin(), hits.end());
    printf("# nmax %llu kmin %d kmax %d threads %d\n", (unsigned long long)N, kmin, kmax, threads);
    printf("# m in [1,%llu] with rem[m]==1 (powerful up to primes > sqrt): %llu\n",
           (unsigned long long)M, (unsigned long long)pc);
    for (const Hit& h : hits) printf("HIT k=%d n=%llu\n", h.k, (unsigned long long)h.n);
    // per k counts
    for (int k = kmin; k <= kmax; k++) {
        u64 c = 0;
        for (const Hit& h : hits) c += (h.k == k);
        printf("k=%d hits=%llu\n", k, (unsigned long long)c);
    }
    return 0;
}
