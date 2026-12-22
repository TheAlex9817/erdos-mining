// search699.cpp -- exact C++17 port of erdos/699/src/search699.py
//
// Erdos-Szekeres #699 (p >= i statement): for every 1 <= i < j <= n/2 there
// is a prime p >= i with p | gcd(C(n,i), C(n,j)).
//
// Same domain, lemmas (Z/P/S/I), pruning counters and JSON layout as the
// Python sweep.  The big-integer gcd decision is replaced by an exact
// prime-valuation decision (Legendre / Kummer):
//
//   v_p(C(n,k)) = sum_{m>=1} ( floor(n/p^m) - floor(k/p^m) - floor((n-k)/p^m) )
//
// and, for p > k,  p | C(n,k)  <=>  n mod p < k  (only m = 1 can carry,
// because n mod p^m >= n mod p for every m).
//
// A triple is a counterexample iff no prime p >= i (variant ge) or p > i
// (variant gt) divides both binomials.  With the filters on and i in the
// checked range no witness p > j exists (see MINI-INFORME.md), so the scan
// is restricted to primes p in [i,j] (ge) or (i,j] (gt).  --no-filters scans
// every prime p in [i,n], the literal definition.
//
// Build:  g++ -O3 -std=c++17 -pthread -o build/search699 search699.cpp
// Usage:  ./build/search699 --J 1000 --rows --threads 4
#include <algorithm>
#include <array>
#include <atomic>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <thread>
#include <utility>
#include <vector>

using u32 = uint32_t;
using u64 = uint64_t;

// ---------------------------------------------------------------- sieve ---

static std::vector<u32> primes_up_to(u32 N) {
    std::vector<char> composite(N + 1, 0);
    std::vector<u32> primes;
    for (u32 k = 2; k <= N; ++k) {
        if (composite[k]) continue;
        primes.push_back(k);
        if ((u64)k * k <= N)
            for (u64 m = (u64)k * k; m <= N; m += k) composite[(size_t)m] = 1;
    }
    return primes;
}

static std::vector<u32> prev_prime_array(u32 N, const std::vector<u32>& primes) {
    std::vector<u32> prev(N + 1, 0);
    size_t idx = 0;
    u32 last = 0;
    for (u32 m = 0; m <= N; ++m) {
        if (idx < primes.size() && primes[idx] == m) { last = m; ++idx; }
        prev[m] = last;
    }
    return prev;
}

static std::vector<u32> largest_prime_factor_array(
    u32 N, const std::vector<u32>& primes) {
    std::vector<u32> lpf(N + 1, 1);
    for (u32 p : primes) {
        if (p > N) break;
        for (u32 m = p; m <= N; m += p) lpf[m] = p;
    }
    return lpf;
}

static u64 isqrt_u64(u64 x) {
    u64 r = (u64)std::sqrt((long double)x);
    while (r > 0 && r * r > x) --r;
    while ((r + 1) * (r + 1) <= x) ++r;
    return r;
}

static inline u64 ceil_sqrt(u64 x) {
    u64 r = isqrt_u64(x);
    return r * r == x ? r : r + 1;
}

// ------------------------------------------------------- p-adic helpers ---

// v_p(C(n,k)), exact (Legendre / Kummer: number of carries).
static inline u32 vp_binom(u64 n, u64 k, u64 p) {
    u32 v = 0;
    u64 q = p;
    while (q <= n) {
        v += (u32)(n / q - k / q - (n - k) / q);
        if (q > n / p) break;  // q * p would exceed n
        q *= p;
    }
    return v;
}

// Does p (prime) divide C(n,k)?  Exact and cheap: for p > k only the first
// base-p digit can produce a carry, so it is n mod p < k; otherwise test the
// Kummer carry condition k mod p^m > n mod p^m for each power p^m <= n.
static inline bool binom_divisible(u64 n, u64 k, u64 p) {
    if (p > k) return (n % p) < k;
    u64 q = p;
    while (q <= n) {
        if (k % q > n % q) return true;
        if (q > n / p) break;
        q *= p;
    }
    return false;
}

// ---------------------------------------------------------- minimal big ---
// Just enough for the exact decimal value of a counterexample gcd:
// little-endian base-1e9 limbs, multiplication by a small prime.
struct BigNat {
    static const u32 BASE = 1000000000u;
    std::vector<u32> d;  // empty means 0
    explicit BigNat(u64 v = 1) {
        while (v) { d.push_back((u32)(v % BASE)); v /= BASE; }
    }
    void mul(u32 m) {
        u64 carry = 0;
        for (u32& x : d) {
            u64 cur = (u64)x * m + carry;
            x = (u32)(cur % BASE);
            carry = cur / BASE;
        }
        while (carry) { d.push_back((u32)(carry % BASE)); carry /= BASE; }
    }
    std::string str() const {
        if (d.empty()) return "0";
        std::string s = std::to_string(d.back());
        for (size_t i = d.size() - 1; i-- > 0;) {
            std::string t = std::to_string(d[i]);
            s += std::string(9 - t.size(), '0') + t;
        }
        return s;
    }
};

