// Exact search for Erdős problem 451 / OEIS A386620.
//
// For fixed n, find the smallest integer N > floor such that
//   N mod p NOT IN {1,2,...,n}   for every prime p with n < p < 2n.
// (Equivalently prod_{i=1..n}(N-i) has no prime factor in (n,2n).)
//
// Exact branch-and-bound over CRT residue classes:
//   * state (lower, mod, mask): all candidates in this node are
//       N = lower + mod * t  (t >= 0), and all primes in mask are satisfied.
//   * choose the smallest unprocessed prime p violated by `lower`;
//     any valid descendant must use a multiplier t in the allowed set
//       T = { t in [0,p-1] : (lower + mod*t) mod p in {0} u {n+1,...,p-1} }.
//   * T is the complement of an arithmetic progression mod p, so its bitmask
//     is a cyclic rotation of a precomputed base pattern for (p, mod^{-1} mod p).
//   * children are enumerated in increasing t order; pruning uses `best`.
//
// All arithmetic uses unsigned __int128 (exact as long as best < 2^100).
// Compile: g++ -O3 -std=c++20 -march=native -o solver solver.cpp

#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <iostream>
#include <limits>
#include <string>
#include <thread>
#include <vector>

using u64 = std::uint64_t;
using u128 = unsigned __int128;

static constexpr int MAXN = 500;
static constexpr int MAXP = 800;
static constexpr int WORDS = 16;  // 2p < 1024 bits for p < 512

struct Pattern {
    u64 words[WORDS];  // bit (j*g mod p) set for j = 0..n-1, plus wrap copy
    u64 mask[WORDS];   // low p bits all ones
};

static int n_global;
static int primes[MAXP];
static int nprimes;
static u64 magic[MAXP];      // floor(2^64 / p)
static int invtab[MAXP][MAXP]; // invtab[p][b] = b^{-1} mod p for 0<b<p
static Pattern pat[MAXP][MAXP]; // pat[p][g]
static u128 best_global;
static u64 nodes_global;
static bool stopped_global;
static u128 stop_at_global;   // stop for `first` mode: best <= stop_at_global

static inline bool is_prime_int(int v) {
    if (v < 2) return false;
    for (int d = 2; (u64)d * d <= (u64)v; ++d) if (v % d == 0) return false;
    return true;
}

static inline u64 mod64_fast(u64 val, int p) {
    u64 q = (u64)(((u128)val * magic[p]) >> 64);
    u64 r = val - q * (u64)p;
    if (r >= (u64)p) r -= (u64)p;
    return r;
}

static inline u64 mod128_fast(u128 val, int p) {
    u64 hi = (u64)(val >> 64);
    u64 lo = (u64)val;
    u64 r = mod64_fast(hi, p);
    r = mod64_fast((r << 32) | (lo >> 32), p);
    r = mod64_fast((r << 32) | (lo & 0xffffffffULL), p);
    return r;
}

static int modinv(int a, int p) {
    int t = 0, newt = 1, r = p, newr = a;
    while (newr != 0) {
        int q = r / newr;
        int tmp = t - q * newt; t = newt; newt = tmp;
        tmp = r - q * newr; r = newr; newr = tmp;
    }
    if (t < 0) t += p;
    return t;
}

static void init(int n) {
    n_global = n;
    nprimes = 0;
    for (int p = n + 1; p < 2 * n; ++p) {
        if (is_prime_int(p)) primes[nprimes++] = p;
    }
    if (nprimes > 63) {
        std::cerr << "too many primes (" << nprimes << ")\n";
        std::exit(2);
    }
    for (int i = 0; i < nprimes; ++i) {
        int p = primes[i];
        magic[p] = (u64)(((u128)1 << 64) / (u64)p);
        for (int b = 1; b < p; ++b) invtab[p][b] = modinv(b, p);
        for (int g = 1; g < p; ++g) {
            Pattern &pt = pat[p][g];
            std::memset(pt.words, 0, sizeof(pt.words));
            std::memset(pt.mask, 0, sizeof(pt.mask));
            for (int b = 0; b < p; ++b) pt.mask[b >> 6] |= 1ULL << (b & 63);
            int x = 0;
            for (int j = 0; j < n; ++j) {
                pt.words[x >> 6] |= 1ULL << (x & 63);
                x += g;
                if (x >= p) x -= p;
            }
            // duplicate low p bits at offset p for rotation extraction
            for (int b = 0; b < p; ++b) {
                if ((pt.words[b >> 6] >> (b & 63)) & 1ULL)
                    pt.words[(b + p) >> 6] |= 1ULL << ((b + p) & 63);
            }
        }
    }
}

// Extract rotated complement: allowed t in [0,p-1] whose forbidden bit is 0.
static inline void allowed_mask(int p, int a, int b, u64 out[WORDS]) {
    int g = invtab[p][b];
    const Pattern &pt = pat[p][g];
    int shift = (int)(((long long)(1 - a) * g) % p);
    if (shift < 0) shift += p;
    int offset = (p - shift) % p;  // result[t] = forbidden_base[(t + offset) mod p]
    int word_shift = offset >> 6, bit_shift = offset & 63;
    for (int w = 0; w < WORDS; ++w) {
        u64 lo = 0;
        if (word_shift + w < WORDS) lo = pt.words[word_shift + w] >> bit_shift;
        if (bit_shift && word_shift + w + 1 < WORDS)
            lo |= pt.words[word_shift + w + 1] << (64 - bit_shift);
        out[w] = ~lo & pt.mask[w];
    }
}

