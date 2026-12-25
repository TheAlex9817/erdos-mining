// Erdős #1003 (phi(n) = phi(n+1)) restricted exhaustive search.
//
// Exhaustively enumerates all odd members O = prod p_i^{a_i} (a_i >= 1)
// for each of the six admissible radicals of omega(O) = 4, 5 !| O:
//   {3*7*11*13, 3*7*11*17, 3*7*11*19, 3*7*11*23, 3*7*13*17, 3*7*13*19},
// with O <= 10^EXP10.
//
// Exact necessary condition (smooth-exponent Fermat criterion):
//   Let T = rad(O), E in {O-1, O+1} the even member, and strip from E all
//   prime factors belonging to phi_ps = primes(phi(T)) U primes(T) \ T.
//   The remaining cofactor M must be squarefree and every prime l | M must
//   satisfy (l-1) | phi(O), hence g^{phi(O)} == 1 (mod M) for every g coprime
//   to M.  For g = 2 (always coprime since 2 is stripped) this is exact as a
//   necessary condition.  Any candidate passing it is recorded as a "hit";
//   actual solutions are a subset of the hits and are checked separately.
//
// Usage:
//   search1003 EXP10 OUT_JSON [BASE=2] [FORB_MAXQ=4000] [NF=128]
//
// Single-threaded by construction.  Uses GMP for big integers.

#include <gmp.h>
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <string>
#include <vector>

static std::vector<uint32_t> SMALL_PRIMES;

static void init_primes(uint32_t lim) {
    std::vector<uint8_t> c(lim + 1, 0);
    for (uint64_t i = 2; i * i <= lim; ++i)
        if (!c[i]) for (uint64_t j = i * i; j <= lim; j += i) c[j] = 1;
    for (uint32_t i = 2; i <= lim; ++i) if (!c[i]) SMALL_PRIMES.push_back(i);
}

static bool is_prime_u32(uint32_t n) {
    if (n < 2) return false;
    for (uint32_t p = 2; p * p <= n; ++p) if (n % p == 0) return n == p;
    return true;
}

struct Hit {
    std::string O;
    int sign;
    std::array<int, 4> exps;
};

struct RadResult {
    uint64_t T;
    int exp10;
    uint64_t candidates;
    uint64_t fermat_calls;
    double elapsed_sec;
    std::vector<Hit> hits;
};

// Factor small integer n over SMALL_PRIMES.
static std::vector<std::pair<uint32_t,int>> factor_small(uint32_t n) {
    std::vector<std::pair<uint32_t,int>> f;
    for (uint32_t p : SMALL_PRIMES) {
        if ((uint64_t)p * p > n) break;
        if (n % p == 0) {
            int e = 0;
            while (n % p == 0) { n /= p; e++; }
            f.push_back({p, e});
        }
    }
    if (n > 1) f.push_back({n, 1});
    return f;
}

static std::string mpz_str(mpz_srcptr v) {
    char* s = mpz_get_str(nullptr, 10, v);
    std::string r(s);
    std::free(s);
    return r;
}

// Compute base^{phi(O)} mod M == 1, where phi(O) is represented by prime
// exponents pe[i] over phi_ps.  Returns true when congruent to 1.
static bool smooth_fermat(mpz_srcptr M, uint32_t base,
                          const std::vector<uint32_t>& phi_ps,
                          const std::vector<int>& pe) {
    if (mpz_cmp_ui(M, 1) == 0) return true;
    mpz_t x;
    mpz_init_set_ui(x, base);
    const uint64_t CHUNK_BITS = 62;
    for (size_t i = 0; i < phi_ps.size(); ++i) {
        int e = pe[i];
        if (e <= 0) continue;
        uint64_t p = phi_ps[i];
        uint64_t chunk_lim = (1ULL << CHUNK_BITS) / p;
        while (e > 0) {
            uint64_t pk = 1;
            while (e > 0 && pk <= chunk_lim) { pk *= p; e--; }
            mpz_powm_ui(x, x, (unsigned long)pk, M);
            if (mpz_cmp_ui(x, 1) == 0) { mpz_clear(x); return true; }
        }
    }
    bool ok = (mpz_cmp_ui(x, 1) == 0);
    mpz_clear(x);
    return ok;
}

