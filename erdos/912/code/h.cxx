// Exact h(n) = number of distinct exponents in the prime factorization of n!,
// for n = 1..NMAX (NMAX = B^2, B = 500000 -> NMAX = 250000000000).
//
// State invariant at step n:
//   * For every base prime p <= B, vp[idx(p)] = v_p(n!) and freqSmall stores the
//     multiplicity of each positive exponent among the primes p <= B.
//   * For every prime Q in (B, n], freqL[k] = #{Q : floor(n/Q) = k}, k >= 1.
//     Since n <= B^2 < Q^2, v_Q(n!) = floor(n/Q) exactly.
//   * h(n) = distinctSmall + distinctLarge - overlap, where overlap can only occur
//     for k in [floor(n/(B+1)), floor(n/B)] (small exponents >= floor(n/B),
//     large exponents <= floor(n/(B+1))).
//
// Factorization of consecutive integers in blocks: after dividing out all base
// primes p <= sqrt(hi), rem[i] is 1 or a prime > sqrt(hi) >= B (when hi <= B^2).
// Compile: g++ -O3 -std=c++17 -march=native -o h h.cxx -pthread
#include <algorithm>
#include <atomic>
#include <cassert>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>

static constexpr uint32_t B = 500000;          // base-prime bound
static constexpr uint64_t NMAX = (uint64_t)B * B; // 250,000,000,000
static constexpr uint32_t BS = 1u << 20;       // block size (1,048,576)
static constexpr uint32_t MAXFAC = 12;         // max distinct prime factors <= NMAX (11)
static constexpr uint32_t HSIZE = 1u << 18;    // freqSmall hash table size

struct PrimeTable {
    std::vector<uint32_t> primes;
    std::vector<int32_t> index; // index[p] = prime index for p <= B, else -1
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

struct SmallFreq {
    // open addressing; key 0 = empty (exponents are always >= 1)
    uint64_t keys[HSIZE];
    uint32_t cnt[HSIZE];
    uint32_t distinct = 0;
    SmallFreq() { memset(keys, 0, sizeof(keys)); memset(cnt, 0, sizeof(cnt)); }
    static inline uint32_t slot(uint64_t key) {
        return (uint32_t)(((key * 0x9e3779b97f4a7c15ULL) >> 46) & (HSIZE - 1));
    }
    inline void inc(uint64_t key) {
        assert(key > 0);
        uint32_t s = slot(key);
        while (keys[s] != 0 && keys[s] != key) s = (s + 1) & (HSIZE - 1);
        if (keys[s] == 0) { keys[s] = key; cnt[s] = 1; ++distinct; }
        else ++cnt[s];
    }
    inline void dec(uint64_t key) {
        if (key == 0) return;
        uint32_t s = slot(key);
        while (keys[s] != key) s = (s + 1) & (HSIZE - 1);
        if (--cnt[s] == 0) { keys[s] = 0; --distinct; }
    }
    inline uint32_t get(uint64_t key) const {
        if (key == 0) return 0;
        uint32_t s = slot(key);
        while (keys[s] != 0 && keys[s] != key) s = (s + 1) & (HSIZE - 1);
        return keys[s] == key ? cnt[s] : 0;
    }
};

struct State {
    std::vector<uint64_t> vp; // v_p(n!) for p <= B
    SmallFreq sf;
    std::vector<uint32_t> freqL; // size B+2
    uint32_t distinctL = 0;
    explicit State(size_t nprimes) : vp(nprimes, 0), freqL(B + 2, 0) {}
    inline void incL(uint32_t k) {
        assert(k <= B + 1);
        if (++freqL[k] == 1) ++distinctL;
    }
    inline void decL(uint32_t k) {
        assert(k <= B + 1 && freqL[k] > 0);
        if (--freqL[k] == 0) --distinctL;
    }
};

struct Block {
    uint64_t lo = 0, hi = 0;
    uint32_t nb = 0;
    std::vector<uint64_t> rem;
    std::vector<uint8_t> nfac;
    std::vector<uint32_t> fac; // nb * MAXFAC, packed (ip << 8) | exponent
    Block() : rem(BS), nfac(BS), fac((size_t)BS * MAXFAC) {}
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
        for (; j <= hi; j += p) {
            uint32_t idx = (uint32_t)(j - lo);
            uint64_t v = blk.rem[idx];
            uint32_t e = 0;
            do { v /= p; ++e; } while (v % p == 0);
            blk.rem[idx] = v;
            uint8_t c = blk.nfac[idx];
            assert(c < MAXFAC);
            blk.fac[(uint64_t)idx * MAXFAC + c] = (ip << 8) | e;
            blk.nfac[idx] = c + 1;
        }
    }
}