// --------------------------------------------------------------- sha256 ---
// Standard FIPS 180-4, used only to reproduce the Python rows digest
// sha256(json.dumps(rows[2..J], sort_keys=True)); audited by --selftest.
struct Sha256 {
    u32 h[8] = {0x6a09e667u, 0xbb67ae85u, 0x3c6ef372u, 0xa54ff53au,
                0x510e527fu, 0x9b05688cu, 0x1f83d9abu, 0x5be0cd19u};
    unsigned char buf[64];
    size_t buflen = 0;
    u64 total = 0;

    static u32 rotr(u32 x, int c) { return (x >> c) | (x << (32 - c)); }

    void block(const unsigned char* p) {
        static const u32 K[64] = {
            0x428a2f98u, 0x71374491u, 0xb5c0fbcfu, 0xe9b5dba5u,
            0x3956c25bu, 0x59f111f1u, 0x923f82a4u, 0xab1c5ed5u,
            0xd807aa98u, 0x12835b01u, 0x243185beu, 0x550c7dc3u,
            0x72be5d74u, 0x80deb1feu, 0x9bdc06a7u, 0xc19bf174u,
            0xe49b69c1u, 0xefbe4786u, 0x0fc19dc6u, 0x240ca1ccu,
            0x2de92c6fu, 0x4a7484aau, 0x5cb0a9dcu, 0x76f988dau,
            0x983e5152u, 0xa831c66du, 0xb00327c8u, 0xbf597fc7u,
            0xc6e00bf3u, 0xd5a79147u, 0x06ca6351u, 0x14292967u,
            0x27b70a85u, 0x2e1b2138u, 0x4d2c6dfcu, 0x53380d13u,
            0x650a7354u, 0x766a0abbu, 0x81c2c92eu, 0x92722c85u,
            0xa2bfe8a1u, 0xa81a664bu, 0xc24b8b70u, 0xc76c51a3u,
            0xd192e819u, 0xd6990624u, 0xf40e3585u, 0x106aa070u,
            0x19a4c116u, 0x1e376c08u, 0x2748774cu, 0x34b0bcb5u,
            0x391c0cb3u, 0x4ed8aa4au, 0x5b9cca4fu, 0x682e6ff3u,
            0x748f82eeu, 0x78a5636fu, 0x84c87814u, 0x8cc70208u,
            0x90befffau, 0xa4506cebu, 0xbef9a3f7u, 0xc67178f2u};
        u32 w[64];
        for (int i = 0; i < 16; ++i)
            w[i] = ((u32)p[4 * i] << 24) | ((u32)p[4 * i + 1] << 16) |
                   ((u32)p[4 * i + 2] << 8) | (u32)p[4 * i + 3];
        for (int i = 16; i < 64; ++i) {
            u32 s0 = rotr(w[i - 15], 7) ^ rotr(w[i - 15], 18) ^ (w[i - 15] >> 3);
            u32 s1 = rotr(w[i - 2], 17) ^ rotr(w[i - 2], 19) ^ (w[i - 2] >> 10);
            w[i] = w[i - 16] + s0 + w[i - 7] + s1;
        }
        u32 a = h[0], b = h[1], c = h[2], d = h[3];
        u32 e = h[4], f = h[5], g = h[6], hh = h[7];
        for (int i = 0; i < 64; ++i) {
            u32 S1 = rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25);
            u32 ch = (e & f) ^ (~e & g);
            u32 t1 = hh + S1 + ch + K[i] + w[i];
            u32 S0 = rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22);
            u32 maj = (a & b) ^ (a & c) ^ (b & c);
            u32 t2 = S0 + maj;
            hh = g; g = f; f = e; e = d + t1;
            d = c; c = b; b = a; a = t1 + t2;
        }
        h[0] += a; h[1] += b; h[2] += c; h[3] += d;
        h[4] += e; h[5] += f; h[6] += g; h[7] += hh;
    }

    void update(const void* data, size_t n) {
        const unsigned char* p = (const unsigned char*)data;
        total += n;
        while (n) {
            size_t take = std::min(n, sizeof(buf) - buflen);
            std::memcpy(buf + buflen, p, take);
            buflen += take; p += take; n -= take;
            if (buflen == 64) { block(buf); buflen = 0; }
        }
    }

    void update(const std::string& s) { update(s.data(), s.size()); }

    std::string hex() {  // finalizes: call once per object
        u64 bits = total * 8;
        unsigned char pad = 0x80;
        update(&pad, 1);
        unsigned char zero = 0;
        while (buflen != 56) update(&zero, 1);
        unsigned char lenbuf[8];
        for (int i = 0; i < 8; ++i)
            lenbuf[i] = (unsigned char)(bits >> (56 - 8 * i));
        update(lenbuf, 8);
        static const char* H = "0123456789abcdef";
        std::string s;
        for (int i = 0; i < 8; ++i)
            for (int b = 28; b >= 0; b -= 4) s += H[(h[i] >> b) & 15];
        return s;
    }
};

// ---------------------------------------------------------------- sweep ---

struct Options {
    u32 J = 100;
    u32 mult = 1;
    bool variant_gt = false;  // gt: need p > i (control); ge: p >= i (problem)
    bool filters = true;
    bool rows_out = false;
    u32 threads = 1;
    u64 n_begin = 4;
    u64 n_end = 0;  // 0 => mult*J*J + 1 (exclusive)
};

