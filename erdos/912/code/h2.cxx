// Exact h(n) = number of distinct exponents in the prime factorization of n!,
// for n = 1..NMAX, NMAX = B^2 with B = 500000 (NMAX = 250000000000).
//
// Optimized single-thread engine (L3-resident blocks, packed hash slots).
// State at step n:
//   * for each base prime p <= B: vp[ip] = v_p(n!), and SmallFreq holds the
//     multiplicity of each positive exponent among primes p <= B;
//   * for each prime Q in (B, n]: freqL[k] = #{Q : floor(n/Q) = k}, k >= 1,
//     so v_Q(n!) = floor(n/Q) since n <= B^2 < Q^2;
//   * h(n) = distinctSmall + distinctL - overlap, with overlap possible only
//     for k in [floor(n/(B+1)), floor(n/B)].
// Compile: g++ -O3 -DNDEBUG -std=c++17 -march=native -o h2 h2.cxx
#include <algorithm>
#include <cassert>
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
static constexpr uint32_t BS = 1u << 16;          // 65536: all block buffers in L3
static constexpr uint32_t MAXFAC = 12;            // max distinct prime factors of n <= B^2 is 11
static constexpr uint32_t HSIZE = 1u << 17;       // 131072 packed 64-bit slots = 1 MB

struct PrimeTable {
    std::vector<uint32_t> primes;
    std::vector<int32_t> index;
    PrimeTable() : index(B + 1, -1) {
        std::vector<uint8_t> comp(B + 1, 0);
        for (uint32_t i = 2; i <= B; ++i) {
            if (!comp[i]) {
                index[i] = (int32_t)primes.size();
                primes.push_back(i);
                if ((uint64_t)i * i <= B)
                    for (uint64_t j = (uint64_t)i * i; j <= B; j += i) comp[j] = 1;
            }
        }
    }
};

// Packed slot: (exponent << 16) | count, exponent 0 = empty.
// exponent <= n/2 < 2^38, count <= pi(B) = 41538 < 2^16.
struct SmallFreq {
    uint64_t slot[HSIZE];
    uint32_t distinct = 0;
    SmallFreq() { memset(slot, 0, sizeof(slot)); }
    static inline uint32_t pos(uint64_t key) {
        return (uint32_t)(((key * 0x9e3779b97f4a7c15ULL) >> 47) & (HSIZE - 1));
    }
    inline void inc(uint64_t key) {
        uint32_t s = pos(key);
        uint64_t v = slot[s];
        while (v != 0 && (v >> 16) != key) { s = (s + 1) & (HSIZE - 1); v = slot[s]; }
        if (v == 0) { slot[s] = (key << 16) | 1; ++distinct; }
        else slot[s] = v + 1;
    }
    inline void dec(uint64_t key) {
        if (key == 0) return;
        uint32_t s = pos(key);
        uint64_t v = slot[s];
        while ((v >> 16) != key) { s = (s + 1) & (HSIZE - 1); v = slot[s]; }
        if ((v & 0xffffu) == 1) { slot[s] = 0; --distinct; }
        else slot[s] = v - 1;
    }
    inline uint32_t get(uint64_t key) const {
        if (key == 0) return 0;
        uint32_t s = pos(key);
        uint64_t v = slot[s];
        while (v != 0 && (v >> 16) != key) { s = (s + 1) & (HSIZE - 1); v = slot[s]; }
        return (v != 0 && (v >> 16) == key) ? (uint32_t)(v & 0xffffu) : 0;
    }
};

struct State {
    std::vector<uint64_t> vp;
    SmallFreq sf;
    std::vector<uint32_t> freqL;
    uint32_t distinctL = 0;
    explicit State(size_t nprimes) : vp(nprimes, 0), freqL(B + 2, 0) {}
    inline void incL(uint32_t k) { if (++freqL[k] == 1) ++distinctL; }
    inline void decL(uint32_t k) { if (--freqL[k] == 0) --distinctL; }
};

struct Block {
    uint64_t lo = 0, hi = 0;
    uint32_t nb = 0;
    uint64_t rem[BS];
    uint8_t nfac[BS];
    uint32_t fac[BS * MAXFAC];
    Block() {}
};

static void sieve_block(Block& blk, const std::vector<uint32_t>& primes, uint32_t nprimes) {
    uint64_t lo = blk.lo, hi = blk.hi;
    uint32_t nb = (uint32_t)(hi - lo + 1);
    blk.nb = nb;
    for (uint32_t i = 0; i < nb; ++i) { blk.rem[i] = lo + i; blk.nfac[i] = 0; }
    uint32_t sq = (uint32_t)std::sqrt((long double)hi);
    while ((uint64_t)(sq + 1) * (sq + 1) <= hi) ++sq;
    while ((uint64_t)sq * sq > hi) --sq;
    for (uint32_t ip = 0; ip < nprimes; ++ip) {
        uint64_t p = primes[ip];
        if (p > sq) break;
        uint64_t j = ((lo + p - 1) / p) * p;
        if (p == 2) {
            for (; j <= hi; j += p) {
                uint32_t idx = (uint32_t)(j - lo);
                uint64_t v = blk.rem[idx];
                uint32_t e = (uint32_t)__builtin_ctzll(v);
                blk.rem[idx] = v >> e;
                uint8_t c = blk.nfac[idx];
                blk.fac[(uint64_t)idx * MAXFAC + c] = (ip << 8) | e;
                blk.nfac[idx] = c + 1;
            }
        } else {
            for (; j <= hi; j += p) {
                uint32_t idx = (uint32_t)(j - lo);
                uint64_t v = blk.rem[idx];
                uint64_t q = v / p;
                uint32_t e = 1;
                if (q * p == v) {
                    v = q;
                    for (;;) {
                        q = v / p;
                        if (q * p != v) break;
                        v = q; ++e;
                    }
                    blk.rem[idx] = v;
                    uint8_t c = blk.nfac[idx];
                    blk.fac[(uint64_t)idx * MAXFAC + c] = (ip << 8) | e;
                    blk.nfac[idx] = c + 1;
                }
            }
        }
    }
}