struct Stats {
    uint64_t sum_h = 0;
    uint64_t steps = 0, moves = 0;
    uint64_t d_up = 0, d_dn = 0;
    uint32_t max_h = 0;
    uint64_t max_n = 0;
    std::vector<uint64_t> hist, firstN, lastN;
    std::vector<std::pair<uint64_t, uint32_t>> records;
    std::vector<std::string> events; // decreasing runs of length >= 8
    uint64_t dec_run_len = 0, dec_run_start = 0;
    std::vector<uint32_t> dec_run_vals;
    uint32_t prev_h = 0;
    Stats() : hist(600000, 0), firstN(600000, 0), lastN(600000, 0) {}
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
        if (h < hist.size()) {
            ++hist[h];
            if (firstN[h] == 0) firstN[h] = n;
            lastN[h] = n;
        }
    }
};

// exact powers of 10 + other checkpoints
static bool is_checkpoint(uint64_t n) {
    static const uint64_t extra[] = {
        1784800611ULL, 1784800612ULL, 1784800613ULL, 1784800614ULL,
        1784800615ULL, 1784800616ULL, 1784800617ULL, 1784800618ULL, 1784800619ULL,
        165493254305ULL, 165493254306ULL, 165493254307ULL, 165493254308ULL,
        165493254309ULL, 165493254310ULL, 165493254311ULL, 165493254312ULL,
        165493254313ULL, 165493254314ULL,
        100000000000ULL, 120000000000ULL, 150000000000ULL,
        165000000000ULL, 175000000000ULL, 180000000000ULL, 200000000000ULL,
        225000000000ULL, 250000000000ULL
    };
    if (n % 1000000000ULL == 0) return true;
    for (uint64_t v : extra) if (n == v) return true;
    return false;
}