struct Row {
    u64 j = 0, n_lo = 0, n_hi = 0;
    u64 triples = 0, checked = 0, pruned_P = 0, pruned_S = 0, pruned_I = 0,
        cex = 0;
};

struct Cex {
    u64 n, i, j;
    std::string g;
};

struct Chunk {
    std::vector<Row> rows;
    std::vector<Cex> cex;
    u64 prime_tests = 0;
};

// Exact decimal value of gcd(C(n,i), C(n,j)) and its factorization.
static void gcd_factors(u64 n, u64 i, u64 j, const std::vector<u32>& primes,
                        BigNat& g, std::vector<std::pair<u32, u32>>& fac) {
    g = BigNat(1);
    fac.clear();
    for (u32 p : primes) {
        if (p > n) break;
        const u32 a = vp_binom(n, i, p);
        const u32 b = vp_binom(n, j, p);
        const u32 e = std::min(a, b);
        if (!e) continue;
        fac.push_back({p, e});
        for (u32 t = 0; t < e; ++t) g.mul(p);
    }
}

// Is there a prime p in primes[lo..hi) dividing both C(n,i) and C(n,j)?
static inline bool witness_in_range(u64 n, u64 i, u64 j,
                                    const std::vector<u32>& primes,
                                    size_t lo, size_t hi, u64& tests) {
    for (size_t idx = lo; idx < hi; ++idx) {
        const u64 p = primes[idx];
        ++tests;
        if (p > i) {
            if (n % p >= i) continue;  // p does not divide C(n,i)
            if (binom_divisible(n, j, p)) return true;
        } else {  // p == i (ge only): general test on both sides
            if (binom_divisible(n, i, p) && binom_divisible(n, j, p))
                return true;
        }
    }
    return false;
}

// Sweep n in [n_begin, n_end) with the exact loop and counter structure of
// search699.sweep().  pidx_ge[x] = index of the first prime >= x and
// pidx_gt[x] = index of the first prime > x.
static Chunk sweep_range(u64 n_begin, u64 n_end, const Options& opt,
                         const std::vector<u32>& primes,
                         const std::vector<u32>& prev,
                         const std::vector<u32>& lpf,
                         const std::vector<u32>& pidx_ge,
                         const std::vector<u32>& pidx_gt) {
    const u32 J = opt.J;
    const u32 mult = opt.mult;
    Chunk out;
    out.rows.resize(J + 1);
    for (u32 j = 0; j <= J; ++j) {
        out.rows[j].j = j;
        out.rows[j].n_lo = 2ull * j;
        out.rows[j].n_hi = (u64)j * j * mult;
    }
    Row* rows = out.rows.data();
    for (u64 n = n_begin; n < n_end; ++n) {
        const u32 nn = (u32)n;
        const u32 h = nn - prev[nn];
        const u32 jlo =
            std::max<u32>(2, (u32)ceil_sqrt((nn + mult - 1) / mult));
        const u32 jhi = std::min<u32>(J, nn / 2);
        if (jlo > jhi) continue;
        u32 j0 = jlo;
        if (opt.filters) {
            const u32 t = std::max(lpf[nn], lpf[nn - 1]);
            if (t > j0) j0 = t;
        }
        for (u32 j = jlo; j < j0 && j <= jhi; ++j) {
            Row& row = rows[j];
            row.triples += j - 2;
            if (h < 1) row.pruned_P += j - 2;
            else row.pruned_S += j - 2;
        }
        if (j0 > jhi) continue;
        size_t p_end_nf = 0;
        if (!opt.filters)
            p_end_nf = (size_t)(std::upper_bound(primes.begin(),
                                                primes.end(), nn) -
                                primes.begin());
        for (u32 j = j0; j <= jhi; ++j) {
            Row& row = rows[j];
            row.triples += j - 2;
            if (h < 1) { row.pruned_P += j - 2; continue; }
            const u32 imax = opt.filters ? std::min<u32>(j - 1, h) : (j - 1);
            if (imax < 2) { row.pruned_P += j - 2; continue; }
            u32 hi_i;
            if (opt.filters) {
                u32 r = 2;
                while (r <= imax && lpf[nn - r] <= j) ++r;
                hi_i = std::min(imax, r);
            } else {
                hi_i = imax;
            }
            row.checked += hi_i - 1;
            row.pruned_I += imax - hi_i;
            row.pruned_P += (j - 1) - imax;
            const size_t p_hi = opt.filters ? pidx_gt[j] : p_end_nf;
            for (u32 i = 2; i <= hi_i; ++i) {
                const size_t p_lo = opt.variant_gt ? pidx_gt[i] : pidx_ge[i];
                if (witness_in_range(nn, i, j, primes, p_lo, p_hi,
                                     out.prime_tests))
                    continue;
                ++row.cex;
                Cex c;
                c.n = nn; c.i = i; c.j = j;
                BigNat g;
                std::vector<std::pair<u32, u32>> fac;
                gcd_factors(nn, i, j, primes, g, fac);
                c.g = g.str();
                out.cex.push_back(std::move(c));
            }
        }
    }
    return out;
}

