// Exact h(n) = number of distinct exponents in the prime factorization of n!.
// Uses the isolation lemma (Erdos problem 912 / erdosproblemaday.com Nov 10 2026):
//   For n >= 4, let T = floor(sqrt(n+1)). Every prime q <= T is the unique prime
//   with exponent v_q(n!) in n!, and those exponents all exceed the exponents of
//   primes > T. Every prime p > T satisfies v_p(n!) = floor(n/p).
// Hence  h(n) = pi(T) + #{k >= 1 : exists prime p > T with floor(n/p) = k}.
//
// The second term is maintained incrementally in freqL[k] = #{p in (T,n] :
// floor(n/p) = k}. Going from n to n+1, only the unique prime factor Q > T of
// n+1 (if any) changes its k, plus the rare increment of T.
//
// Compile: g++ -O3 -DNDEBUG -std=c++17 -march=native -o h3 h3.cxx
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>

static constexpr uint32_t B = 500000;
static constexpr uint64_t NMAX = (uint64_t)B * B; // 250,000,000,000
static constexpr uint32_t BS = 1u << 16;          // 65536

struct PrimeTable {
    std::vector<uint32_t> primes;
    std::vector<uint32_t> pi;   // pi[x] for x <= B
    std::vector<uint8_t> isp;   // primality for x <= B
    std::vector<uint64_t> magic; // ceil(2^64/p) for fast exact division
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
    // exact quotient of v by prime p when p | v (else result unspecified)
    static inline uint64_t div_exact(uint64_t v, uint64_t p, uint64_t m) {
        uint64_t q = (uint64_t)(((unsigned __int128)v * m) >> 64);
        if (q * p > v) --q;
        return q;
    }
};

struct State {
    std::vector<uint32_t> freqL; // size B+2
    uint32_t distinctL = 0;
    uint32_t T = 2;
    State() : freqL(B + 2, 0) {}
    inline void incL(uint32_t k) { if (++freqL[k] == 1) ++distinctL; }
    inline void decL(uint32_t k) { if (--freqL[k] == 0) --distinctL; }
};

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
    uint32_t sq = (uint32_t)std::sqrt((long double)hi);
    while ((uint64_t)(sq + 1) * (sq + 1) <= hi) ++sq;
    while ((uint64_t)sq * sq > hi) --sq;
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
    1000000000ULL,
    1784800611ULL,1784800612ULL,1784800613ULL,1784800614ULL,1784800615ULL,
    1784800616ULL,1784800617ULL,1784800618ULL,1784800619ULL,
    10000000000ULL, 100000000000ULL, 120000000000ULL, 150000000000ULL,
    165000000000ULL,
    165493254305ULL,165493254306ULL,165493254307ULL,165493254308ULL,
    165493254309ULL,165493254310ULL,165493254311ULL,165493254312ULL,
    165493254313ULL,165493254314ULL,
    175000000000ULL, 180000000000ULL, 200000000000ULL, 225000000000ULL, 250000000000ULL
};

static inline uint32_t isqrt(uint64_t x) {
    uint32_t r = (uint32_t)std::sqrt((long double)x);
    while ((uint64_t)(r + 1) * (r + 1) <= x) ++r;
    while ((uint64_t)r * r > x) --r;
    return r;
}

static void apply_block(State& st, const Block& blk, const PrimeTable& pt, Stats& stats,
                        FILE* cp_out, uint64_t& cp_idx, uint64_t& checked_oeis, const int32_t* oeis) {
    for (uint32_t i = 0; i < blk.nb; ++i) {
        uint64_t m = blk.lo + i;     // n + 1
        uint64_t n = m - 1;          // current n
        if (m <= 3) {
            uint32_t h0 = (m == 1) ? 0u : 1u;
            if (checked_oeis < 10000) {
                if (h0 != (uint32_t)oeis[m]) {
                    fprintf(stderr, "OEIS MISMATCH n=%llu h=%u oeis=%d\n",
                            (unsigned long long)m, h0, oeis[m]);
                    exit(3);
                }
                ++checked_oeis;
            }
            stats.push(m, h0);
            continue;
        }
        uint32_t Tnew = st.T;
        while ((uint64_t)(Tnew + 1) * (Tnew + 1) <= m + 1) ++Tnew;
        if (Tnew > st.T) {
            // m = Tnew^2 exactly, so its prime factors are <= Tnew; no Q > Tnew.
            // If Tnew is prime, it moves from freqL to the isolated set.
            if (pt.isp[Tnew]) st.decL(Tnew - 1);
            st.T = Tnew;
        }
        uint64_t Q = blk.rem[i]; // largest prime factor of m if > sqrt(m), else 1
        if (Q > Tnew) {
            uint32_t k_old = (uint32_t)(n / Q);
            if (k_old >= 1) st.decL(k_old);
            st.incL(k_old + 1);
        }
        uint32_t h = pt.pi[st.T] + st.distinctL;
        if (checked_oeis < 10000) {
            if (h != (uint32_t)oeis[m]) {
                fprintf(stderr, "OEIS MISMATCH n=%llu h=%u oeis=%d T=%u dL=%u Q=%llu\n",
                        (unsigned long long)m, h, oeis[m], st.T, st.distinctL,
                        (unsigned long long)Q);
                exit(3);
            }
            ++checked_oeis;
        }
        if (cp_idx < CHECKPOINTS.size() && m == CHECKPOINTS[cp_idx]) {
            long double L = std::sqrt((long double)m / std::log((long double)m));
            fprintf(cp_out, "%llu %u %.9Lf\n", (unsigned long long)m, h, (long double)h / L);
            ++cp_idx;
        }
        stats.push(m, h);
    }
}

