// Independent second implementation for Erdos #1003 extension.
//
// Purpose: independently re-check the NEW band (10^LO_EXP, 10^HI_EXP] for the
// six admissible radicals of omega(O)=4, 5 !| O.  Differences from
// code/search1003.cpp:
//   - base-3 smooth-Fermat necessary condition (instead of base 2)
//   - primes recursed in descending order
//   - larger forbidden-prime set (up to 6000, first 200) instead of 4000/128
//   - separate enumeration/bound bookkeeping and hit output
//
// Usage:
//   search_band LO_EXP HI_EXP OUT_JSON
//
// Single-threaded.  GMP only for big integers.

#include <gmp.h>
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <string>
#include <vector>

static std::vector<uint32_t> PRIMES;

static void build_primes(uint32_t lim) {
    std::vector<uint8_t> comp(lim + 1, 0);
    for (uint64_t i = 2; i * i <= lim; ++i)
        if (!comp[i]) for (uint64_t j = i * i; j <= lim; j += i) comp[j] = 1;
    for (uint32_t i = 2; i <= lim; ++i) if (!comp[i]) PRIMES.push_back(i);
}

static std::vector<std::pair<uint32_t,int>> small_factor(uint32_t n) {
    std::vector<std::pair<uint32_t,int>> out;
    for (uint32_t p : PRIMES) {
        if ((uint64_t)p * p > n) break;
        if (n % p == 0) {
            int e = 0;
            while (n % p == 0) { n /= p; ++e; }
            out.push_back({p, e});
        }
    }
    if (n > 1) out.push_back({n, 1});
    return out;
}

static std::string big_to_string(mpz_srcptr x) {
    char* s = mpz_get_str(nullptr, 10, x);
    std::string r(s);
    std::free(s);
    return r;
}

struct Hit3 { std::string O; int sign; };

struct Result {
    uint64_t rad;
    uint64_t total_cands;
    uint64_t tested_cands;
    uint64_t fermat_calls;
    double elapsed;
    std::vector<Hit3> hits;
};

static bool check_base3(mpz_srcptr M, const std::vector<uint32_t>& phi_ps,
                        const std::vector<int>& pe) {
    if (mpz_cmp_ui(M, 1) == 0) return true;
    mpz_t x;
    mpz_init_set_ui(x, 3);
    for (size_t i = 0; i < phi_ps.size(); ++i) {
        int e = pe[i];
        if (e <= 0) continue;
        uint64_t p = phi_ps[i];
        while (e > 0) {
            uint64_t pk = 1;
            while (e > 0 && pk <= ((1ULL << 61) / p)) { pk *= p; --e; }
            mpz_powm_ui(x, x, (unsigned long)pk, M);
            if (mpz_cmp_ui(x, 1) == 0) { mpz_clear(x); return true; }
        }
    }
    bool ok = (mpz_cmp_ui(x, 1) == 0);
    mpz_clear(x);
    return ok;
}

