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

// Engine B for Erdos #700 (completely independent implementation):
// Direct Kummer base-p carry counting (NO Base-p Subdigit Theorem, NO semiprime shortcut,
// NO gcd(t,g)==1 filter). Evaluates exact gcd(n, C(n, k)) directly via Kummer's theorem
// over candidate multiples k = t*(n/g) using independent largest-prime-factor sieve!

static inline u32 kummer_carries(u32 k, u32 n_minus_k, u32 p, u32 cap) {
    u32 carries = 0, c = 0;
    while ((k || n_minus_k) && carries < cap) {
        u32 s = (k % p) + (n_minus_k % p) + c;
        if (s >= p) { c = 1; ++carries; }
        else c = 0;
        k /= p;
        n_minus_k /= p;
    }
    return carries;
}

struct Factor { u32 p, a, pa; };

int main(int argc, char** argv) {
    u32 N = (argc > 1) ? (u32)strtoul(argv[1], nullptr, 10) : 100000U;
    auto t0 = chrono::steady_clock::now();

    // Independent largest-prime-factor (LPF) sieve (not SPF!)
    vector<u32> lpf(N + 1, 0);
    for (u32 i = 2; i <= N; ++i) {
        if (lpf[i] == 0) {
            for (u32 j = i; j <= N; j += i) lpf[j] = i;
        }
    }

    auto eval_gcd = [](u32 n, u32 k, const Factor* fac, int r) -> u32 {
        u32 g = 1;
        u32 nk = n - k;
        for (int i = 0; i < r; ++i) {
            u32 c = kummer_carries(k, nk, fac[i].p, fac[i].a);
            for (u32 j = 0; j < c; ++j) g *= fac[i].p;
        }
        return g;
    };

    auto eval_f = [&](u32 n, Factor* fac, int& r, u32& Pmax, u32& Qmax) -> u32 {
        r = 0;
        u32 tmp = n;
        Pmax = 0; Qmax = 0;
        while (tmp > 1) {
            u32 p = lpf[tmp], a = 0, pa = 1;
            while (tmp % p == 0) { tmp /= p; ++a; pa *= p; }
            fac[r++] = {p, a, pa};
            if (p > Pmax) Pmax = p;
            if (pa > Qmax) Qmax = pa;
        }
        if (r == 1) {
            if (fac[0].a == 1) return 0;
            // Direct check at k = p^(a-1)
            return eval_gcd(n, fac[0].pa / fac[0].p, fac, r);
        }
        // Start with k = Qmax (always <= n/2 for non-prime-power)
        u32 best = eval_gcd(n, Qmax, fac, r);

        // Also test k = each prime power pa (which can shrink best immediately)
        for (int i = 0; i < r; ++i) {
            if (fac[i].pa <= (n >> 1)) {
                u32 v = eval_gcd(n, fac[i].pa, fac, r);
                if (v < best) best = v;
            }
        }

        // Enumerate all divisors g < best in ascending order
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
                    if (v < best) divs[nd++] = (u32)v;
                }
            }
        }
        sort(divs, divs + nd);

        for (int idx = 1; idx < nd; ++idx) {
            u32 g = divs[idx];
            if (g >= best) break;
            u32 d = n / g;
            u32 half = g >> 1;
            for (u32 t = 1; t <= half; ++t) {
                u32 k = t * d;
                u32 v = eval_gcd(n, k, fac, r);
                if (v < best) {
                    best = v;
                    if (best == g) return best;
                }
            }
        }
        return best;
    };

    const u32 BLK = 500000;
    u32 n_blks = (N + BLK - 1) / BLK;
    struct BS { u64 comp = 0, a267 = 0, blm = 0, a268 = 0, sum_f = 0, fnv = 14695981039346656037ULL; };
    vector<BS> bstats(n_blks);
    atomic<u32> next_blk{0};

    auto worker = [&]() {
        Factor fac[12];
        while (true) {
            u32 bid = next_blk.fetch_add(1);
            if (bid >= n_blks) break;
            u32 lo = max(4U, bid * BLK + 1);
            u32 hi = min(N, (bid + 1) * BLK);
            BS st;
            for (u32 n = lo; n <= hi; ++n) {
                if (lpf[n] == n) continue;
                int r; u32 Pmax, Qmax;
                u32 fn = eval_f(n, fac, r, Pmax, Qmax);
                ++st.comp;
                st.sum_f += fn;
                st.fnv ^= ((u64)n << 32) | (u64)fn;
                st.fnv *= 1099511628211ULL;
                if (fn == n / Qmax) ++st.a267;
                if (fn == n / Pmax) ++st.blm;
                if ((u64)fn * fn > (u64)n) ++st.a268;
            }
            bstats[bid] = st;
        }
    };

    thread t0_th(worker), t1_th(worker);
    t0_th.join(); t1_th.join();

    u64 c_comp = 0, c_267 = 0, c_blm = 0, c_268 = 0, sum_f = 0;
    u64 blk_hash = 14695981039346656037ULL;
    for (u32 bid = 0; bid < n_blks; ++bid) {
        c_comp += bstats[bid].comp;
        c_267 += bstats[bid].a267;
        c_blm += bstats[bid].blm;
        c_268 += bstats[bid].a268;
        sum_f += bstats[bid].sum_f;
        blk_hash ^= bstats[bid].fnv;
        blk_hash *= 1099511628211ULL;
    }

    auto t1 = chrono::steady_clock::now();
    cout << "ENGINE=B N=" << N << " comp=" << c_comp
         << " A402267=" << c_267 << " Bloom=" << c_blm << " A402268=" << c_268
         << " sum_f=" << sum_f << " HASH=" << hex << blk_hash << dec
         << " elapsed_s=" << fixed << setprecision(3)
         << chrono::duration<double>(t1 - t0).count() << "\n";
    return 0;
}