struct Stats {
    uint64_t sum_h = 0;
    uint64_t steps = 0, moves = 0, d_up = 0, d_dn = 0;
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

static void apply_block(State& st, const Block& blk, const PrimeTable& pt, Stats& stats,
                        FILE* cp_out, uint64_t& cp_idx, uint64_t& checked_oeis, const int32_t* oeis) {
    uint64_t n = blk.lo;
    for (uint32_t i = 0; i < blk.nb; ++i, ++n) {
        const uint32_t* f = blk.fac + (uint64_t)i * MAXFAC;
        for (uint32_t s = 0; s < blk.nfac[i]; ++s) {
            uint32_t ip = f[s] >> 8;
            uint32_t e = f[s] & 255u;
            uint64_t old = st.vp[ip], neu = old + e;
            st.vp[ip] = neu;
            st.sf.dec(old); st.sf.inc(neu);
        }
        uint64_t r = blk.rem[i];
        if (r > 1) {
            if (r <= B) {
                uint32_t ip = (uint32_t)pt.index[r];
                uint64_t old = st.vp[ip], neu = old + 1;
                st.vp[ip] = neu;
                st.sf.dec(old); st.sf.inc(neu);
            } else {
                uint32_t k_new = (uint32_t)(n / r);
                if (k_new - 1 >= 1) st.decL(k_new - 1);
                st.incL(k_new);
            }
        }
        uint32_t k1 = (uint32_t)(n / (B + 1ULL));
        uint32_t k2 = (uint32_t)(n / (uint64_t)B);
        uint32_t overlap = 0;
        for (uint32_t k = k1; k <= k2; ++k)
            if (st.freqL[k] > 0 && st.sf.get(k) > 0) ++overlap;
        uint32_t h = st.sf.distinct + st.distinctL - overlap;
        if (checked_oeis < 10000) {
            if (h != (uint32_t)oeis[n]) {
                fprintf(stderr, "OEIS MISMATCH n=%llu h=%u oeis=%d\n", (unsigned long long)n, h, oeis[n]);
                exit(3);
            }
            ++checked_oeis;
        }
        if (cp_idx < CHECKPOINTS.size() && n == CHECKPOINTS[cp_idx]) {
            long double L = std::sqrt((long double)n / std::log((long double)n));
            fprintf(cp_out, "%llu %u %.9Lf\n", (unsigned long long)n, h, (long double)h / L);
            ++cp_idx;
        }
        stats.push(n, h);
    }
}

int main(int argc, char** argv) {
    uint64_t limit = argc > 1 ? strtoull(argv[1], nullptr, 10) : NMAX;
    if (limit > NMAX || limit < 1) { fprintf(stderr, "limit must be in [1, %llu]\n", (unsigned long long)NMAX); return 2; }
    const char* outdir = argc > 2 ? argv[2] : "/home/alexis/Documentos/git/General/erdos/912/results";
    PrimeTable pt;
    uint32_t nprimes = (uint32_t)pt.primes.size();
    fprintf(stderr, "base primes <= %u: %u, N=%llu\n", B, nprimes, (unsigned long long)limit);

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

    State st(nprimes);
    Stats stats;
    Block* blk = new Block();
    uint64_t checked_oeis = 0, cp_idx = 0;
    auto t0 = std::chrono::steady_clock::now();
    uint64_t done = 0;
    double tsieve = 0, tapply = 0;
    for (uint64_t lo = 1; lo <= limit; lo += BS) {
        uint64_t hi = std::min(lo + BS - 1, limit);
        blk->lo = lo; blk->hi = hi;
        auto ta = std::chrono::steady_clock::now();
        sieve_block(*blk, pt.primes, nprimes);
        auto tb = std::chrono::steady_clock::now();
        apply_block(st, *blk, pt, stats, cp_out, cp_idx, checked_oeis, oeis.data());
        auto tc = std::chrono::steady_clock::now();
        tsieve += std::chrono::duration<double>(tb - ta).count();
        tapply += std::chrono::duration<double>(tc - tb).count();
        done = hi;
        if ((lo / BS) % 4096 == 0) {
            double sec = std::chrono::duration<double>(tc - t0).count();
            fprintf(stderr, "n=%llu (%.2f%%) t=%.1fs rate=%.2fM/s h=%u dL=%u dS=%u\n",
                    (unsigned long long)hi, 100.0 * (double)hi / (double)limit, sec,
                    (double)hi / sec / 1e6, stats.prev_h, st.distinctL, st.sf.distinct);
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
