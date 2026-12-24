// Heuristic feasible-witness search for Erdős #451 / A386620.
// Finds a small N > floor satisfying all prime-window residue constraints,
// to serve as an upper bound for the exact branch-and-bound proof.
// Compile separately: g++ -O3 -std=c++20 -march=native -o heur heur.cpp

#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <iostream>
#include <queue>
#include <random>
#include <string>
#include <vector>

using u64 = std::uint64_t;
using u128 = unsigned __int128;

static int n_global, nprimes;
static int primes[600];
static u64 magic[600];
static int invtab[600][600];
static u64 forb_base[600][600][16]; // [p][g]: bits (j*g mod p), j=0..n-1, duplicated at +p
static u64 lowmask[600][16];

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
    u64 hi = (u64)(val >> 64), lo = (u64)val;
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
        if (*c < '0' || *c > '9') { std::cerr << "bad integer\n"; std::exit(2); }
        v = v * 10 + (u64)(*c - '0');
    }
    return v;
}

static void init(int n) {
    n_global = n; nprimes = 0;
    for (int p = n + 1; p < 2 * n; ++p) if (is_prime_int(p)) primes[nprimes++] = p;
    for (int i = 0; i < nprimes; ++i) {
        int p = primes[i];
        magic[p] = (u64)(((u128)1 << 64) / (u64)p);
        for (int b = 0; b < 16; ++b) lowmask[p][b] = 0;
        for (int b = 0; b < p; ++b) lowmask[p][b >> 6] |= 1ULL << (b & 63);
        for (int b = 1; b < p; ++b) invtab[p][b] = modinv(b, p);
        for (int g = 1; g < p; ++g) {
            std::memset(forb_base[p][g], 0, sizeof(forb_base[p][g]));
            int x = 0;
            for (int j = 0; j < n; ++j) {
                forb_base[p][g][x >> 6] |= 1ULL << (x & 63);
                x += g; if (x >= p) x -= p;
            }
            for (int b = 0; b < p; ++b)
                if ((forb_base[p][g][b >> 6] >> (b & 63)) & 1ULL)
                    forb_base[p][g][(b + p) >> 6] |= 1ULL << ((b + p) & 63);
        }
    }
}

