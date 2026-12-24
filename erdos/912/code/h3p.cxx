// Exact h(n) = number of distinct exponents in the prime factorization of n!
// for n = 1..250,000,000,000, computed in two independent parallel segments.
//
// Exact identity used (isolation lemma; see README.md):
//   For n >= 4, T = floor(sqrt(n+1)):
//     h(n) = pi(T) + #{k >= 1 : exists prime p > T with floor(n/p) = k}.
//   Every prime q <= T has an exponent unique to q in n!, strictly larger than
//   every exponent of a prime > T; and v_p(n!) = floor(n/p) for p > T.
//
// Segment 2 starts at n = X+1 with an independently initialized state at n = X
// using exact Lehmer prime counting plus a segmented sieve (no dependence on
// segment 1's incremental state). This makes the two segments independent
// checks of one another at the junction.
//
// Compile: g++ -O3 -DNDEBUG -std=c++17 -march=native -o h3p h3p.cxx -pthread
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <thread>
#include <unordered_map>
#include <vector>

static constexpr uint32_t B = 500000;
static constexpr uint64_t NMAX = (uint64_t)B * B; // 250,000,000,000
#ifndef SPLIT_OVERRIDE
static constexpr uint64_t SPLIT = 125000000000ULL;
#else
static constexpr uint64_t SPLIT = SPLIT_OVERRIDE;
#endif
static constexpr uint32_t BS = 1u << 16;
static constexpr uint64_t SIEVE_LIMIT = 100000000ULL;

struct PrimeTable {
    std::vector<uint32_t> primes;
    std::vector<uint32_t> pi;
    std::vector<uint8_t> isp;
    std::vector<uint64_t> magic;
    PrimeTable() : pi(B + 1, 0), isp(B + 1, 0), magic(B + 1, 0) {
        std::vector<uint8_t> comp(B + 1, 0);
        for (uint32_t i = 2; i <= B; ++i) {
            if (!comp[i]) {
                primes.push_back(i);
                isp[i] = 1;
                if ((uint64_t)i * i <= B)
                    for (uint64_t j = (uint64_t)i * i; j <= B; j += i) comp[j] = 1;
            }
            pi[i] = pi[i - 1] + isp[i];
        }
        for (uint32_t p : primes) {
            unsigned __int128 two64 = (unsigned __int128)1 << 64;
            magic[p] = (uint64_t)(two64 / p) + 1;
        }
    }
    static inline uint64_t div_exact(uint64_t v, uint64_t p, uint64_t m) {
        uint64_t q = (uint64_t)(((unsigned __int128)v * m) >> 64);
        if (q * p > v) --q;
        return q;
    }
};

// ---------- Lehmer pi(x), used only for state initialization ----------
static std::unordered_map<uint64_t, uint64_t> phi_cache;
static std::vector<uint32_t> lehmer_primes; // 1-based
static uint32_t lehmer_pi_small[1000001];

static void init_lehmer() {
    lehmer_primes.assign(1, 0);
    std::vector<uint8_t> comp(1000001, 0);
    for (uint32_t i = 2; i <= 1000000; ++i) {
        if (!comp[i]) {
            lehmer_primes.push_back(i);
            if ((uint64_t)i * i <= 1000000)
                for (uint64_t j = (uint64_t)i * i; j <= 1000000; j += i) comp[j] = 1;
        }
        lehmer_pi_small[i] = lehmer_pi_small[i - 1] + (comp[i] ? 0 : 1);
    }
}
static uint64_t pi_lehmer(uint64_t x);
static uint32_t pi_up_to(uint32_t x) {
    if (x <= 1000000) return lehmer_pi_small[x];
    return (uint32_t)pi_lehmer(x);
}
static uint64_t phi(uint64_t x, uint32_t a) {
    if (a == 0) return x;
    if (a == 1) return x - x / 2;
    uint64_t key = ((uint64_t)a << 44) | x;
    auto it = phi_cache.find(key);
    if (it != phi_cache.end()) return it->second;
    uint64_t r = phi(x, a - 1) - phi(x / lehmer_primes[a], a - 1);
    if (phi_cache.size() < 8000000) phi_cache.emplace(key, r);
    return r;
}
static uint64_t pi_lehmer(uint64_t x) {
    if (x <= 1000000) return lehmer_pi_small[x];
    uint64_t rt4 = (uint64_t)std::sqrt(std::sqrt((long double)x));
    while ((rt4 + 1) * (rt4 + 1) * (rt4 + 1) * (rt4 + 1) <= x) ++rt4;
    while (rt4 * rt4 * rt4 * rt4 > x) --rt4;
    uint64_t rt2 = (uint64_t)std::sqrt((long double)x);
    while ((rt2 + 1) * (rt2 + 1) <= x) ++rt2;
    while (rt2 * rt2 > x) --rt2;
    uint64_t rt3 = (uint64_t)std::cbrt((long double)x);
    while ((rt3 + 1) * (rt3 + 1) * (rt3 + 1) <= x) ++rt3;
    while (rt3 * rt3 * rt3 > x) --rt3;
    uint32_t a = pi_up_to((uint32_t)rt4), b = pi_up_to((uint32_t)rt2), c = pi_up_to((uint32_t)rt3);
    uint64_t sum = phi(x, a) + ((uint64_t)(b + a - 2) * (b - a + 1)) / 2;
    for (uint32_t i = a + 1; i <= b; ++i) {
        uint64_t w = x / lehmer_primes[i];
        sum -= pi_lehmer(w);
        if (i <= c) {
            uint32_t lim = pi_up_to((uint32_t)std::sqrt((long double)w));
            for (uint32_t j = i; j <= lim; ++j)
                sum -= pi_lehmer(w / lehmer_primes[j]) - (j - 1);
        }
    }
    return sum;
}

