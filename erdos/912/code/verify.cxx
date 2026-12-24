// Independent verifier for h(n), the number of distinct exponents in n!.
// Uses the Heyman-Miraj identity (arXiv:2309.16072, Theorem 2):
//     h(n) = |{ floor(n/p) : p <= n, p prime }|
//     = #{ k >= 1 : the interval (n/(k+1), n/k] contains a prime }.
// Two completely independent implementations:
//   direct: sieve of Eratosthenes up to n + bitmap of floor(n/p) (n <= 3e8)
//   lehmer: exact Lehmer prime counting pi(x) on harmonic interval endpoints
// Compile: g++ -O3 -DNDEBUG -std=c++17 -march=native -o verify verify.cxx
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <string>
#include <unordered_map>
#include <vector>

static uint32_t h_direct(uint64_t n, bool verbose = false) {
    std::vector<uint8_t> comp(n + 1, 0);
    std::vector<uint8_t> seen(n / 2 + 2, 0);
    uint32_t h = 0;
    for (uint64_t p = 2; p <= n; ++p) {
        if (comp[p]) continue;
        if (p * p <= n)
            for (uint64_t j = p * p; j <= n; j += p) comp[j] = 1;
        uint64_t k = n / p;
        if (!seen[k]) { seen[k] = 1; ++h; }
    }
    if (verbose) fprintf(stderr, "direct n=%llu h=%u\n", (unsigned long long)n, h);
    return h;
}

// ---------- Lehmer prime counting ----------
static std::vector<uint32_t> small_primes; // 1-based: small_primes[0] = 0
static uint32_t pi_small[1000001];

static void init_lehmer(uint32_t limit) {
    small_primes.assign(1, 0);
    std::vector<uint8_t> comp(limit + 1, 0);
    for (uint32_t i = 2; i <= limit; ++i) {
        if (!comp[i]) {
            small_primes.push_back(i);
            if ((uint64_t)i * i <= limit)
                for (uint64_t j = (uint64_t)i * i; j <= limit; j += i) comp[j] = 1;
        }
        pi_small[i] = pi_small[i - 1] + (comp[i] ? 0 : 1);
    }
}

static std::unordered_map<uint64_t, uint64_t> phi_cache;

static uint64_t phi(uint64_t x, uint32_t a) {
    if (a == 0) return x;
    if (a == 1) return x - x / 2;
    uint64_t key = ((uint64_t)a << 44) | x; // x < 2^44
    auto it = phi_cache.find(key);
    if (it != phi_cache.end()) return it->second;
    uint64_t r = phi(x, a - 1) - phi(x / small_primes[a], a - 1);
    if (phi_cache.size() < 4000000) phi_cache.emplace(key, r);
    return r;
}

static uint64_t pi_lehmer(uint64_t x);

static uint32_t pi_up_to(uint32_t x) {
    if (x <= 1000000) return pi_small[x];
    return (uint32_t)pi_lehmer(x);
}

static uint64_t pi_lehmer(uint64_t x) {
    if (x <= 1000000) return pi_small[x];
    uint64_t rt4 = (uint64_t)std::sqrt(std::sqrt((long double)x));
    while ((rt4 + 1) * (rt4 + 1) * (rt4 + 1) * (rt4 + 1) <= x) ++rt4;
    while (rt4 * rt4 * rt4 * rt4 > x) --rt4;
    uint64_t rt2 = (uint64_t)std::sqrt((long double)x);
    while ((rt2 + 1) * (rt2 + 1) <= x) ++rt2;
    while (rt2 * rt2 > x) --rt2;
    uint64_t rt3 = (uint64_t)std::cbrt((long double)x);
    while ((rt3 + 1) * (rt3 + 1) * (rt3 + 1) <= x) ++rt3;
    while (rt3 * rt3 * rt3 > x) --rt3;
    uint32_t a = pi_up_to((uint32_t)rt4);
    uint32_t b = pi_up_to((uint32_t)rt2);
    uint32_t c = pi_up_to((uint32_t)rt3);
    uint64_t sum = phi(x, a) + ((uint64_t)(b + a - 2) * (b - a + 1)) / 2;
    for (uint32_t i = a + 1; i <= b; ++i) {
        uint64_t w = x / small_primes[i];
        sum -= pi_lehmer(w);
        if (i <= c) {
            uint32_t lim = pi_up_to((uint32_t)std::sqrt((long double)w));
            for (uint32_t j = i; j <= lim; ++j)
                sum -= pi_lehmer(w / small_primes[j]) - (j - 1);
        }
    }
    return sum;
}