struct Summary {
    std::vector<Row> rows;
    std::vector<Cex> cex;
    u64 prime_tests = 0;
    double elapsed_s = 0.0;
};

static Summary run_sweep(const Options& opt, const std::vector<u32>& primes,
                         const std::vector<u32>& prev,
                         const std::vector<u32>& lpf,
                         const std::vector<u32>& pidx_ge,
                         const std::vector<u32>& pidx_gt, u64 n_begin,
                         u64 n_end) {
    const auto t0 = std::chrono::steady_clock::now();
    Summary sum;
    sum.rows.resize(opt.J + 1);
    for (u32 j = 0; j <= opt.J; ++j) {
        sum.rows[j].j = j;
        sum.rows[j].n_lo = 2ull * j;
        sum.rows[j].n_hi = (u64)j * j * opt.mult;
    }
    const u64 count = n_end > n_begin ? n_end - n_begin : 0;
    u32 T = std::min<u32>(std::max<u32>(1, opt.threads), 64);
    if (count == 0) T = 1;
    // Several chunks per thread for load balance; chunks are merged in order,
    // so the result does not depend on scheduling or on the thread count.
    const u32 nchunks = T == 1 ? 1 : T * 8;
    std::vector<std::pair<u64, u64>> chunks;
    if (count) {
        const u64 step = std::max<u64>(1, (count + nchunks - 1) / nchunks);
        for (u64 a = n_begin; a < n_end; a += step)
            chunks.push_back({a, std::min(n_end, a + step)});
    } else {
        chunks.push_back({n_begin, n_begin});
    }
    std::vector<Chunk> results(chunks.size());
    std::atomic<size_t> next{0};
    auto worker = [&]() {
        for (;;) {
            const size_t k = next.fetch_add(1);
            if (k >= chunks.size()) break;
            results[k] = sweep_range(chunks[k].first, chunks[k].second, opt,
                                     primes, prev, lpf, pidx_ge, pidx_gt);
        }
    };
    if (T <= 1) {
        worker();
    } else {
        std::vector<std::thread> pool;
        pool.reserve(T);
        for (u32 t = 0; t < T; ++t) pool.emplace_back(worker);
        for (auto& th : pool) th.join();
    }
    for (const Chunk& c : results) {
        for (u32 j = 0; j <= opt.J; ++j) {
            Row& a = sum.rows[j];
            const Row& b = c.rows[j];
            a.triples += b.triples;
            a.checked += b.checked;
            a.pruned_P += b.pruned_P;
            a.pruned_S += b.pruned_S;
            a.pruned_I += b.pruned_I;
            a.cex += b.cex;
        }
        sum.cex.insert(sum.cex.end(), c.cex.begin(), c.cex.end());
        sum.prime_tests += c.prime_tests;
    }
    const auto t1 = std::chrono::steady_clock::now();
    sum.elapsed_s = std::chrono::duration<double>(t1 - t0).count();
    return sum;
}

// ------------------------------------------------------------- reporting ---

static std::string row_json(const Row& r) {
    return "{\"cex\": " + std::to_string(r.cex) +
           ", \"checked\": " + std::to_string(r.checked) +
           ", \"j\": " + std::to_string(r.j) +
           ", \"n_hi\": " + std::to_string(r.n_hi) +
           ", \"n_lo\": " + std::to_string(r.n_lo) +
           ", \"pruned_I\": " + std::to_string(r.pruned_I) +
           ", \"pruned_P\": " + std::to_string(r.pruned_P) +
           ", \"pruned_S\": " + std::to_string(r.pruned_S) +
           ", \"triples\": " + std::to_string(r.triples) + "}";
}

// Byte-identical to Python json.dumps([rows[j] for j in range(2, J+1)],
// sort_keys=True): the input of the reference rows digest.
static std::string rows_canonical_json(const std::vector<Row>& rows, u32 J) {
    std::string s = "[";
    for (u32 j = 2; j <= J; ++j) {
        if (j > 2) s += ", ";
        s += row_json(rows[j]);
    }
    s += "]";
    return s;
}