static Result run_radical(const std::array<uint32_t,4>& rad_in,
                          const mpz_t lower, const mpz_t upper,
                          int lower_exp, int upper_exp) {
    auto t0 = std::chrono::steady_clock::now();
    std::array<uint32_t,4> rad = {rad_in[3], rad_in[2], rad_in[1], rad_in[0]};
    uint64_t T = 1, phiT = 1;
    for (uint32_t p : rad_in) { T *= p; phiT *= (p - 1); }

    std::vector<uint32_t> phi_ps;
    auto insert_unique = [&](uint32_t p) {
        if (std::find(phi_ps.begin(), phi_ps.end(), p) == phi_ps.end()) phi_ps.push_back(p);
    };
    for (uint32_t p : rad_in) insert_unique(p);
    for (auto [p, e] : small_factor((uint32_t)phiT)) insert_unique(p);
    std::sort(phi_ps.begin(), phi_ps.end());

    std::vector<int> base_e(phi_ps.size(), 0);
    uint32_t tmp = (uint32_t)phiT;
    for (size_t i = 0; i < phi_ps.size(); ++i)
        while (tmp % phi_ps[i] == 0) { tmp /= phi_ps[i]; base_e[i]++; }

    std::vector<size_t> phi_index(4);
    for (int i = 0; i < 4; ++i)
        phi_index[i] = std::find(phi_ps.begin(), phi_ps.end(), rad_in[i]) - phi_ps.begin();

    std::vector<uint32_t> strip_ps;
    for (uint32_t p : phi_ps)
        if (std::find(rad_in.begin(), rad_in.end(), p) == rad_in.end())
            strip_ps.push_back(p);

    std::vector<uint32_t> forbidden;
    for (uint32_t q : PRIMES) {
        if (q > 6000) break;
        if (std::find(phi_ps.begin(), phi_ps.end(), q) != phi_ps.end()) continue;
        bool admissible = true;
        for (auto [l, e] : small_factor(q - 1)) {
            auto it = std::find(phi_ps.begin(), phi_ps.end(), l);
            if (it == phi_ps.end()) { admissible = false; break; }
            size_t idx = (size_t)(it - phi_ps.begin());
            bool in_rad = std::find(rad_in.begin(), rad_in.end(), l) != rad_in.end();
            if (!in_rad && e > base_e[idx]) { admissible = false; break; }
        }
        if (!admissible) forbidden.push_back(q);
    }
    const size_t NF = std::min<size_t>(forbidden.size(), 200);
    forbidden.resize(NF);

    // bounds for reversed-prime recursion: after choosing prime rad[idx],
    // remaining minimum product = prod_{j>idx} rad[j].
    std::array<mpz_t,4> bnd;
    {
        uint64_t rem = 1;
        for (int idx = 3; idx >= 0; --idx) {
            mpz_init(bnd[idx]);
            mpz_tdiv_q_ui(bnd[idx], upper, (unsigned long)rem);
            rem *= rad[idx];
        }
    }

    Result res;
    res.rad = T;
    res.total_cands = 0;
    res.tested_cands = 0;
    res.fermat_calls = 0;

    std::array<std::array<uint32_t, 200>, 5> rems;
    for (size_t i = 0; i < NF; ++i) rems[0][i] = 1 % forbidden[i];
    std::array<int,4> exp_by_rad = {0,0,0,0};
    std::vector<int> pe(phi_ps.size(), 0);

    auto rec = [&](auto&& self, int idx, mpz_srcptr base_val) -> void {
        uint32_t p = rad[idx];
        // map current reversed index to original radical slot
        int orig_idx = 3 - idx;
        mpz_t val;
        mpz_init_set(val, base_val);
        uint32_t* child = rems[idx + 1].data();
        const uint32_t* parent = rems[idx].data();
        for (size_t i = 0; i < NF; ++i) child[i] = parent[i];
        int e = 1;
        for (;;) {
            mpz_mul_ui(val, val, p);
            if (mpz_cmp(val, bnd[idx]) > 0) break;
            for (size_t i = 0; i < NF; ++i)
                child[i] = (uint32_t)(((uint64_t)child[i] * p) % forbidden[i]);
            exp_by_rad[orig_idx] = e;
            if (idx == 3) {
                res.total_cands++;
                if (mpz_cmp(val, lower) > 0) {
                    res.tested_cands++;
                    bool kill_m = false, kill_p = false;
                    for (size_t i = 0; i < NF; ++i) {
                        uint32_t r = child[i];
                        if (r == 1) kill_m = true;
                        else if (r == forbidden[i] - 1) kill_p = true;
                        if (kill_m && kill_p) break;
                    }
                    if (!(kill_m && kill_p)) {
                        for (size_t i = 0; i < phi_ps.size(); ++i) pe[i] = base_e[i];
                        for (int j = 0; j < 4; ++j)
                            pe[phi_index[j]] += (exp_by_rad[j] - 1);
                        for (int sgn : {-1, 1}) {
                            if (sgn == -1 && kill_m) continue;
                            if (sgn == 1 && kill_p) continue;
                            mpz_t M;
                            mpz_init(M);
                            if (sgn == -1) mpz_sub_ui(M, val, 1);
                            else mpz_add_ui(M, val, 1);
                            for (uint32_t sp : strip_ps)
                                while (mpz_divisible_ui_p(M, sp)) mpz_divexact_ui(M, M, sp);
                            res.fermat_calls++;
                            if (check_base3(M, phi_ps, pe))
                                res.hits.push_back({big_to_string(val), sgn});
                            mpz_clear(M);
                        }
                    }
                }
            } else {
                self(self, idx + 1, val);
            }
            e++;
        }
        mpz_clear(val);
    };

    mpz_t one;
    mpz_init_set_ui(one, 1);
    rec(rec, 0, one);
    mpz_clear(one);
    for (int i = 0; i < 4; ++i) mpz_clear(bnd[i]);
    auto t1 = std::chrono::steady_clock::now();
    res.elapsed = std::chrono::duration<double>(t1 - t0).count();
    return res;
}