static RadResult search_radical(const std::array<uint32_t,4>& rad_ps,
                                int exp10, uint32_t base,
                                uint32_t forb_maxq, int nf_cap) {
    auto t0 = std::chrono::steady_clock::now();
    const size_t k = 4;

    uint64_t phiT = 1, T = 1;
    for (uint32_t p : rad_ps) { phiT *= (p - 1); T *= p; }

    // phi_ps = primes dividing phi(T) union the radical primes.
    std::vector<uint32_t> phi_ps;
    auto add_unique = [&](uint32_t p) {
        if (std::find(phi_ps.begin(), phi_ps.end(), p) == phi_ps.end()) phi_ps.push_back(p);
    };
    for (uint32_t p : rad_ps) add_unique(p);
    for (auto [p, e] : factor_small((uint32_t)phiT)) add_unique(p);
    std::sort(phi_ps.begin(), phi_ps.end());

    // Exponents of phi(T) in phi_ps.
    std::vector<int> base_e(phi_ps.size(), 0);
    uint32_t tmp = (uint32_t)phiT;
    for (size_t i = 0; i < phi_ps.size(); ++i) {
        while (tmp % phi_ps[i] == 0) { tmp /= phi_ps[i]; base_e[i]++; }
    }
    if (tmp != 1) { std::fprintf(stderr, "factor error phiT\n"); std::exit(2); }

    std::vector<size_t> rad_to_phi(k);
    for (size_t i = 0; i < k; ++i)
        rad_to_phi[i] = std::find(phi_ps.begin(), phi_ps.end(), rad_ps[i]) - phi_ps.begin();

    // strip_ps = phi_ps \ rad_ps: primes dividing phi(T) that do not divide T.
    std::vector<uint32_t> strip_ps;
    for (uint32_t p : phi_ps)
        if (std::find(rad_ps.begin(), rad_ps.end(), p) == rad_ps.end()) strip_ps.push_back(p);

    // Forbidden primes q: q not in phi_ps, and q-1 cannot divide phi(O) for
    // ANY candidate exponent vector (static smoothness + static exponent cap
    // on phi_ps primes outside the radical).
    std::vector<uint32_t> forbidden;
    for (uint32_t q : SMALL_PRIMES) {
        if (q > forb_maxq) break;
        if (std::find(phi_ps.begin(), phi_ps.end(), q) != phi_ps.end()) continue;
        bool ok = true;
        for (auto [l, e] : factor_small(q - 1)) {
            auto it = std::find(phi_ps.begin(), phi_ps.end(), l);
            if (it == phi_ps.end()) { ok = false; break; }
            size_t idx = (size_t)(it - phi_ps.begin());
            bool in_rad = std::find(rad_ps.begin(), rad_ps.end(), l) != rad_ps.end();
            if (!in_rad && e > base_e[idx]) { ok = false; break; }
        }
        if (!ok) forbidden.push_back(q);
    }
    size_t NF = std::min<size_t>(forbidden.size(), (size_t)nf_cap);
    forbidden.resize(NF);

    // Bound thresholds: at recursion depth idx, after selecting exponent of
    // rad_ps[idx], the value must be <= limit / product(rad_ps[idx+1..]).
    mpz_t limit;
    mpz_init_set_ui(limit, 1);
    for (int i = 0; i < exp10; ++i) mpz_mul_ui(limit, limit, 10);
    std::array<mpz_t, 4> bound;
    {
        uint64_t rem = 1;
        for (int idx = 3; idx >= 0; --idx) {
            mpz_init(bound[idx]);
            mpz_tdiv_q_ui(bound[idx], limit, (unsigned long)rem);
            rem *= rad_ps[idx];
        }
    }

    RadResult res;
    res.T = T;
    res.exp10 = exp10;
    res.candidates = 0;
    res.fermat_calls = 0;

    std::array<int, 4> a = {1, 1, 1, 1};
    std::vector<int> pe(phi_ps.size(), 0);

    // Fixed-size residue arrays per depth (depth 0..4): rem_stack[d] holds
    // cur mod q for the current node at depth d.
    const size_t MAXF = 256;
    if (NF > MAXF) { std::fprintf(stderr, "NF too large\n"); std::exit(2); }
    std::array<std::array<uint32_t, MAXF>, 5> rem_stack;
    for (size_t i = 0; i < NF; ++i) rem_stack[0][i] = 1 % forbidden[i];

    auto rec = [&](auto&& self, size_t idx, mpz_srcptr cur) -> void {
        uint32_t p = rad_ps[idx];
        mpz_t val;
        mpz_init_set(val, cur);
        uint32_t* child = rem_stack[idx + 1].data();
        const uint32_t* parent = rem_stack[idx].data();
        for (size_t i = 0; i < NF; ++i) child[i] = parent[i];
        int e = 1;
        for (;;) {
            mpz_mul_ui(val, val, p);
            if (mpz_cmp(val, bound[idx]) > 0) break;
            for (size_t i = 0; i < NF; ++i)
                child[i] = (uint32_t)(((uint64_t)child[i] * p) % forbidden[i]);
            a[idx] = e;
            if (idx == k - 1) {
                // Leaf: test candidate O = val.
                res.candidates++;
                bool kill_minus = false, kill_plus = false;
                for (size_t i = 0; i < NF; ++i) {
                    uint32_t r = child[i];
                    if (r == 1) kill_minus = true;
                    else if (r == forbidden[i] - 1) kill_plus = true;
                    if (kill_minus && kill_plus) break;
                }
                if (!(kill_minus && kill_plus)) {
                    for (size_t i = 0; i < phi_ps.size(); ++i) pe[i] = base_e[i];
                    for (size_t i = 0; i < k; ++i) pe[rad_to_phi[i]] += (a[i] - 1);
                    for (int sgn : {-1, 1}) {
                        if (sgn == -1 && kill_minus) continue;
                        if (sgn == 1 && kill_plus) continue;
                        mpz_t M;
                        mpz_init(M);
                        if (sgn == -1) mpz_sub_ui(M, val, 1);
                        else mpz_add_ui(M, val, 1);
                        for (uint32_t sp : strip_ps) {
                            while (mpz_divisible_ui_p(M, sp)) mpz_divexact_ui(M, M, sp);
                        }
                        res.fermat_calls++;
                        if (smooth_fermat(M, base, phi_ps, pe)) {
                            Hit h;
                            h.O = mpz_str(val);
                            h.sign = sgn;
                            h.exps = a;
                            res.hits.push_back(h);
                        }
                        mpz_clear(M);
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
    mpz_clear(limit);
    for (int idx = 0; idx < 4; ++idx) mpz_clear(bound[idx]);
    auto t1 = std::chrono::steady_clock::now();
    res.elapsed_sec = std::chrono::duration<double>(t1 - t0).count();
    return res;
}

int main(int argc, char** argv) {
    if (argc < 3) {
        std::fprintf(stderr,
            "usage: %s EXP10 OUT_JSON [BASE=2] [FORB_MAXQ=4000] [NF=128]\n", argv[0]);
        return 2;
    }
    init_primes(20000);
    int exp10 = std::atoi(argv[1]);
    const char* outpath = argv[2];
    uint32_t base = (argc > 3) ? (uint32_t)std::atoi(argv[3]) : 2;
    uint32_t forb_maxq = (argc > 4) ? (uint32_t)std::atoi(argv[4]) : 4000;
    int nf = (argc > 5) ? std::atoi(argv[5]) : 128;

    std::vector<std::array<uint32_t,4>> rads = {
        {3,7,11,13}, {3,7,11,17}, {3,7,11,19}, {3,7,11,23},
        {3,7,13,17}, {3,7,13,19}
    };

    std::vector<RadResult> all;
    for (auto& r : rads) {
        RadResult rr = search_radical(r, exp10, base, forb_maxq, nf);
        std::printf("RAD=%llu limit=10^%d base=%u cands=%llu fermat_calls=%llu hits=%zu time=%.2fs\n",
                    (unsigned long long)rr.T, rr.exp10, base,
                    (unsigned long long)rr.candidates,
                    (unsigned long long)rr.fermat_calls,
                    rr.hits.size(), rr.elapsed_sec);
        for (auto& h : rr.hits)
            std::printf("  HIT rad=%llu O=%s E=O%+d\n",
                        (unsigned long long)rr.T, h.O.c_str(), h.sign);
        std::fflush(stdout);
        all.push_back(std::move(rr));
    }

    // Write JSON.
    std::ofstream os(outpath);
    os << "{\n  \"solver\": \"search1003_base" << base
       << "_forb" << forb_maxq << "_nf" << nf << "\",\n  \"results\": [\n";
    for (size_t j = 0; j < all.size(); ++j) {
        auto& r = all[j];
        os << "    {\n";
        os << "      \"rad\": " << r.T << ",\n";
        os << "      \"exp10\": " << r.exp10 << ",\n";
        os << "      \"candidates\": " << r.candidates << ",\n";
        os << "      \"fermat_calls\": " << r.fermat_calls << ",\n";
        os << "      \"elapsed_sec\": " << r.elapsed_sec << ",\n";
        os << "      \"hits\": [";
        for (size_t i = 0; i < r.hits.size(); ++i) {
            if (i) os << ", ";
            os << "[\"" << r.hits[i].O << "\", " << r.hits[i].sign << "]";
        }
        os << "],\n      \"hit_exps\": [";
        for (size_t i = 0; i < r.hits.size(); ++i) {
            if (i) os << ", ";
            os << "[\"" << r.hits[i].O << "\", " << r.hits[i].sign << ", ["
               << r.hits[i].exps[0] << ", " << r.hits[i].exps[1] << ", "
               << r.hits[i].exps[2] << ", " << r.hits[i].exps[3] << "]]";
        }
        os << "]\n    }" << (j + 1 < all.size() ? "," : "") << "\n";
    }
    os << "  ]\n}\n";
    os.close();
    return 0;
}