static void print_summary(const Options& opt, const Summary& sum, u64 n_begin,
                          u64 n_end, double sieve_s) {
    u64 triples = 0, checked = 0, pP = 0, pS = 0, pI = 0, cex = 0;
    for (const Row& r : sum.rows) {
        triples += r.triples;
        checked += r.checked;
        pP += r.pruned_P;
        pS += r.pruned_S;
        pI += r.pruned_I;
        cex += r.cex;
    }
    for (u32 j = 1; j <= opt.J; ++j) {
        const Row& r = sum.rows[j];
        if (r.triples != r.checked + r.pruned_P + r.pruned_S + r.pruned_I) {
            std::fprintf(stderr, "internal error: row %u does not partition\n", j);
            std::exit(3);
        }
        if (r.cex > r.checked) {
            std::fprintf(stderr, "internal error: row %u has cex > checked\n", j);
            std::exit(3);
        }
    }
    Sha256 sha;
    sha.update(rows_canonical_json(sum.rows, opt.J));
    const std::string digest = sha.hex();
    std::printf("{\n");
    std::printf("  \"J\": %u,\n", opt.J);
    std::printf("  \"cases_total\": %llu,\n", (unsigned long long)triples);
    std::printf("  \"checked\": %llu,\n", (unsigned long long)checked);
    std::printf("  \"counterexample_count\": %llu,\n", (unsigned long long)cex);
    std::printf("  \"counterexamples\": [");
    for (size_t k = 0; k < sum.cex.size(); ++k) {
        const Cex& c = sum.cex[k];
        std::printf("%s\n    {\"g\": \"%s\", \"i\": %llu, \"j\": %llu, "
                    "\"n\": %llu}", k ? "," : "", c.g.c_str(),
                    (unsigned long long)c.i, (unsigned long long)c.j,
                    (unsigned long long)c.n);
    }
    if (!sum.cex.empty()) std::printf("\n  ");
    std::printf("],\n");
    std::printf("  \"elapsed_s\": %.3f,\n", sum.elapsed_s + sieve_s);
    std::printf("  \"elapsed_sweep_s\": %.3f,\n", sum.elapsed_s);
    std::printf("  \"engine\": \"prime-valuations\",\n");
    std::printf("  \"filters\": %s,\n", opt.filters ? "true" : "false");
    std::printf("  \"mult\": %u,\n", opt.mult);
    std::printf("  \"n_max\": %llu,\n",
                (unsigned long long)((u64)opt.J * opt.J * opt.mult));
    std::printf("  \"n_range\": [%llu, %llu],\n", (unsigned long long)n_begin,
                (unsigned long long)(n_end ? n_end - 1 : 0));
    std::printf("  \"nodes_decided\": %llu,\n", (unsigned long long)checked);
    std::printf("  \"prime_tests\": %llu,\n", (unsigned long long)sum.prime_tests);
    std::printf("  \"pruned_I\": %llu,\n", (unsigned long long)pI);
    std::printf("  \"pruned_P\": %llu,\n", (unsigned long long)pP);
    std::printf("  \"pruned_S\": %llu,\n", (unsigned long long)pS);
    std::printf("  \"rows_digest_sha256\": \"%s\",\n", digest.c_str());
    std::printf("  \"threads\": %u,\n",
                std::min<u32>(std::max<u32>(1, opt.threads), 64));
    std::printf("  \"triples_total\": %llu,\n", (unsigned long long)triples);
    std::printf("  \"variant\": \"%s\"", opt.variant_gt ? "gt" : "ge");
    if (opt.rows_out) {
        std::printf(",\n  \"rows\": [\n");
        for (u32 j = 2; j <= opt.J; ++j)
            std::printf("    %s%s\n", row_json(sum.rows[j]).c_str(),
                        j < opt.J ? "," : "");
        std::printf("  ]");
    }
    std::printf("\n}\n");
}

// -------------------------------------------------------------- commands ---

struct DecideResult {
    std::string g;
    std::vector<std::pair<u32, u32>> fac;
    u32 big = 0;  // largest prime dividing gcd(C(n,i), C(n,j)); 0 if g == 1
};

static DecideResult decide_triple(u64 n, u64 i, u64 j,
                                  const std::vector<u32>& primes) {
    DecideResult out;
    BigNat g(1);
    for (u32 p : primes) {
        if (p > n) break;
        const u32 a = vp_binom(n, i, p);
        const u32 b = vp_binom(n, j, p);
        const u32 e = std::min(a, b);
        if (!e) continue;
        out.fac.push_back({p, e});
        out.big = p;
        for (u32 t = 0; t < e; ++t) g.mul(p);
    }
    out.g = g.str();
    return out;
}

static int cmd_decide(u64 n, u64 i, u64 j) {
    if (!(1 <= i && i < j && j <= n)) {
        std::fprintf(stderr, "--decide needs 1 <= i < j <= n\n");
        return 2;
    }
    const std::vector<u32> primes = primes_up_to((u32)n);
    const DecideResult r = decide_triple(n, i, j, primes);
    std::printf("{\"n\": %llu, \"i\": %llu, \"j\": %llu, \"g\": \"%s\", "
                "\"cex_ge\": %s, \"cex_gt\": %s, \"factors\": [",
                (unsigned long long)n, (unsigned long long)i,
                (unsigned long long)j, r.g.c_str(),
                r.big < i ? "true" : "false",
                r.big <= i ? "true" : "false");
    for (size_t t = 0; t < r.fac.size(); ++t)
        std::printf("%s[%u, %u]", t ? ", " : "", r.fac[t].first,
                    r.fac[t].second);
    std::printf("]}\n");
    return 0;
}

static int cmd_decide_batch() {
    std::vector<std::array<u64, 3>> triples;
    u64 n, i, j;
    while (std::scanf("%llu %llu %llu", &n, &i, &j) == 3)
        triples.push_back({n, i, j});
    u64 nmax = 0;
    for (const auto& t : triples) nmax = std::max(nmax, t[0]);
    const std::vector<u32> primes = primes_up_to((u32)nmax);
    for (const auto& t : triples) {
        const DecideResult r = decide_triple(t[0], t[1], t[2], primes);
        std::printf("%llu %llu %llu %s %d %d\n", (unsigned long long)t[0],
                    (unsigned long long)t[1], (unsigned long long)t[2],
                    r.g.c_str(), (int)(r.big < t[1]), (int)(r.big <= t[1]));
    }
    return 0;
}