int main(int argc, char** argv) {
    if (argc < 4) {
        std::fprintf(stderr, "usage: %s LO_EXP HI_EXP OUT_JSON\n", argv[0]);
        return 2;
    }
    build_primes(20000);
    int lo = std::atoi(argv[1]);
    int hi = std::atoi(argv[2]);
    const char* outpath = argv[3];

    mpz_t lower, upper;
    mpz_init_set_ui(lower, 1);
    for (int i = 0; i < lo; ++i) mpz_mul_ui(lower, lower, 10);
    mpz_init_set_ui(upper, 1);
    for (int i = 0; i < hi; ++i) mpz_mul_ui(upper, upper, 10);

    std::vector<std::array<uint32_t,4>> rads = {
        {3,7,13,19}, {3,7,13,17}, {3,7,11,23},
        {3,7,11,19}, {3,7,11,17}, {3,7,11,13}
    };
    std::vector<Result> all;
    for (auto& r : rads) {
        Result rr = run_radical(r, lower, upper, lo, hi);
        std::printf("RAD=%llu lo=10^%d hi=10^%d total=%llu tested=%llu fermat_calls=%llu hits=%zu time=%.2fs\n",
                    (unsigned long long)rr.rad, lo, hi,
                    (unsigned long long)rr.total_cands,
                    (unsigned long long)rr.tested_cands,
                    (unsigned long long)rr.fermat_calls,
                    rr.hits.size(), rr.elapsed);
        for (auto& h : rr.hits)
            std::printf("  HIT rad=%llu O=%s E=O%+d\n",
                        (unsigned long long)rr.rad, h.O.c_str(), h.sign);
        std::fflush(stdout);
        all.push_back(std::move(rr));
    }
    mpz_clear(lower);
    mpz_clear(upper);

    std::ofstream os(outpath);
    os << "{\n  \"solver\": \"search_band_base3_reverse_forb6000_nf200\",\n";
    os << "  \"lo_exp\": " << lo << ",\n  \"hi_exp\": " << hi << ",\n  \"results\": [\n";
    for (size_t j = 0; j < all.size(); ++j) {
        auto& r = all[j];
        os << "    {\n      \"rad\": " << r.rad << ",\n"
           << "      \"total_candidates\": " << r.total_cands << ",\n"
           << "      \"tested_candidates\": " << r.tested_cands << ",\n"
           << "      \"fermat_calls\": " << r.fermat_calls << ",\n"
           << "      \"elapsed_sec\": " << r.elapsed << ",\n"
           << "      \"hits\": [";
        for (size_t i = 0; i < r.hits.size(); ++i) {
            if (i) os << ", ";
            os << "[\"" << r.hits[i].O << "\", " << r.hits[i].sign << "]";
        }
        os << "]\n    }" << (j + 1 < all.size() ? "," : "") << "\n";
    }
    os << "  ]\n}\n";
    os.close();
    return 0;
}