int main(int argc, char** argv) {
    uint64_t limit = argc > 1 ? strtoull(argv[1], nullptr, 10) : NMAX;
    if (limit > NMAX || limit < 1) { fprintf(stderr, "limit must be in [1, %llu]\n", (unsigned long long)NMAX); return 2; }
    const char* outdir = argc > 2 ? argv[2] : "/home/alexis/Documentos/git/General/erdos/912/results";
    PrimeTable pt;
    fprintf(stderr, "base primes <= %u: %zu, N=%llu\n", B, pt.primes.size(), (unsigned long long)limit);

    std::vector<int32_t> oeis(10001, -1);
    {
        std::string p = std::string(outdir) + "/A071626_bfile.txt";
        FILE* f = fopen(p.c_str(), "r");
        if (!f) { fprintf(stderr, "missing OEIS b-file %s\n", p.c_str()); return 2; }
        unsigned long long idx, val;
        while (fscanf(f, "%llu %llu", &idx, &val) == 2) if (idx <= 10000) oeis[idx] = (int32_t)val;
        fclose(f);
        for (int i = 1; i <= 10000; ++i) if (oeis[i] < 0) { fprintf(stderr, "bad OEIS b-file\n"); return 2; }
    }

    FILE* cp_out = fopen((std::string(outdir) + "/checkpoints.csv").c_str(), "w");
    fprintf(cp_out, "n,h(n),c_n\n");
    FILE* ev_out = fopen((std::string(outdir) + "/decreasing_runs.txt").c_str(), "w");

    State st;
    // Initialize at n=4: T=floor(sqrt(5))=2, primes p in (2,4] with floor(4/p)=k
    // => p=3, k=1.
    st.T = 2;
    st.incL(1);
    Stats stats;
    uint64_t checked_oeis = 0, cp_idx = 0;
    Block* blk = new Block();
    auto t0 = std::chrono::steady_clock::now();
    uint64_t done = 1;
    double tsieve = 0, tapply = 0;
    for (uint64_t mlo = 1; mlo <= limit; mlo += BS) {
        uint64_t mhi = std::min(mlo + BS - 1, limit);
        blk->lo = mlo; blk->hi = mhi;
        auto ta = std::chrono::steady_clock::now();
        sieve_block(*blk, pt);
        auto tb = std::chrono::steady_clock::now();
        apply_block(st, *blk, pt, stats, cp_out, cp_idx, checked_oeis, oeis.data());
        auto tc = std::chrono::steady_clock::now();
        tsieve += std::chrono::duration<double>(tb - ta).count();
        tapply += std::chrono::duration<double>(tc - tb).count();
        done = mhi;
        if (((mlo - 1) / BS) % 4096 == 0) {
            double sec = std::chrono::duration<double>(tc - t0).count();
            fprintf(stderr, "n=%llu (%.2f%%) t=%.1fs rate=%.2fM/s h=%u T=%u dL=%u\n",
                    (unsigned long long)done, 100.0 * (double)done / (double)limit, sec,
                    (double)done / sec / 1e6, stats.prev_h, st.T, st.distinctL);
        }
    }
    double sec = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
    fprintf(cp_out, "# steps=%llu time_s=%.3f moves=%llu sum_h=%llu\n",
            (unsigned long long)stats.steps, sec, (unsigned long long)stats.moves,
            (unsigned long long)stats.sum_h);
    fclose(cp_out);
    for (auto& s : stats.events) fprintf(ev_out, "%s\n", s.c_str());
    fclose(ev_out);

    FILE* rf = fopen((std::string(outdir) + "/records.csv").c_str(), "w");
    fprintf(rf, "n,h(n)\n");
    for (auto& r : stats.records) fprintf(rf, "%llu %u\n", (unsigned long long)r.first, r.second);
    fclose(rf);

    FILE* sf = fopen((std::string(outdir) + "/summary.txt").c_str(), "w");
    fprintf(sf, "N=%llu\n", (unsigned long long)done);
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
    delete blk;
    fprintf(stderr, "DONE n=%llu time=%.2fs max_h=%u at %llu moves=%llu oeis=%llu\n",
            (unsigned long long)done, sec, stats.max_h, (unsigned long long)stats.max_n,
            (unsigned long long)stats.moves, (unsigned long long)checked_oeis);
    return 0;
}