static int cmd_literal_scan(u64 N) {
    const std::vector<u32> primes = primes_up_to((u32)N);
    u64 count = 0;
    bool first = true;
    for (u64 n = 4; n <= N; ++n)
        for (u64 j = 2; j <= n; ++j)
            for (u64 i = 1; i < j; ++i) {
                const DecideResult r = decide_triple(n, i, j, primes);
                if (r.big >= i) continue;  // not a counterexample
                ++count;
                if (first) {
                    std::printf("first: (%llu,%llu,%llu) g=%s\n",
                                (unsigned long long)n,
                                (unsigned long long)i,
                                (unsigned long long)j, r.g.c_str());
                    first = false;
                }
                std::printf("cex (%llu,%llu,%llu) g=%s\n",
                            (unsigned long long)n, (unsigned long long)i,
                            (unsigned long long)j, r.g.c_str());
            }
    std::printf("total: %llu counterexamples in the literal domain "
                "i<j<=n<=%llu\n", (unsigned long long)count,
                (unsigned long long)N);
    return 0;
}

// Exhaustive audit of the j <= J window with full prime factorization of
// every gcd (the V6 test of verify699.py, on the C++ side).
static int cmd_audit(u32 J) {
    const std::vector<u32> primes = primes_up_to(J * J);
    u64 seen = 0;
    for (u32 j = 2; j <= J; ++j)
        for (u64 n = 2ull * j; n <= (u64)j * j; ++n)
            for (u64 i = 1; i < j; ++i) {
                const DecideResult r = decide_triple(n, i, j, primes);
                ++seen;
                if (r.big < i) {
                    std::printf("COUNTEREXAMPLE %llu %llu %llu g=%s\n",
                                (unsigned long long)n,
                                (unsigned long long)i,
                                (unsigned long long)j, r.g.c_str());
                    return 1;
                }
            }
    std::printf("audit: %llu triples with j <= %u, every gcd fully "
                "factored, no counterexample\n", (unsigned long long)seen, J);
    return 0;
}

// --------------------------------------------------------------- selftest ---

static int cmd_selftest() {
    int failures = 0;
    auto check = [&](bool ok, const char* what) {
        std::printf("%s %s\n", ok ? "PASS" : "FAIL", what);
        if (!ok) ++failures;
    };
    const std::vector<u32> pr30 = primes_up_to(30);
    check(pr30 == std::vector<u32>({2, 3, 5, 7, 11, 13, 17, 19, 23, 29}),
          "sieve: primes <= 30");
    const std::vector<u32> pr100 = primes_up_to(100);
    const std::vector<u32> prev = prev_prime_array(100, pr100);
    const std::vector<u32> lpf = largest_prime_factor_array(100, pr100);
    check(prev[1] == 0 && prev[2] == 2 && prev[10] == 7 && prev[100] == 97,
          "prev_prime_array");
    check(lpf[1] == 1 && lpf[12] == 3 && lpf[97] == 97 && lpf[100] == 5,
          "largest_prime_factor_array");
    bool ok = true;
    for (u64 x = 1; x <= 100000; ++x) {
        const u64 c = ceil_sqrt(x);
        if (!(c * c >= x && (c - 1) * (c - 1) < x)) { ok = false; break; }
    }
    check(ok, "ceil_sqrt exact on 1..100000");
    const std::vector<u32> prs300 = primes_up_to(300);
    ok = true;
    for (u64 n = 2; n <= 300 && ok; ++n)
        for (u64 k = 0; k <= n && ok; ++k)
            for (u32 p : prs300) {
                if (p > n) break;
                if (binom_divisible(n, k, p) != (vp_binom(n, k, p) > 0)) {
                    ok = false;
                    break;
                }
            }
    check(ok, "binom_divisible == (v_p(C(n,k)) > 0) for n,k <= 300");
    BigNat b(1);
    for (int t = 0; t < 64; ++t) b.mul(2);
    check(b.str() == "18446744073709551616", "BigNat: 2^64");
    BigNat c(1);
    c.mul(999999937u);
    c.mul(999999937u);
    check(c.str() == "999999874000003969", "BigNat: 999999937^2");
    auto sha = [](const std::string& s) {
        Sha256 h;
        h.update(s);
        return h.hex();
    };
    check(sha("") ==
              "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
          "sha256(\"\")");
    check(sha("abc") ==
              "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
          "sha256(\"abc\")");
    check(sha("abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq") ==
              "248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1",
          "sha256(56-byte vector)");
    DecideResult r = decide_triple(28, 5, 14, primes_up_to(28));
    check(r.g == "1080", "gcd(C(28,5),C(28,14)) = 1080");
    r = decide_triple(10, 6, 7, primes_up_to(10));
    check(r.g == "30", "gcd(C(10,6),C(10,7)) = 30");
    r = decide_triple(4, 1, 4, primes_up_to(4));
    check(r.g == "1" && r.big < 1, "gcd(C(4,1),C(4,4)) = 1 (ge counterexample)");
    std::printf(failures ? "SELFTEST FAILED (%d)\n" : "SELFTEST OK\n", failures);
    return failures ? 1 : 0;
}