static inline uint32_t isqrt_u64(uint64_t x) {
    uint32_t r = (uint32_t)std::sqrt((long double)x);
    while ((uint64_t)(r + 1) * (r + 1) <= x) ++r;
    while ((uint64_t)r * r > x) --r;
    return r;
}

struct State {
    std::vector<uint32_t> freqL;
    uint32_t distinctL = 0;
    uint32_t T = 2;
    State() : freqL(B + 2, 0) {}
    inline void incL(uint32_t k) { if (++freqL[k] == 1) ++distinctL; }
    inline void decL(uint32_t k) { if (--freqL[k] == 0) --distinctL; }
};

// Independently initialize the state at n0 using Lehmer pi + segmented sieve.
static void init_state_at(State& st, const PrimeTable& pt, uint64_t n0) {
    st.T = isqrt_u64(n0 + 1);
    uint64_t K0 = std::max<uint64_t>(1, n0 / SIEVE_LIMIT);
    // k < K0: intervals (n0/(k+1), n0/k] lie entirely above SIEVE_LIMIT > T
    for (uint64_t k = 1; k < K0; ++k) {
        uint32_t c = (uint32_t)(pi_lehmer(n0 / k) - pi_lehmer(n0 / (k + 1)));
        st.freqL[k] = c;
        if (c) ++st.distinctL;
    }
    // primes p in (T, n0/K0]: k = floor(n0/p) >= K0
    uint64_t xhi = n0 / K0;
    if (xhi > st.T) {
        uint32_t base = isqrt_u64(xhi) + 1;
        std::vector<uint32_t> bp;
        std::vector<uint8_t> comp(base + 1, 0);
        for (uint32_t i = 2; i <= base; ++i) {
            if (!comp[i]) {
                bp.push_back(i);
                if ((uint64_t)i * i <= base)
                    for (uint64_t j = (uint64_t)i * i; j <= base; j += i) comp[j] = 1;
            }
        }
        const uint64_t SEG = 1u << 20;
        std::vector<uint8_t> mark(SEG);
        for (uint64_t s = (uint64_t)st.T + 1; s <= xhi; s += SEG) {
            uint64_t e = std::min(s + SEG - 1, xhi);
            uint32_t len = (uint32_t)(e - s + 1);
            memset(mark.data(), 0, len);
            for (uint32_t p : bp) {
                uint64_t ps = std::max<uint64_t>((uint64_t)p * p, ((s + p - 1) / p) * p);
                for (uint64_t j = ps; j <= e; j += p) mark[j - s] = 1;
            }
            for (uint64_t j = s; j <= e; ++j)
                if (!mark[j - s]) {
                    uint32_t k = (uint32_t)(n0 / j);
                    if (st.freqL[k]++ == 0) ++st.distinctL;
                }
        }
    }
    fprintf(stderr, "init_state_at n0=%llu T=%u K0=%llu xhi=%llu distinctL=%u pi(T)=%u h=%u\n",
            (unsigned long long)n0, st.T, (unsigned long long)K0, (unsigned long long)xhi,
            st.distinctL, pt.pi[st.T], pt.pi[st.T] + st.distinctL);
}