// h(n) via Lehmer prime counting over harmonic intervals, with a segmented
// sieve for the short intervals where n/k <= SIEVE_LIMIT (for speed).
static constexpr uint64_t SIEVE_LIMIT = 20000000ULL;

static uint32_t h_lehmer(uint64_t n, bool verbose = false) {
    // Intervals I_k = (n/(k+1), n/k] for k = 1..n/2 partition the primes <= n.
    // For floor(n/k) <= SIEVE_LIMIT, count primes directly with a segmented sieve
    // over x in (sqrt(n), SIEVE_LIMIT] and determine occupancy of each interval.
    uint64_t T = (uint64_t)std::sqrt((long double)(n + 1));
    while ((T + 1) * (T + 1) <= n + 1) ++T;
    while (T * T > n + 1) --T;
    uint32_t h = pi_up_to((uint32_t)T);
    uint64_t kmax = n / 2;
    // Split at K0: for k < K0 use Lehmer pi differences; for k >= K0,
    // n/k <= n/K0 <= SIEVE_LIMIT, use a segmented sieve on (T, n/K0].
    uint64_t K0 = std::max<uint64_t>(1, n / SIEVE_LIMIT);
    for (uint64_t k = 1; k < std::min(K0, kmax + 1); ++k) {
        uint64_t hi = n / k, lo = n / (k + 1);
        if (pi_lehmer(hi) > pi_lehmer(lo)) ++h;
    }
    if (kmax >= K0) {
        uint64_t xhi = n / K0;
        // count primes in (T, xhi] per interval index k = floor(n/p)
        uint32_t base = (uint32_t)std::sqrt((long double)xhi) + 1;
        std::vector<uint32_t> bp;
        std::vector<uint8_t> comp(base + 1, 0);
        for (uint32_t i = 2; i <= base; ++i) {
            if (!comp[i]) {
                bp.push_back(i);
                if ((uint64_t)i * i <= base)
                    for (uint64_t j = (uint64_t)i * i; j <= base; j += i) comp[j] = 1;
            }
        }
        std::vector<uint8_t> occupied((size_t)(xhi - T + 2), 0);
        const uint64_t SEG = 1u << 20;
        for (uint64_t s = T + 1; s <= xhi; s += SEG) {
            uint64_t e = std::min(s + SEG - 1, xhi);
            std::vector<uint8_t> mark((size_t)(e - s + 1), 0);
            for (uint32_t p : bp) {
                uint64_t ps = std::max<uint64_t>((uint64_t)p * p, ((s + p - 1) / p) * p);
                for (uint64_t j = ps; j <= e; j += p) mark[j - s] = 1;
            }
            for (uint64_t j = s; j <= e; ++j)
                if (!mark[j - s]) occupied[(size_t)(n / j - K0)] = 1;
        }
        for (uint8_t v : occupied) h += v;
    }
    if (verbose) fprintf(stderr, "lehmer n=%llu h=%u K0=%llu\n", (unsigned long long)n, h, (unsigned long long)K0);
    return h;
}

int main(int argc, char** argv) {
    init_lehmer(1000000);
    if (argc < 3) { fprintf(stderr, "usage: verify direct|lehmer|pi <n>\n"); return 2; }
    std::string mode = argv[1];
    uint64_t n = strtoull(argv[2], nullptr, 10);
    if (mode == "pi") {
        printf("%llu\n", (unsigned long long)pi_lehmer(n));
    } else if (mode == "direct") {
        printf("%u\n", h_direct(n, true));
    } else if (mode == "lehmer") {
        printf("%u\n", h_lehmer(n, true));
    } else {
        fprintf(stderr, "unknown mode %s\n", mode.c_str());
        return 2;
    }
    return 0;
}