// --------------------------------------------------- range checkpointing ---
// Plain-text state so disjoint n ranges can run separately and be merged:
// rows are additive and --state-in may be repeated (pass files in increasing
// range order).  Counterexample lines keep their exact decimal g.
struct StateMeta {
    u32 J = 0, mult = 0;
    bool variant_gt = false, filters = true;
    u64 n_done = 0;
};

static bool write_state(const char* path, const Options& opt, u64 n_done,
                        const std::vector<Row>& rows,
                        const std::vector<Cex>& cex) {
    FILE* f = std::fopen(path, "w");
    if (!f) {
        std::fprintf(stderr, "cannot write state %s\n", path);
        return false;
    }
    std::fprintf(f, "# search699 state v1\nJ %u\nmult %u\nvariant %s\n"
                 "filters %d\nn_done %llu\n", opt.J, opt.mult,
                 opt.variant_gt ? "gt" : "ge", opt.filters ? 1 : 0,
                 (unsigned long long)n_done);
    for (u32 j = 0; j <= opt.J; ++j) {
        const Row& r = rows[j];
        std::fprintf(f, "row %llu %llu %llu %llu %llu %llu %llu %llu %llu\n",
                     (unsigned long long)r.j, (unsigned long long)r.n_lo,
                     (unsigned long long)r.n_hi, (unsigned long long)r.triples,
                     (unsigned long long)r.checked,
                     (unsigned long long)r.pruned_P,
                     (unsigned long long)r.pruned_S,
                     (unsigned long long)r.pruned_I, (unsigned long long)r.cex);
    }
    for (const Cex& x : cex)
        std::fprintf(f, "cex %llu %llu %llu %s\n", (unsigned long long)x.n,
                     (unsigned long long)x.i, (unsigned long long)x.j,
                     x.g.c_str());
    std::fclose(f);
    return true;
}

static bool read_state(const char* path, const Options& opt, StateMeta& meta,
                       std::vector<Row>& rows, std::vector<Cex>& cex) {
    FILE* f = std::fopen(path, "r");
    if (!f) {
        std::fprintf(stderr, "cannot read state %s\n", path);
        return false;
    }
    const int LINE = 1 << 16;
    char* line = (char*)std::malloc((size_t)LINE);
    bool ok = line != nullptr;
    while (ok && std::fgets(line, LINE, f)) {
        if (line[0] == '#' || line[0] == '\n') continue;
        if (!std::strncmp(line, "J ", 2)) {
            unsigned x = 0;
            std::sscanf(line, "J %u", &x);
            meta.J = x;
        } else if (!std::strncmp(line, "mult ", 5)) {
            unsigned x = 0;
            std::sscanf(line, "mult %u", &x);
            meta.mult = x;
        } else if (!std::strncmp(line, "variant ", 8)) {
            meta.variant_gt = !std::strncmp(line + 8, "gt", 2);
        } else if (!std::strncmp(line, "filters ", 8)) {
            unsigned x = 1;
            std::sscanf(line, "filters %u", &x);
            meta.filters = x != 0;
        } else if (!std::strncmp(line, "n_done ", 7)) {
            unsigned long long x = 0;
            std::sscanf(line, "n_done %llu", &x);
            meta.n_done = x;
        } else if (!std::strncmp(line, "cex ", 4)) {
            unsigned long long n = 0, i = 0, j = 0;
            char g[60000];
            if (std::sscanf(line, "cex %llu %llu %llu %59999s", &n, &i, &j,
                           g) == 4)
                cex.push_back({(u64)n, (u64)i, (u64)j, std::string(g)});
            else
                ok = false;
        } else if (!std::strncmp(line, "row ", 4)) {
            unsigned long long j = 0, n_lo = 0, n_hi = 0, tr = 0, ck = 0;
            unsigned long long pP = 0, pS = 0, pI = 0, cx = 0;
            if (std::sscanf(line,
                            "row %llu %llu %llu %llu %llu %llu %llu %llu %llu",
                            &j, &n_lo, &n_hi, &tr, &ck, &pP, &pS, &pI,
                            &cx) == 9 &&
                j <= opt.J) {
                Row& r = rows[j];
                r.n_lo = n_lo;
                r.n_hi = n_hi;
                r.triples += tr;
                r.checked += ck;
                r.pruned_P += pP;
                r.pruned_S += pS;
                r.pruned_I += pI;
                r.cex += cx;
            } else {
                ok = false;
            }
        }
    }
    std::free(line);
    std::fclose(f);
    if (!ok) {
        std::fprintf(stderr, "malformed state %s\n", path);
        return false;
    }
    if (meta.J != opt.J || meta.mult != opt.mult ||
        meta.variant_gt != opt.variant_gt || meta.filters != opt.filters) {
        std::fprintf(stderr,
                     "state %s does not match --J/--mult/--variant/--no-filters\n",
                     path);
        return false;
    }
    return true;
}

// ------------------------------------------------------------------- main ---