struct Block {
    uint64_t lo = 0, hi = 0;
    uint32_t nb = 0;
    uint64_t rem[BS];
    Block() {}
};

static void sieve_block(Block& blk, const PrimeTable& pt) {
    uint64_t lo = blk.lo, hi = blk.hi;
    uint32_t nb = (uint32_t)(hi - lo + 1);
    blk.nb = nb;
    for (uint32_t i = 0; i < nb; ++i) blk.rem[i] = lo + i;
    uint32_t sq = isqrt_u64(hi);
    for (uint32_t p : pt.primes) {
        if (p > sq) break;
        uint64_t m = pt.magic[p];
        uint64_t start = (p * p > lo) ? p * p : lo;
        uint64_t j = ((start + p - 1) / p) * p;
        for (; j <= hi; j += p) {
            uint32_t idx = (uint32_t)(j - lo);
            uint64_t v = blk.rem[idx];
            uint64_t q = PrimeTable::div_exact(v, p, m);
            if (q * p != v) continue;
            v = q;
            for (;;) {
                q = PrimeTable::div_exact(v, p, m);
                if (q * p != v) break;
                v = q;
            }
            blk.rem[idx] = v;
        }
    }
}

struct Stats {
    uint64_t sum_h = 0, steps = 0, moves = 0, d_up = 0, d_dn = 0;
    uint32_t max_h = 0;
    uint64_t max_n = 0;
    std::vector<std::pair<uint64_t, uint32_t>> records;
    std::vector<std::string> events;
    uint64_t dec_run_len = 0, dec_run_start = 0;
    std::vector<uint32_t> dec_run_vals;
    uint32_t prev_h = 0;
    Stats() { records.reserve(4096); }
    void push(uint64_t n, uint32_t h) {
        if (steps > 0) {
            if (h > max_h) { max_h = h; max_n = n; records.push_back({n, h}); }
            if (h > prev_h) { ++d_up; ++moves; dec_run_len = 0; dec_run_vals.clear(); }
            else if (h < prev_h) {
                ++d_dn; ++moves;
                if (dec_run_len == 0) { dec_run_start = n - 1; dec_run_vals.clear(); dec_run_vals.push_back(prev_h); }
                ++dec_run_len;
                dec_run_vals.push_back(h);
                if (dec_run_len >= 8) {
                    char buf[1024];
                    int off = snprintf(buf, sizeof(buf), "RUN len=%llu start=%llu end=%llu values=",
                                       (unsigned long long)dec_run_len, (unsigned long long)dec_run_start,
                                       (unsigned long long)n);
                    for (uint32_t v : dec_run_vals)
                        off += snprintf(buf + off, sizeof(buf) - off, "%u,", v);
                    events.emplace_back(buf);
                }
            } else { dec_run_len = 0; dec_run_vals.clear(); }
        } else {
            max_h = h; max_n = n; records.push_back({n, h});
        }
        prev_h = h;
        ++steps;
        sum_h += h;
    }
};

static const std::vector<uint64_t> CHECKPOINTS = {
    100000000ULL, 100000001ULL, 110000000ULL, 120000000ULL,
    1000000000ULL,
    1784800611ULL,1784800612ULL,1784800613ULL,1784800614ULL,1784800615ULL,
    1784800616ULL,1784800617ULL,1784800618ULL,1784800619ULL,
    10000000000ULL, 100000000000ULL, 110000000000ULL, 120000000000ULL,
    125000000000ULL, 130000000000ULL, 140000000000ULL, 150000000000ULL,
    160000000000ULL, 165000000000ULL,
    165493254305ULL,165493254306ULL,165493254307ULL,165493254308ULL,
    165493254309ULL,165493254310ULL,165493254311ULL,165493254312ULL,
    165493254313ULL,165493254314ULL,
    175000000000ULL, 180000000000ULL, 190000000000ULL, 200000000000ULL,
    210000000000ULL, 225000000000ULL, 240000000000ULL, 250000000000ULL
};

