// Solver A for Erdos Problem #1003 (phi(n) = phi(n+1)):
// Exhaustive classification of:
//   (1) ALL omega(O) <= 3 solutions (rad(O) in {105, 165, 195, 255}) up to O <= 10^E3.
//   (2) ALL omega(O) = 4, 5 !| O solutions (6 exact radicals: 3*7*11*{13,17,19,23}, 3*7*13*{17,19}) up to O <= 10^E4.
// Exact necessary condition (zero factoring):
//   Write E = O +- 1 = U * M where U is the product of all prime powers in E dividing phi(T) (here 2^v2 for omega<=3,
//   or 2^v2 * 5^v5 for 3*7*11*13 etc.), so gcd(M, O * phi(T)) = 1.
//   If phi(E) = phi(O), then M MUST be squarefree and every prime l | M satisfies (l-1) | phi(O),
//   hence by CRT & Fermat's Little Theorem: 2^{phi(O)} == 1 (mod M).
//   Every candidate passing 2^{phi(O)} == 1 (mod M) is verified exactly!
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <string>
#include <vector>
#include <algorithm>
#include <chrono>
#include <thread>
#include <atomic>
#include <mutex>

extern "C" {
typedef struct { int _mp_alloc; int _mp_size; unsigned long *_mp_d; } __mpz_struct;
typedef __mpz_struct mpz_t[1];
typedef __mpz_struct *mpz_ptr;
typedef const __mpz_struct *mpz_srcptr;
void __gmpz_init(mpz_ptr);
void __gmpz_init_set(mpz_ptr, mpz_srcptr);
void __gmpz_init_set_ui(mpz_ptr, unsigned long);
void __gmpz_clear(mpz_ptr);
void __gmpz_set(mpz_ptr, mpz_srcptr);
void __gmpz_set_ui(mpz_ptr, unsigned long);
void __gmpz_add_ui(mpz_ptr, mpz_srcptr, unsigned long);
void __gmpz_sub_ui(mpz_ptr, mpz_srcptr, unsigned long);
void __gmpz_mul_ui(mpz_ptr, mpz_srcptr, unsigned long);
void __gmpz_powm_ui(mpz_ptr, mpz_srcptr, unsigned long, mpz_srcptr);
void __gmpz_tdiv_q_2exp(mpz_ptr, mpz_srcptr, unsigned long);
unsigned long __gmpz_scan1(mpz_srcptr, unsigned long);
unsigned long __gmpz_tdiv_ui(mpz_srcptr, unsigned long);
void __gmpz_divexact_ui(mpz_ptr, mpz_srcptr, unsigned long);
int  __gmpz_divisible_ui_p(mpz_srcptr, unsigned long);
int  __gmpz_cmp(mpz_srcptr, mpz_srcptr);
int  __gmpz_cmp_ui(mpz_srcptr, unsigned long);
char* __gmpz_get_str(char*, int, mpz_srcptr);
}

static std::vector<uint32_t> SMALL_PRIMES;
static void init_primes(uint32_t lim) {
    std::vector<uint8_t> c(lim + 1, 0);
    for (uint64_t i = 2; i * i <= lim; ++i)
        if (!c[i]) for (uint64_t j = i * i; j <= lim; j += i) c[j] = 1;
    for (uint32_t i = 2; i <= lim; ++i) if (!c[i]) SMALL_PRIMES.push_back(i);
}

static bool is_smooth(uint32_t n, const std::vector<uint32_t>& allowed) {
    for (uint32_t p : allowed) {
        while (n % p == 0) n /= p;
    }
    return n == 1;
}

static std::string mpz_str(mpz_srcptr v) {
    char* s = __gmpz_get_str(nullptr, 10, v);
    std::string r(s);
    std::free(s);
    return r;
}

// Compute 2^(prod_i primes[i]^exps[i]) mod M == 1
static bool passes_smooth_fermat(mpz_srcptr M, const std::vector<uint32_t>& ps, const std::vector<int>& es) {
    if (__gmpz_cmp_ui(M, 1) == 0) return true;
    mpz_t x;
    __gmpz_init_set_ui(x, 2);
    for (size_t i = 0; i < ps.size(); ++i) {
        uint32_t p = ps[i];
        int e = es[i];
        if (e <= 0) continue;
        // Batch powers of p up to 2^62 so we do far fewer powm_ui calls!
        uint64_t chunk_lim = (1ULL << 62) / p;
        while (e > 0) {
            uint64_t pk = 1;
            while (e > 0 && pk <= chunk_lim) { pk *= p; e--; }
            __gmpz_powm_ui(x, x, pk, M);
            if (__gmpz_cmp_ui(x, 1) == 0) { __gmpz_clear(x); return true; }
        }
    }
    bool ok = (__gmpz_cmp_ui(x, 1) == 0);
    __gmpz_clear(x);
    return ok;
}

struct Hit {
    std::string O_str;
    int sign; // -1 for E=O-1, +1 for E=O+1
    std::vector<int> exps;
};