int main(int argc, char** argv) {
    Options opt;
    std::vector<std::string> state_in;
    std::string state_out;
    bool have_decide = false, batch = false, selftest = false;
    u64 dn = 0, di = 0, dj = 0, literal_n = 0, audit_n = 0;
    for (int k = 1; k < argc; ++k) {
        const std::string a = argv[k];
        auto need = [&](const char* name) -> std::string {
            if (k + 1 >= argc) {
                std::fprintf(stderr, "missing value for %s\n", name);
                std::exit(2);
            }
            return argv[++k];
        };
        if (a == "--J")
            opt.J = (u32)std::strtoul(need("--J").c_str(), nullptr, 10);
        else if (a == "--mult")
            opt.mult = (u32)std::strtoul(need("--mult").c_str(), nullptr, 10);
        else if (a == "--variant") {
            const std::string v = need("--variant");
            if (v == "gt") opt.variant_gt = true;
            else if (v != "ge") {
                std::fprintf(stderr, "variant must be ge or gt\n");
                return 2;
            }
        } else if (a == "--no-filters")
            opt.filters = false;
        else if (a == "--rows")
            opt.rows_out = true;
        else if (a == "--threads")
            opt.threads = (u32)std::strtoul(need("--threads").c_str(), nullptr, 10);
        else if (a == "--n-lo")
            opt.n_begin = std::strtoull(need("--n-lo").c_str(), nullptr, 10);
        else if (a == "--n-hi")
            opt.n_end = std::strtoull(need("--n-hi").c_str(), nullptr, 10) + 1;
        else if (a == "--state-in")
            state_in.push_back(need("--state-in"));
        else if (a == "--state-out")
            state_out = need("--state-out");
        else if (a == "--decide") {
            have_decide = true;
            dn = std::strtoull(need("--decide").c_str(), nullptr, 10);
            di = std::strtoull(need("--decide").c_str(), nullptr, 10);
            dj = std::strtoull(need("--decide").c_str(), nullptr, 10);
        } else if (a == "--decide-batch")
            batch = true;
        else if (a == "--literal-scan")
            literal_n =
                std::strtoull(need("--literal-scan").c_str(), nullptr, 10);
        else if (a == "--audit")
            audit_n = std::strtoull(need("--audit").c_str(), nullptr, 10);
        else if (a == "--selftest")
            selftest = true;
        else {
            std::fprintf(stderr, "unknown option: %s\n", a.c_str());
            return 2;
        }
    }
    if (selftest) return cmd_selftest();
    if (have_decide) return cmd_decide(dn, di, dj);
    if (batch) return cmd_decide_batch();
    if (literal_n) return cmd_literal_scan(literal_n);
    if (audit_n) return cmd_audit((u32)audit_n);

    if (opt.J < 2) {
        std::fprintf(stderr, "J must be >= 2\n");
        return 2;
    }
    if (opt.mult < 1) {
        std::fprintf(stderr, "mult must be >= 1\n");
        return 2;
    }
    const u64 n_dom = (u64)opt.J * opt.J * opt.mult;
    if (n_dom > 25000000ull) {
        std::fprintf(stderr,
                     "J^2*mult > 2.5e7 is not supported (sieve memory)\n");
        return 2;
    }
    const u32 Nmax = (u32)n_dom;
    const auto ts0 = std::chrono::steady_clock::now();
    const std::vector<u32> primes = primes_up_to(Nmax + 1);
    const std::vector<u32> prev = prev_prime_array(Nmax, primes);
    const std::vector<u32> lpf = largest_prime_factor_array(Nmax, primes);
    std::vector<u32> pidx_ge(opt.J + 2), pidx_gt(opt.J + 2);
    for (u32 x = 0; x <= opt.J + 1; ++x) {
        pidx_ge[x] =
            (u32)(std::lower_bound(primes.begin(), primes.end(), x) - primes.begin());
        pidx_gt[x] =
            (u32)(std::upper_bound(primes.begin(), primes.end(), x) - primes.begin());
    }
    const auto ts1 = std::chrono::steady_clock::now();
    const double sieve_s = std::chrono::duration<double>(ts1 - ts0).count();
    const u64 n_end = opt.n_end ? std::min<u64>(opt.n_end, n_dom + 1) : n_dom + 1;
    const u64 n_begin = std::max<u64>(4, std::min(opt.n_begin, n_end));
    Summary sum =
        run_sweep(opt, primes, prev, lpf, pidx_ge, pidx_gt, n_begin, n_end);
    if (!state_in.empty()) {
        std::vector<Cex> old_cex;
        for (const std::string& path : state_in) {
            StateMeta meta;
            if (!read_state(path.c_str(), opt, meta, sum.rows, old_cex))
                return 2;
        }
        sum.cex.insert(sum.cex.begin(), old_cex.begin(), old_cex.end());
        std::sort(sum.cex.begin(), sum.cex.end(),
                  [](const Cex& a, const Cex& b) {
                      if (a.n != b.n) return a.n < b.n;
                      if (a.j != b.j) return a.j < b.j;
                      return a.i < b.i;
                  });
    }
    if (!state_out.empty() &&
        !write_state(state_out.c_str(), opt, n_end ? n_end - 1 : 0, sum.rows,
                     sum.cex))
        return 2;
    print_summary(opt, sum, n_begin, n_end, sieve_s);
    return 0;
}