static void apply_block(State& st, const Block& blk, const PrimeTable& pt, Stats& stats,
                        FILE* cp_out, uint64_t& cp_idx, uint64_t& checked_oeis, const int32_t* oeis,
                        uint64_t m_start) {
    for (uint32_t i = 0; i < blk.nb; ++i) {
        uint64_t m = blk.lo + i;
        uint64_t n = m - 1;
        if (m <= 3 && m_start == 1) {
            uint32_t h0 = (m == 1) ? 0u : 1u;
            if (checked_oeis < 10000) {
                if (h0 != (uint32_t)oeis[m]) { fprintf(stderr, "OEIS MISMATCH n=%llu\n", (unsigned long long)m); exit(3); }
                ++checked_oeis;
            }
            stats.push(m, h0);
            continue;
        }
        uint32_t Tnew = st.T;
        while ((uint64_t)(Tnew + 1) * (Tnew + 1) <= m + 1) ++Tnew;
        if (Tnew > st.T) {
            if (pt.isp[Tnew]) st.decL(Tnew - 1);
            st.T = Tnew;
        }
        uint64_t Q = blk.rem[i];
        if (Q > Tnew) {
            uint32_t k_old = (uint32_t)(n / Q);
            if (k_old >= 1) st.decL(k_old);
            st.incL(k_old + 1);
        }
        uint32_t h = pt.pi[st.T] + st.distinctL;
        if (checked_oeis < 10000 && m <= 10000) {
            if (h != (uint32_t)oeis[m]) {
                fprintf(stderr, "OEIS MISMATCH n=%llu h=%u oeis=%d T=%u dL=%u Q=%llu\n",
                        (unsigned long long)m, h, oeis[m], st.T, st.distinctL, (unsigned long long)Q);
                exit(3);
            }
            ++checked_oeis;
        }
        if (cp_idx < CHECKPOINTS.size() && m == CHECKPOINTS[cp_idx]) {
            long double L = std::sqrt((long double)m / std::log((long double)m));
            fprintf(cp_out, "%llu %u %.9Lf\n", (unsigned long long)m, h, (long double)h / L);
            fflush(cp_out);
            ++cp_idx;
        }
        stats.push(m, h);
    }
}

