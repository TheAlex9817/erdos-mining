#include <algorithm>
#include <atomic>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <thread>
#include <vector>
using namespace std;
using u64 = uint64_t;
using u32 = uint32_t;

// Engine A for Erdos #700:
// Exact f(n) = min_{1 < k <= n/2} gcd(n, C(n, k)) for all composite n <= N.
// Uses:
//   1) Exact divisibility forcing: k*C(n,k) = n*C(n-1,k-1) => (n / gcd(n, C(n,k))) | k.
//   2) Legendre/Kummer digit-sum identity: v_p(C(n, k)) = (s_p(k) + s_p(n-k) - s_p(n)) / (p - 1),
//      with O(1) popcount for p = 2, and SPF sieve.
//   3) Ascending divisor order over g | n (2 <= g < U = n / Q(n)) with exact early exit.

static inline u32 digit_sum(u32 x, u32 p) {
    u32 s = 0;
    while (x) { s += x % p; x /= p; }
    return s;
}

static inline u32 v_p_binom_digitsum(u32 n, u32 k, u32 p, u32 sp_n) {
    if (p == 2) {
        return (u32)(__builtin_popcount(k) + __builtin_popcount(n - k) - (int)sp_n);
    }
    return (digit_sum(k, p) + digit_sum(n - k, p) - sp_n) / (p - 1);
}

struct Factor {
    u32 p, a, pa, sp_n;
};

struct BlockStats {
    u64 cnt_comp = 0;
    u64 cnt_a402267 = 0; // f(n) == n / Q(n) (Erdos-Szekeres / OEIS A402267)
    u64 cnt_bloom = 0;   // f(n) == n / P(n) (largest prime factor reading)
    u64 cnt_a402268 = 0; // f(n) > sqrt(n) (OEIS A402268)
    u64 sum_f = 0;
    u64 fnv = 14695981039346656037ULL;
    u32 max_f = 0, max_f_n = 0;
    double max_f_over_sqrt = 0.0; u32 max_f_over_sqrt_n = 0, max_f_over_sqrt_val = 0;
    double max_f_log2_over_n = 0.0; u32 max_f_log2_n = 0, max_f_log2_val = 0;
};