static inline bool valid_residue(u128 N) {
    if (N <= (u128)(2 * n_global)) return false;
    for (int i = 0; i < nprimes; ++i) {
        int r = (int)mod128_fast(N, primes[i]);
        if (r >= 1 && r <= n_global) return false;
    }
    return true;
}

static std::string u128_str(u128 v);

static void dfs(u128 lower, u128 mod, u64 mask) {
    ++nodes_global;
    if ((nodes_global & ((1ULL << 26) - 1)) == 0 && std::getenv("SOLVER_PROGRESS")) {
        std::string bs = u128_str(best_global);
        std::fprintf(stderr, "nodes=%llu best=%s\n",
                     (unsigned long long)nodes_global, bs.c_str());
    }
    if (lower >= best_global) return;
    int chosen = -1;
    int chosen_a = 0;
    for (int i = 0; i < nprimes; ++i) {
        if (mask >> i & 1ULL) continue;
        int r = (int)mod128_fast(lower, primes[i]);
        if (r >= 1 && r <= n_global) { chosen = i; chosen_a = r; break; }
    }
    if (chosen < 0) {
        if (lower < best_global) {
            best_global = lower;
            if (stopped_global && best_global <= stop_at_global) stopped_global = true;
        }
        return;
    }
    if (mod >= best_global - lower) return;  // no t>=1 can stay below best
    int p = primes[chosen];
    int b = (int)mod128_fast(mod, p);
    u64 amask[WORDS];
    allowed_mask(p, chosen_a, b, amask);
    u128 child_mod = mod * (u128)p;
    u64 child_mask = mask | (1ULL << chosen);
    for (int w = 0; w < WORDS && !stopped_global; ++w) {
        u64 word = amask[w];
        while (word) {
            unsigned bit = (unsigned)__builtin_ctzll(word);
            word &= word - 1;
            u64 t = (u64)(w * 64) + bit;
            u128 child_lower = lower + mod * (u128)t;
            if (child_lower >= best_global) return;
            dfs(child_lower, child_mod, child_mask);
            if (stopped_global) return;
        }
    }
}

struct RangeResult {
    u128 value;  // 0 if none
    u64 nodes;
    double seconds;
};

static RangeResult solve_range(u128 floor_val, u128 upper) {
    if (upper > (u128)1e35) {
        std::cerr << "upper exceeds safe 128-bit search limit 1e35\n";
        std::exit(2);
    }
    nodes_global = 0;
    stopped_global = false;
    stop_at_global = ~((u128)0);
    best_global = upper;  // upper is an exclusive bound
    auto start = std::chrono::steady_clock::now();
    dfs(floor_val + 1, 1, 0);
    double secs = std::chrono::duration<double>(std::chrono::steady_clock::now() - start).count();
    u128 ans = (best_global < upper) ? best_global : 0;
    if (ans && !valid_residue(ans)) {
        std::cerr << "INTERNAL ERROR: invalid answer " << u128_str(ans) << "\n";
        std::exit(3);
    }
    return {ans, nodes_global, secs};
}

static std::string u128_str(u128 v) {
    if (v == 0) return "0";
    std::string s;
    while (v) { s.push_back(char('0' + (int)(v % 10))); v /= 10; }
    std::reverse(s.begin(), s.end());
    return s;
}

static u128 parse_u128(const char *text) {
    u128 v = 0;
    for (const char *c = text; *c; ++c) {
        if (*c < '0' || *c > '9') { std::cerr << "bad integer: " << text << "\n"; std::exit(2); }
        v = v * 10 + (u64)(*c - '0');
    }
    return v;
}

int main(int argc, char **argv) {
    if (argc < 3) {
        std::cerr << "usage:\n"
                  << "  solver N FLOOR UPPER_EXCLUSIVE [first]   exact minimum in (FLOOR, UPPER)\n"
                  << "  solver N FLOOR UPPER_EXCLUSIVE range A B  min in (A, B], or NONE\n"
                  << "  solver N check VALUE [VALUE...]          residue validity checks\n";
        return 2;
    }
    int n = std::atoi(argv[1]);
    if (n < 1 || n > MAXN / 2) { std::cerr << "N out of range\n"; return 2; }
    init(n);
    std::string mode = argv[2];
    if (mode == "check") {
        for (int i = 3; i < argc; ++i) {
            u128 v = parse_u128(argv[i]);
            std::printf("%s %d\n", argv[i], valid_residue(v) ? 1 : 0);
        }
        return 0;
    }
    u128 floor_val = parse_u128(argv[2]);
    u128 upper = parse_u128(argv[3]);
    if (argc >= 5 && std::string(argv[4]) == "range") {
        u128 A = parse_u128(argv[5]);
        u128 B = parse_u128(argv[6]);
        RangeResult r = solve_range(A, B + 1);
        if (r.value) std::printf("FOUND %s %llu %.6f\n",
                                 u128_str(r.value).c_str(),
                                 (unsigned long long)r.nodes, r.seconds);
        else std::printf("NONE %llu %.6f\n",
                         (unsigned long long)r.nodes, r.seconds);
        return 0;
    }
    RangeResult r = solve_range(floor_val, upper);
    if (r.value) std::printf("%s %llu %.6f\n",
                             u128_str(r.value).c_str(),
                             (unsigned long long)r.nodes, r.seconds);
    else std::printf("NONE %llu %.6f\n",
                     (unsigned long long)r.nodes, r.seconds);
    return 0;
}