static void run_segment(uint64_t m_start, uint64_t limit, const char* tag,
                        const std::vector<int32_t>& oeis, const char* outdir) {
    PrimeTable pt;
    State st;
    if (m_start == 1) {
        st.T = 2;
        st.incL(1); // state at n = 4
    } else {
        init_state_at(st, pt, m_start - 1);
    }
    FILE* cp_out = fopen((std::string(outdir) + "/checkpoints_" + tag + ".csv").c_str(), "w");
    fprintf(cp_out, "n,h(n),c_n\n");
    FILE* ev_out = fopen((std::string(outdir) + "/runs_" + tag + ".txt").c_str(), "w");
    FILE* log = fopen((std::string(outdir) + "/run_" + tag + ".log").c_str(), "w");
    Stats stats;
    uint64_t checked_oeis = 0, cp_idx = 0;
    while (cp_idx < CHECKPOINTS.size() && CHECKPOINTS[cp_idx] < m_start) ++cp_idx;
    Block* blk = new Block();
    auto t0 = std::chrono::steady_clock::now();
    uint64_t done = m_start ? m_start - 1 : 0;
    double tsieve = 0, tapply = 0;
    for (uint64_t mlo = m_start; mlo <= limit; mlo += BS) {
        uint64_t mhi = std::min(mlo + BS - 1, limit);
        blk->lo = mlo; blk->hi = mhi;
        auto ta = std::chrono::steady_clock::now();
        sieve_block(*blk, pt);
        auto tb = std::chrono::steady_clock::now();
        apply_block(st, *blk, pt, stats, cp_out, cp_idx, checked_oeis, oeis.data(), m_start);
        auto tc = std::chrono::steady_clock::now();
        tsieve += std::chrono::duration<double>(tb - ta).count();
        tapply += std::chrono::duration<double>(tc - tb).count();
        done = mhi;
        if (((mlo - m_start) / BS) % 4096 == 0) {
            double sec = std::chrono::duration<double>(tc - t0).count();
            fprintf(log, "n=%llu t=%.1fs rate=%.2fM/s h=%u T=%u dL=%u\n",
                    (unsigned long long)done, sec, (double)done / sec / 1e6,
                    stats.prev_h, st.T, st.distinctL);
            fprintf(stderr, "[%s] n=%llu t=%.1fs rate=%.2fM/s h=%u\n", tag,
                    (unsigned long long)done, sec, (double)done / sec / 1e6, stats.prev_h);
            fprintf(log, "max_h=%u at %llu records=%zu moves=%llu sum_h=%llu runs_ge8=%zu\n",
                    stats.max_h, (unsigned long long)stats.max_n, stats.records.size(),
                    (unsigned long long)stats.moves, (unsigned long long)stats.sum_h,
                    stats.events.size());
            fflush(log);
        }
    }
    double sec = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
    fprintf(cp_out, "# steps=%llu time_s=%.3f moves=%llu sum_h=%llu\n",
            (unsigned long long)stats.steps, sec, (unsigned long long)stats.moves,
            (unsigned long long)stats.sum_h);
    fclose(cp_out);
    for (auto& s : stats.events) fprintf(ev_out, "%s\n", s.c_str());
    fclose(ev_out);
    FILE* rf = fopen((std::string(outdir) + "/records_" + tag + ".csv").c_str(), "w");
    fprintf(rf, "n,h(n)\n");
    for (auto& r : stats.records) fprintf(rf, "%llu %u\n", (unsigned long long)r.first, r.second);
    fclose(rf);
    FILE* sf = fopen((std::string(outdir) + "/summary_" + tag + ".txt").c_str(), "w");
    fprintf(sf, "start=%llu end=%llu\n", (unsigned long long)m_start, (unsigned long long)done);
    fprintf(sf, "time_s=%.3f\n", sec);
    fprintf(sf, "sieve_s=%.3f apply_s=%.3f\n", tsieve, tapply);
    fprintf(sf, "steps=%llu\n", (unsigned long long)stats.steps);
    fprintf(sf, "oeis_terms_verified=%llu\n", (unsigned long long)checked_oeis);
    fprintf(sf, "sum_h=%llu\n", (unsigned long long)stats.sum_h);
    fprintf(sf, "moves=%llu\n", (unsigned long long)stats.moves);
    fprintf(sf, "up_steps=%llu\n", (unsigned long long)stats.d_up);
    fprintf(sf, "down_steps=%llu\n", (unsigned long long)stats.d_dn);
    fprintf(sf, "max_h=%u at n=%llu\n", stats.max_h, (unsigned long long)stats.max_n);
    fprintf(sf, "records=%zu\n", stats.records.size());
    fprintf(sf, "runs_ge8=%zu\n", stats.events.size());
    fclose(sf);
    fclose(log);
    delete blk;
    fprintf(stderr, "[%s] DONE n=%llu time=%.2fs max_h=%u at %llu moves=%llu oeis=%llu\n",
            tag, (unsigned long long)done, sec, stats.max_h, (unsigned long long)stats.max_n,
            (unsigned long long)stats.moves, (unsigned long long)checked_oeis);
}

int main(int argc, char** argv) {
    uint64_t limit = argc > 1 ? strtoull(argv[1], nullptr, 10) : NMAX;
    const char* outdir = argc > 2 ? argv[2] : "/home/alexis/Documentos/git/General/erdos/912/results";
    if (limit > NMAX || limit <= SPLIT + 1) { fprintf(stderr, "limit must be in (%llu, %llu]\n",
        (unsigned long long)SPLIT, (unsigned long long)NMAX); return 2; }
    std::vector<int32_t> oeis(10001, -1);
    {
        FILE* f = fopen((std::string(outdir) + "/A071626_bfile.txt").c_str(), "r");
        if (!f) { fprintf(stderr, "missing OEIS b-file\n"); return 2; }
        unsigned long long idx, val;
        while (fscanf(f, "%llu %llu", &idx, &val) == 2) if (idx <= 10000) oeis[idx] = (int32_t)val;
        fclose(f);
        for (int i = 1; i <= 10000; ++i) if (oeis[i] < 0) return 2;
    }
    init_lehmer();
    if (argc > 3 && std::string(argv[3]) == "pionly") {
        printf("pi=%llu\n", (unsigned long long)pi_lehmer(strtoull(argv[4], nullptr, 10)));
        return 0;
    }
    fprintf(stderr, "Lehmer pi(1e11)=%llu, starting 2 segments (split=%llu, limit=%llu)\n",
            (unsigned long long)pi_lehmer(100000000000ULL), (unsigned long long)SPLIT,
            (unsigned long long)limit);
    std::thread tA(run_segment, 1ULL, SPLIT, "A", std::cref(oeis), outdir);
    std::thread tB(run_segment, SPLIT + 1, limit, "B", std::cref(oeis), outdir);
    tA.join();
    tB.join();
    return 0;
}