static inline void allowed_t(int p, int a, int b, u64 out[16]) {
    int g = invtab[p][b];
    int shift = (int)(((long long)(1 - a) * g) % p);
    if (shift < 0) shift += p;
    int offset = (p - shift) % p;
    int ws = offset >> 6, bs = offset & 63;
    for (int w = 0; w < 16; ++w) {
        u64 lo = 0;
        if (ws + w < 16) lo = forb_base[p][g][ws + w] >> bs;
        if (bs && ws + w + 1 < 16) lo |= forb_base[p][g][ws + w + 1] << (64 - bs);
        out[w] = ~lo & lowmask[p][w];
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

struct JumpState { u128 lower, mod; u64 mask; };

// Choose violated prime by mode: 0=smallest p, 1=largest p, 2=smallest p-n, 3=random violated
static int choose_prime(const JumpState &s, int mode, std::mt19937_64 &rng) {
    std::vector<int> cand;
    for (int i = 0; i < nprimes; ++i) {
        if (s.mask >> i & 1ULL) continue;
        int r = (int)mod128_fast(s.lower, primes[i]);
        if (r >= 1 && r <= n_global) cand.push_back(i);
    }
    if (cand.empty()) return -1;
    if (mode == 0) return cand.front();
    if (mode == 1) return cand.back();
    if (mode == 2) {
        int best = cand[0];
        for (int i : cand) if (primes[i] - n_global < primes[best] - n_global) best = i;
        return best;
    }
    return cand[rng() % cand.size()];
}

static u128 greedy_jump(u128 start, int mode, std::mt19937_64 &rng, u128 cap,
                        int choice_mode, u128 &steps) {
    JumpState s{start, 1, 0};
    steps = 0;
    while (s.lower < cap && ++steps < 10000) {
        int idx = choose_prime(s, mode, rng);
        if (idx < 0) return s.lower;
        int p = primes[idx];
        int a = (int)mod128_fast(s.lower, p);
        int b = (int)mod128_fast(s.mod, p);
        u64 am[16]; allowed_t(p, a, b, am);
        std::vector<u64> ts;
        for (int w = 0; w < 16; ++w) {
            u64 word = am[w];
            while (word) {
                unsigned bit = (unsigned)__builtin_ctzll(word);
                word &= word - 1;
                ts.push_back((u64)(w * 64) + bit);
            }
        }
        u64 t = (choice_mode == 0) ? ts.front() : ts[rng() % ts.size()];
        s.lower += s.mod * (u128)t;
        s.mod *= (u128)p;
        s.mask |= (1ULL << idx);
    }
    return 0;
}

// Beam search over CRT states, ranked by (violation count, lower value)
static u128 beam(u128 start, u128 cap, int width, std::mt19937_64 &rng) {
    struct State { u128 lower, mod; u64 mask; int viol; };
    std::vector<State> states{{start, 1, 0, 0}};
    for (int depth = 0; depth <= nprimes + 2; ++depth) {
        std::vector<State> children;
        children.reserve((size_t)states.size() * 120);
        for (const State &s : states) {
            int idx = -1, a = 0;
            for (int i = 0; i < nprimes; ++i) {
                if (s.mask >> i & 1ULL) continue;
                int r = (int)mod128_fast(s.lower, primes[i]);
                if (r >= 1 && r <= n_global) { idx = i; a = r; break; }
            }
            if (idx < 0) {
                if (s.lower > start && s.lower < cap && valid_residue(s.lower)) return s.lower;
                continue;
            }
            int p = primes[idx];
            int b = (int)mod128_fast(s.mod, p);
            u64 am[16]; allowed_t(p, a, b, am);
            u128 cmod = s.mod * (u128)p;
            u64 cmask = s.mask | (1ULL << idx);
            for (int w = 0; w < 16; ++w) {
                u64 word = am[w];
                while (word) {
                    unsigned bit = (unsigned)__builtin_ctzll(word);
                    word &= word - 1;
                    u64 t = (u64)(w * 64) + bit;
                    u128 cl = s.lower + s.mod * (u128)t;
                    if (cl >= cap) continue;
                    int viol = 0;
                    for (int i = 0; i < nprimes; ++i) {
                        if (cmask >> i & 1ULL) continue;
                        int r = (int)mod128_fast(cl, primes[i]);
                        if (r >= 1 && r <= n_global) ++viol;
                    }
                    if (viol == 0) return cl;
                    children.push_back({cl, cmod, cmask, viol});
                }
            }
        }
        if (std::getenv("BEAM_DEBUG")) {
            u128 mn = children.empty() ? 0 : children[0].lower;
            int mv = children.empty() ? -1 : children[0].viol;
            for (const auto &c : children) if (c.lower < mn) mn = c.lower;
            std::fprintf(stderr, "depth=%d states=%zu children=%zu min_viol=%d min_lower=%s\n",
                         depth, states.size(), children.size(), mv, u128_str(mn).c_str());
        }
        if (children.empty()) break;
        if ((int)children.size() > width) {
            int rmode = std::getenv("BEAM_RANK") ? std::atoi(std::getenv("BEAM_RANK")) : 0;
            std::nth_element(children.begin(), children.begin() + width, children.end(),
                [rmode](const State &x, const State &y) {
                    if (rmode == 1) return x.lower < y.lower;
                    if (rmode == 2) return x.viol < y.viol || (x.viol == y.viol && x.lower < y.lower);
                    return (x.viol * 100 + (int)(x.lower % 1000)) < (y.viol * 100 + (int)(y.lower % 1000));
                });
            children.resize(width);
        }
        states = std::move(children);
    }
    return 0;
}

int main(int argc, char **argv) {
    if (argc < 3) {
        std::cerr << "usage: heur N FLOOR [CAP] [WIDTH] [GREEDY_TRIES]\n";
        return 2;
    }
    int n = std::atoi(argv[1]);
    init(n);
    u128 floor_val = parse_u128(argv[2]);
    u128 cap = (argc >= 4) ? parse_u128(argv[3]) : floor_val + (u128)100000000000000000000000ULL;
    int width = (argc >= 5) ? std::atoi(argv[4]) : 1000;
    int tries = (argc >= 6) ? std::atoi(argv[5]) : 20000;
    std::mt19937_64 rng(451);
    u128 best = cap;
    auto started = std::chrono::steady_clock::now();
    for (int t = 0; t < tries; ++t) {
        int mode = t % 4;
        int choice = (t / 4) % 2;
        u128 steps;
        u128 v = greedy_jump(floor_val, mode, rng, best, choice, steps);
        if (v && v < best && v > floor_val) {
            if (!valid_residue(v)) {
                std::cerr << "invalid greedy candidate " << u128_str(v)
                          << " step_mode=" << mode << " choice=" << choice
                          << " steps=" << (unsigned long long)steps << " viol:";
                for (int i = 0; i < nprimes; ++i) {
                    int r = (int)mod128_fast(v, primes[i]);
                    if (r >= 1 && r <= n_global) std::cerr << " " << primes[i] << ":" << r;
                }
                std::cerr << "\n";
                return 3;
            }
            best = v;
            std::printf("greedy %s (try %d mode %d choice %d steps %llu)\n",
                        u128_str(best).c_str(), t, mode, choice, (unsigned long long)steps);
            std::fflush(stdout);
        }
    }
    double tgreedy = std::chrono::duration<double>(std::chrono::steady_clock::now() - started).count();
    std::fprintf(stderr, "greedy done %.3fs best=%s\n", tgreedy, u128_str(best).c_str());
    if (width > 0) {
        u128 v = beam(floor_val, best, width, rng);
        if (v && v < best && v > floor_val) {
            if (!valid_residue(v)) { std::cerr << "invalid beam candidate\n"; return 3; }
            best = v;
            std::printf("beam %s\n", u128_str(best).c_str());
        }
    }
    double secs = std::chrono::duration<double>(std::chrono::steady_clock::now() - started).count();
    std::printf("BEST %s %.3f\n", u128_str(best).c_str(), secs);
    return 0;
}