int main(int argc, char** argv) {
    u32 N = (argc > 1) ? (u32)strtoul(argv[1], nullptr, 10) : 100000U;
    auto t0 = chrono::steady_clock::now();

    vector<u32> spf(N + 1, 0);
    for (u32 i = 2; i <= N; ++i) spf[i] = i;
    for (u32 i = 2; (u64)i * i <= N; ++i) {
        if (spf[i] == i) {
            for (u32 j = i * i; j <= N; j += i) {
                if (spf[j] == j) spf[j] = i;
            }
        }
    }

    auto eval_f = [&](u32 n, Factor* fac, int& r, u32& Pmax, u32& Qmax) -> u32 {
        r = 0;
        u32 tmp = n;
        Pmax = 0; Qmax = 0;
        while (tmp > 1) {
            u32 p = spf[tmp], a = 0, pa = 1;
            while (tmp % p == 0) { tmp /= p; ++a; pa *= p; }
            u32 spn = (p == 2) ? (u32)__builtin_popcount(n) : digit_sum(n, p);
            fac[r++] = {p, a, pa, spn};
            if (p > Pmax) Pmax = p;
            if (pa > Qmax) Qmax = pa;
        }
        if (r == 1) {
            if (fac[0].a == 1) return 0; // prime
            return fac[0].p;             // prime power p^a (a >= 2)
        }
        if (r == 2 && fac[0].a == 1 && fac[1].a == 1) {
            return fac[0].p;             // semiprime pq (p < q)
        }
        u32 U = n / Qmax; // always achievable at k = Qmax <= n/2

        // Quick probe k = each prime power pa <= n/2 to tighten U immediately
        for (int i = 0; i < r; ++i) {
            u32 k = fac[i].pa;
            if (k > (n >> 1)) continue;
            u32 g = 1;
            for (int j = 0; j < r; ++j) {
                if (j == i) continue; // v_{p_i}(C(n, p_i^a_i)) == 0
                u32 v = min(fac[j].a, v_p_binom_digitsum(n, k, fac[j].p, fac[j].sp_n));
                for (u32 e = 0; e < v; ++e) g *= fac[j].p;
            }
            if (g < U) U = g;
        }

        // Generate all divisors g | n with 2 <= g < U
        u32 divs[1024];
        int nd = 1;
        divs[0] = 1;
        for (int i = 0; i < r; ++i) {
            int cur = nd;
            u32 pw = 1;
            for (u32 e = 1; e <= fac[i].a; ++e) {
                pw *= fac[i].p;
                for (int j = 0; j < cur; ++j) {
                    u64 v = (u64)divs[j] * pw;
                    if (v < U) divs[nd++] = (u32)v;
                }
            }
        }
        sort(divs, divs + nd);

        for (int idx = 1; idx < nd; ++idx) {
            u32 g = divs[idx];
            u32 d = n / g;
            // Primes where v_p(g) < a_i (need v_p(C(n, k)) <= b_i)
            u32 cp[12], cb[12], csp[12];
            int nc = 0;
            for (int i = 0; i < r; ++i) {
                u32 p = fac[i].p, b = 0, gtmp = g;
                while (gtmp % p == 0) { gtmp /= p; ++b; }
                if (b < fac[i].a) {
                    cp[nc] = p;
                    cb[nc] = b;
                    csp[nc] = fac[i].sp_n;
                    ++nc;
                }
            }
            u32 half = g >> 1;
            for (u32 t = 1; t <= half; ++t) {
                u32 k = t * d;
                bool ok = true;
                for (int j = 0; j < nc; ++j) {
                    if (v_p_binom_digitsum(n, k, cp[j], csp[j]) > cb[j]) {
                        ok = false;
                        break;
                    }
                }
                if (ok) return g;
            }
        }
        return U;
    };

    vector<u32> bounds;
    for (u32 b = 1000; b < N; b *= 10) bounds.push_back(b);
    bounds.push_back(N);

    const u32 BLK = 500000;
    u32 n_blks = (N + BLK - 1) / BLK;
    vector<BlockStats> bstats(n_blks);
    atomic<u32> next_blk{0};

    auto worker = [&]() {
        Factor fac[12];
        while (true) {
            u32 bid = next_blk.fetch_add(1);
            if (bid >= n_blks) break;
            u32 lo = max(4U, bid * BLK + 1);
            u32 hi = min(N, (bid + 1) * BLK);
            BlockStats st;
            for (u32 n = lo; n <= hi; ++n) {
                if (spf[n] == n) continue;
                int r; u32 Pmax, Qmax;
                u32 fn = eval_f(n, fac, r, Pmax, Qmax);
                ++st.cnt_comp;
                st.sum_f += fn;
                st.fnv ^= ((u64)n << 32) | (u64)fn;
                st.fnv *= 1099511628211ULL;
                if (fn == n / Qmax) ++st.cnt_a402267;
                if (fn == n / Pmax) ++st.cnt_bloom;
                if ((u64)fn * fn > (u64)n) ++st.cnt_a402268;
                if (fn > st.max_f) { st.max_f = fn; st.max_f_n = n; }
                double rat_s = (double)fn / sqrt((double)n);
                if (rat_s > st.max_f_over_sqrt) {
                    st.max_f_over_sqrt = rat_s;
                    st.max_f_over_sqrt_n = n;
                    st.max_f_over_sqrt_val = fn;
                }
                if (n >= 30) {
                    double lg = log((double)n);
                    double rat_l = (double)fn * lg * lg / (double)n;
                    if (rat_l > st.max_f_log2_over_n) {
                        st.max_f_log2_over_n = rat_l;
                        st.max_f_log2_n = n;
                        st.max_f_log2_val = fn;
                    }
                }
            }
            bstats[bid] = st;
        }
    };

    thread t0_th(worker), t1_th(worker);
    t0_th.join(); t1_th.join();

    auto t1 = chrono::steady_clock::now();
    cout << "ENGINE=A N=" << N << " elapsed_s=" << fixed << setprecision(3)
         << chrono::duration<double>(t1 - t0).count() << "\n";

    u64 c_comp = 0, c_267 = 0, c_blm = 0, c_268 = 0, sum_f = 0;
    u64 blk_hash = 14695981039346656037ULL;
    u32 max_f = 0, max_f_n = 0;
    double max_s = 0.0; u32 max_s_n = 0, max_s_v = 0;
    double max_l = 0.0; u32 max_l_n = 0, max_l_v = 0;

    Factor fac[12];
    size_t bi_dec = 0;
    for (u32 n = 4; n <= min(N, BLK); ++n) {
        if (spf[n] != n) {
            int r; u32 Pmax, Qmax;
            u32 fn = eval_f(n, fac, r, Pmax, Qmax);
            ++c_comp; sum_f += fn;
            if (fn == n / Qmax) ++c_267;
            if (fn == n / Pmax) ++c_blm;
            if ((u64)fn * fn > (u64)n) ++c_268;
            if (fn > max_f) { max_f = fn; max_f_n = n; }
            double rs = (double)fn / sqrt((double)n);
            if (rs > max_s) { max_s = rs; max_s_n = n; max_s_v = fn; }
            if (n >= 30) {
                double lg = log((double)n);
                double rl = (double)fn * lg * lg / (double)n;
                if (rl > max_l) { max_l = rl; max_l_n = n; max_l_v = fn; }
            }
        }
        if (bi_dec < bounds.size() && n == bounds[bi_dec]) {
            cout << "DEC X=" << bounds[bi_dec] << " comp=" << c_comp
                 << " A402267=" << c_267 << " Bloom=" << c_blm << " A402268=" << c_268
                 << " sum_f=" << sum_f << " max_f=" << max_f << "@" << max_f_n
                 << " max_f_sqrt=" << setprecision(6) << max_s << "@" << max_s_n << "(" << max_s_v << ")"
                 << " max_f_log2_n=" << max_l << "@" << max_l_n << "(" << max_l_v << ")\n";
            ++bi_dec;
        }
    }
    blk_hash ^= bstats[0].fnv; blk_hash *= 1099511628211ULL;

    for (u32 bid = 1; bid < n_blks; ++bid) {
        const auto& st = bstats[bid];
        c_comp += st.cnt_comp;
        c_267 += st.cnt_a402267;
        c_blm += st.cnt_bloom;
        c_268 += st.cnt_a402268;
        sum_f += st.sum_f;
        blk_hash ^= st.fnv; blk_hash *= 1099511628211ULL;
        if (st.max_f > max_f) { max_f = st.max_f; max_f_n = st.max_f_n; }
        if (st.max_f_over_sqrt > max_s) {
            max_s = st.max_f_over_sqrt; max_s_n = st.max_f_over_sqrt_n; max_s_v = st.max_f_over_sqrt_val;
        }
        if (st.max_f_log2_over_n > max_l) {
            max_l = st.max_f_log2_over_n; max_l_n = st.max_f_log2_n; max_l_v = st.max_f_log2_val;
        }
        u32 hi = min(N, (bid + 1) * BLK);
        while (bi_dec < bounds.size() && hi >= bounds[bi_dec]) {
            cout << "DEC X=" << bounds[bi_dec] << " comp=" << c_comp
                 << " A402267=" << c_267 << " Bloom=" << c_blm << " A402268=" << c_268
                 << " sum_f=" << sum_f << " max_f=" << max_f << "@" << max_f_n
                 << " max_f_sqrt=" << setprecision(6) << max_s << "@" << max_s_n << "(" << max_s_v << ")"
                 << " max_f_log2_n=" << max_l << "@" << max_l_n << "(" << max_l_v << ")\n";
            ++bi_dec;
        }
    }
    cout << "HASH=" << hex << blk_hash << dec << "\n";
    return 0;
}