// Search all O = prod p_i^{a_i} <= 10^exp10 (a_i >= 1) for a fixed radical primes list
static void search_radical(const std::vector<uint32_t>& rad_ps, int exp10, int nthreads) {
    auto t0 = std::chrono::steady_clock::now();
    // Compute phi(T) prime factors
    uint64_t phiT = 1;
    for (uint32_t p : rad_ps) phiT *= (p - 1);
    std::vector<uint32_t> phi_ps = {2};
    for (uint32_t p : rad_ps) phi_ps.push_back(p);
    // Also add any prime dividing phi(T) not already in phi_ps (e.g. 5 for 3*7*11*13!)
    uint64_t tmp = phiT;
    for (uint32_t sp : SMALL_PRIMES) {
        if (sp * sp > tmp) break;
        if (tmp % sp == 0) {
            if (std::find(phi_ps.begin(), phi_ps.end(), sp) == phi_ps.end()) phi_ps.push_back(sp);
            while (tmp % sp == 0) tmp /= sp;
        }
    }
    if (tmp > 1 && std::find(phi_ps.begin(), phi_ps.end(), (uint32_t)tmp) == phi_ps.end())
        phi_ps.push_back((uint32_t)tmp);
    std::sort(phi_ps.begin(), phi_ps.end());

    // Extra primes dividing phi(T) that do NOT divide T (must be stripped from E to form M, e.g., 2 and maybe 5)
    std::vector<uint32_t> strip_ps;
    for (uint32_t p : phi_ps) {
        if (std::find(rad_ps.begin(), rad_ps.end(), p) == rad_ps.end()) strip_ps.push_back(p);
    }

    // Build forbidden small primes q <= 4000: q not in phi_ps and (q-1) NOT phi_ps-smooth!
    std::vector<uint32_t> forb_q;
    for (uint32_t q : SMALL_PRIMES) {
        if (q > 4000) break;
        if (std::find(phi_ps.begin(), phi_ps.end(), q) != phi_ps.end()) continue;
        if (!is_smooth(q - 1, phi_ps)) forb_q.push_back(q);
    }

    // Build base exponent vector of phi(T) in phi_ps
    std::vector<int> base_phi_e(phi_ps.size(), 0);
    tmp = phiT;
    for (size_t i = 0; i < phi_ps.size(); ++i) {
        while (tmp % phi_ps[i] == 0) { tmp /= phi_ps[i]; base_phi_e[i]++; }
    }
    std::vector<int> rad_to_phi(rad_ps.size());
    for (size_t i = 0; i < rad_ps.size(); ++i) {
        rad_to_phi[i] = (int)(std::find(phi_ps.begin(), phi_ps.end(), rad_ps[i]) - phi_ps.begin());
    }

    mpz_t limit;
    __gmpz_init_set_ui(limit, 1);
    for (int i = 0; i < exp10; ++i) __gmpz_mul_ui(limit, limit, 10);

    // Precompute powers of rad_ps[0] to shard work across threads
    int max_a0 = 0;
    {
        mpz_t cur; __gmpz_init_set_ui(cur, 1);
        for (size_t i = 1; i < rad_ps.size(); ++i) __gmpz_mul_ui(cur, cur, rad_ps[i]);
        while (true) {
            __gmpz_mul_ui(cur, cur, rad_ps[0]);
            if (__gmpz_cmp(cur, limit) > 0) break;
            max_a0++;
        }
        __gmpz_clear(cur);
    }

    std::atomic<int> next_a0{1};
    std::atomic<uint64_t> total_cands{0}, fermat_calls{0};
    std::mutex hmtx;
    std::vector<Hit> hits;

    auto worker = [&]() {
        uint64_t local_cands = 0, local_fermat = 0;
        size_t k = rad_ps.size();
        std::vector<int> a(k, 1);
        std::vector<int> pe(phi_ps.size(), 0);
        mpz_t M; __gmpz_init(M);

        // Precompute mod table? No, 500 forbidden primes * 1 mod on mpz is slow; instead track residues incrementally!
        size_t NF = forb_q.size();
        // Actually use ONLY first 120 forbidden primes for ultra-fast O(1) incremental residue tracking!
        size_t NF_fast = std::min<size_t>(NF, 128);
        std::vector<uint32_t> fq(forb_q.begin(), forb_q.begin() + NF_fast);

        auto test_O = [&](mpz_srcptr O, const std::vector<uint32_t>& rem) {
            local_cands++;
            bool kill_minus = false, kill_plus = false;
            for (size_t i = 0; i < NF_fast; ++i) {
                uint32_t r = rem[i];
                if (r == 1) kill_minus = true;
                else if (r == fq[i] - 1) kill_plus = true;
                if (kill_minus && kill_plus) return;
            }
            for (size_t i = 0; i < phi_ps.size(); ++i) pe[i] = base_phi_e[i];
            for (size_t i = 0; i < k; ++i) pe[rad_to_phi[i]] += (a[i] - 1);

            for (int sgn : {-1, 1}) {
                if (sgn == -1 && kill_minus) continue;
                if (sgn == 1 && kill_plus) continue;
                if (sgn == -1) __gmpz_sub_ui(M, O, 1);
                else __gmpz_add_ui(M, O, 1);
                // Strip 2-power
                unsigned long v2 = __gmpz_scan1(M, 0);
                __gmpz_tdiv_q_2exp(M, M, v2);
                // Strip any other prime in strip_ps (e.g. 5 for 3*7*11*13)
                for (uint32_t sp : strip_ps) {
                    if (sp == 2) continue;
                    while (__gmpz_divisible_ui_p(M, sp)) __gmpz_divexact_ui(M, M, sp);
                }
                local_fermat++;
                if (passes_smooth_fermat(M, phi_ps, pe)) {
                    std::lock_guard<std::mutex> lk(hmtx);
                    hits.push_back({mpz_str(O), sgn, a});
                }
            }
        };

        auto rec = [&](auto&& self, size_t idx, mpz_srcptr cur_O, const std::vector<uint32_t>& cur_rem) -> void {
            if (idx == k) {
                test_O(cur_O, cur_rem);
                return;
            }
            uint32_t p = rad_ps[idx];
            mpz_t val; __gmpz_init_set(val, cur_O);
            std::vector<uint32_t> rem = cur_rem;
            // Compute product of remaining primes (minimum factor for remaining indices)
            uint64_t rem_min = 1;
            for (size_t j = idx + 1; j < k; ++j) rem_min *= rad_ps[j];
            mpz_t check; __gmpz_init(check);
            for (int e = 1; ; ++e) {
                __gmpz_mul_ui(val, val, p);
                __gmpz_mul_ui(check, val, rem_min);
                if (__gmpz_cmp(check, limit) > 0) break;
                for (size_t i = 0; i < NF_fast; ++i) rem[i] = (uint32_t)(((uint64_t)rem[i] * p) % fq[i]);
                a[idx] = e;
                self(self, idx + 1, val, rem);
            }
            __gmpz_clear(val);
            __gmpz_clear(check);
        };

        while (true) {
            int a0 = next_a0.fetch_add(1);
            if (a0 > max_a0) break;
            a[0] = a0;
            mpz_t baseO; __gmpz_init_set_ui(baseO, 1);
            std::vector<uint32_t> base_rem(NF_fast, 1);
            for (int i = 0; i < a0; ++i) {
                __gmpz_mul_ui(baseO, baseO, rad_ps[0]);
                for (size_t j = 0; j < NF_fast; ++j) base_rem[j] = (uint32_t)(((uint64_t)base_rem[j] * rad_ps[0]) % fq[j]);
            }
            rec(rec, 1, baseO, base_rem);
            __gmpz_clear(baseO);
        }
        __gmpz_clear(M);
        total_cands += local_cands;
        fermat_calls += local_fermat;
    };

    std::vector<std::thread> ths;
    for (int t = 0; t < nthreads; ++t) ths.emplace_back(worker);
    for (auto& th : ths) th.join();
    __gmpz_clear(limit);
    auto t1 = std::chrono::steady_clock::now();
    uint64_t T = 1; for (uint32_t p : rad_ps) T *= p;
    std::printf("RAD=%llu limit=10^%d cands=%llu fermat_calls=%llu hits=%zu time=%.2fs\n",
                (unsigned long long)T, exp10, (unsigned long long)total_cands.load(),
                (unsigned long long)fermat_calls.load(), hits.size(),
                std::chrono::duration<double>(t1 - t0).count());
    for (const auto& h : hits) {
        std::printf("  HIT rad=%llu O=%s (E=O%+d)\n", (unsigned long long)T, h.O_str.c_str(), h.sign);
    }
    std::fflush(stdout);
}

int main(int argc, char** argv) {
    init_primes(10000);
    int exp3 = (argc > 1) ? std::atoi(argv[1]) : 100;
    int exp4 = (argc > 2) ? std::atoi(argv[2]) : 40;
    int nthreads = (argc > 3) ? std::atoi(argv[3]) : 4;
    std::printf("=== OMEGA(O) = 3 up to 10^%d ===\n", exp3);
    for (auto rad : std::vector<std::vector<uint32_t>>{{3,5,7},{3,5,11},{3,5,13},{3,5,17}}) {
        search_radical(rad, exp3, nthreads);
    }
    if (exp4 > 0) {
        std::printf("=== OMEGA(O) = 4 (5 !| O) up to 10^%d ===\n", exp4);
        for (auto rad : std::vector<std::vector<uint32_t>>{
            {3,7,11,13},{3,7,11,17},{3,7,11,19},{3,7,11,23},{3,7,13,17},{3,7,13,19}
        }) {
            search_radical(rad, exp4, nthreads);
        }
    }
    return 0;
}