static void apply_block(State& st, const Block& blk, const PrimeTable& pt, Stats& stats,
                        FILE* cp_out, uint64_t& checked_oeis, const int32_t* oeis) {
    for (uint32_t i = 0; i < blk.nb; ++i) {
        uint64_t n = blk.lo + i;
        const uint32_t* f = blk.fac.data() + (uint64_t)i * MAXFAC;
        for (uint32_t s = 0; s < blk.nfac[i]; ++s) {
            uint32_t ip = f[s] >> 8;
            uint32_t e = f[s] & 255u;
            uint64_t old = st.vp[ip];
            uint64_t neu = old + e;
            st.vp[ip] = neu;
            st.sf.dec(old);
            st.sf.inc(neu);
        }
        uint64_t r = blk.rem[i];
        if (r > 1) {
            if (r <= B) {
                uint32_t ip = (uint32_t)pt.index[r];
                assert(ip != (uint32_t)-1);
                uint64_t old = st.vp[ip], neu = old + 1;
                st.vp[ip] = neu;
                st.sf.dec(old);
                st.sf.inc(neu);
            } else {
                uint32_t k_new = (uint32_t)(n / r);
                uint32_t k_old = k_new - 1; // r | n so floor((n-1)/r) = n/r - 1
                if (k_old >= 1) st.decL(k_old);
                st.incL(k_new);
            }
        }
        uint32_t k1 = (uint32_t)(n / (B + 1ULL));
        uint32_t k2 = (uint32_t)(n / (uint64_t)B);
        uint32_t overlap = 0;
        for (uint32_t k = k1; k <= k2; ++k)
            if (st.freqL[k] > 0 && st.sf.get(k) > 0) ++overlap;
        uint32_t h = st.sf.distinct + st.distinctL - overlap;
        if (checked_oeis < 10000 && n <= 10000) {
            if (h != (uint32_t)oeis[n]) {
                fprintf(stderr, "MISMATCH n=%llu h=%u oeis=%d dS=%u dL=%u ov=%u k1=%u k2=%u r=%llu nf=%u\n",
                        (unsigned long long)n, h, oeis[n], st.sf.distinct, st.distinctL, overlap, k1, k2,
                        (unsigned long long)r, (unsigned)blk.nfac[i]);
                for (uint32_t s = 0; s < blk.nfac[i]; ++s) fprintf(stderr, "  fac ip=%u e=%u p=%u\n",
                    f[s]>>8, f[s]&255u, pt.primes[f[s]>>8]);
                exit(3);
            }
            ++checked_oeis;
        }
        if (is_checkpoint(n)) {
            long double L = std::sqrt((long double)n / std::log((long double)n));
            fprintf(cp_out, "%llu %u %.9Lf\n", (unsigned long long)n, h,
                    (long double)h / L);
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
    fprintf(stderr, "base primes <= %u: %u, NMAX=%llu\n", B, nprimes, (unsigned long long)limit);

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

    std::string cpath = std::string(outdir) + "/checkpoints.csv";
    FILE* cp_out = fopen(cpath.c_str(), "w");
    fprintf(cp_out, "n,h(n),c_n\n");
    std::string epath = std::string(outdir) + "/decreasing_runs.txt";
    FILE* ev_out = fopen(epath.c_str(), "w");

    State st(nprimes);
    Stats stats;
    Block blk;
    uint64_t checked_oeis = 0;
    auto t0 = std::chrono::steady_clock::now();
    uint64_t done = 0;
    double tsieve = 0, tapply = 0;
    for (uint64_t lo = 1; lo <= limit; lo += BS) {
        uint64_t hi = std::min(lo + BS - 1, limit);
        blk.lo = lo; blk.hi = hi;
        auto ta = std::chrono::steady_clock::now();
        sieve_block(blk, pt.primes, nprimes);
        auto tb = std::chrono::steady_clock::now();
        apply_block(st, blk, pt, stats, cp_out, checked_oeis, oeis.data());
        auto tc = std::chrono::steady_clock::now();
        tsieve += std::chrono::duration<double>(tb - ta).count();
        tapply += std::chrono::duration<double>(tc - tb).count();
        done = hi;
        if ((lo / BS) % 16 == 0) {
            double sec = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
            fprintf(stderr, "n=%llu (%.2f%%) t=%.1fs rate=%.2fM/s h=%u distL=%u distS=%u\n",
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

    std::string recpath = std::string(outdir) + "/records.csv";
    FILE* rf = fopen(recpath.c_str(), "w");
    fprintf(rf, "n,h(n)\n");
    for (auto& r : stats.records) fprintf(rf, "%llu %u\n", (unsigned long long)r.first, r.second);
    fclose(rf);

    // histogram of attained h values
    std::string histpath = std::string(outdir) + "/histogram.csv";
    FILE* hf = fopen(histpath.c_str(), "w");
    fprintf(hf, "h,count,first_n,last_n\n");
    for (uint32_t v = 0; v < stats.hist.size(); ++v)
        if (stats.hist[v]) fprintf(hf, "%u %llu %llu %llu\n", v,
            (unsigned long long)stats.hist[v], (unsigned long long)stats.firstN[v],
            (unsigned long long)stats.lastN[v]);
    fclose(hf);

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
    fprintf(stderr, "DONE n=%llu time=%.2fs max_h=%u at %llu moves=%llu oeis=%llu\n",
            (unsigned long long)done, sec, stats.max_h, (unsigned long long)stats.max_n,
            (unsigned long long)stats.moves, (unsigned long long)checked_oeis);
    return 0;
}
