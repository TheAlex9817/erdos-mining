// Independent full-census auditor for Ulam numbers up to X.
// Uses a DIFFERENT rational modulus lambda' = P'/Q' = 2443442968/1000000000
// (= 2.443442968, near the natural wavelength but distinct from the generator's
//  856371966/350477575) and enumerates ALL residue-eligible candidates (no
//  early stop after the first representation; only caps after 2 distinct pairs).
// Recomputes the Ulam indicator, gap histogram and gap-2 list from scratch and
// prints a checksum for comparison with ulam_fast's outputs.
//
// Compile: g++ -O3 -march=native -std=c++17 -o audit audit.cpp
// Usage:   ./audit <X>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <vector>
#include <cstring>
#include <ctime>

static constexpr uint64_t PP = 2443442968ULL;
static constexpr uint64_t QQ = 1000000000ULL;
static constexpr uint64_t SLACK = PP / 20000; // 5e-5 normalized slack

static inline uint32_t residue(uint64_t x) {
    return (uint32_t)(((__uint128_t)x * QQ) % PP);
}

int main(int argc, char** argv) {
    if (argc < 2) { fprintf(stderr, "usage: %s <X>\n", argv[0]); return 2; }
    uint32_t X = (uint32_t)strtoul(argv[1], nullptr, 10);
    size_t cap = (size_t)(X / 12.0) + 100000;
    std::vector<uint64_t> flag((size_t)X / 64 + 4, 0);
    std::vector<uint32_t> val(cap), next_(cap), prev_(cap);
    auto has = [&](uint32_t x) { return (flag[x >> 6] >> (x & 63)) & 1ULL; };
    auto put = [&](uint32_t x) { flag[x >> 6] |= 1ULL << (x & 63); };
    auto rz = [&](uint32_t i) { return i ? residue(val[i]) : 0u; };

    constexpr int B = 20000;
    std::vector<uint32_t> finger(B, 0);

    uint32_t n = 2;
    val[1] = 1; val[2] = 2; put(1); put(2);
    uint32_t r1 = residue(1), r2 = residue(2);
    if (r1 < r2) {
        next_[0] = 1; prev_[1] = 0; next_[1] = 2; prev_[2] = 1; next_[2] = 0; prev_[0] = 2;
    } else {
        next_[0] = 2; prev_[2] = 0; next_[2] = 1; prev_[1] = 2; next_[1] = 0; prev_[0] = 1;
    }
    for (int b = 0; b < B; ++b) {
        uint64_t thr = (uint64_t)b * PP / B;
        finger[b] = (r2 < thr) ? 2 : ((r1 < thr) ? 1 : 0);
    }

    std::vector<uint64_t> gaps(4096, 0);
    gaps[1] = 1;
    std::vector<uint32_t> gap2_list;
    uint64_t checksum = 0;
    uint32_t prev = 2, maxgap = 1;
    uint64_t checks = 0;
    time_t t0 = time(nullptr);

    for (uint32_t t = 3; t <= X; ++t) {
        uint32_t rt = residue(t);
        uint32_t first_a = 0, first_b = 0;
        uint64_t rep = 0;
        // helper: consider a candidate summand s; complementary sum t-s
        auto consider = [&](uint32_t s) {
            uint32_t other = t - s;
            ++checks;
            if (other > X || s == other || !has(other)) return;
            uint32_t lo = s < other ? s : other;
            uint32_t hi = s < other ? other : s;
            if (rep == 0) { first_a = lo; first_b = hi; rep = 1; }
            else if (lo != first_a || hi != first_b) rep = 2;
        };

        if (rt * 100ULL < 24ULL * PP || rt * 100ULL > 80ULL * PP) {
            for (uint32_t j = n; j >= 1; --j) {
                uint32_t y = val[j];
                if (2ULL * y <= t) break;
                consider(y);
                if (rep >= 2) break;
            }
        }
        if (rep < 2) {
            for (uint32_t i = next_[0]; i != 0; i = next_[i]) {
                if (2ULL * rz(i) > (uint64_t)rt + SLACK) break;
                consider(val[i]);
                if (rep >= 2) break;
            }
        }
        if (rep < 2) {
            for (uint32_t i = prev_[0]; i != 0; i = prev_[i]) {
                if (2ULL * (PP - rz(i)) > (uint64_t)(PP - rt) + SLACK) break;
                consider(val[i]);
                if (rep >= 2) break;
            }
        }

        if (rep == 1) {
            ++n;
            put(t);
            val[n] = t;
            // insert into residue-sorted linked list
            int b = (int)((uint64_t)B * rt / PP);
            if (b >= B) b = B - 1;
            uint32_t at = finger[b];
            while (true) {
                uint32_t nx_i = next_[at];
                if (nx_i == 0) break;
                if (rz(nx_i) < rt) at = nx_i; else break;
            }
            uint32_t after = next_[at];
            prev_[n] = at; next_[at] = n;
            next_[n] = after; prev_[after] = n;
            ++b;
            while (b < B) {
                uint32_t cur = finger[b];
                if (cur == 0 || rz(cur) < rt) { finger[b] = n; ++b; }
                else break;
            }
            uint32_t g = t - prev;
            if (g >= gaps.size()) gaps.resize(g + 1024, 0);
            ++gaps[g];
            if (g > maxgap) maxgap = g;
            if (g == 2) gap2_list.push_back(prev);
            checksum = checksum * 1315423911ULL + t;
            prev = t;
        }
        if (t % 20000000 == 0)
            fprintf(stderr, "audit t=%u n=%u maxgap=%u gap2=%zu checks=%llu elapsed=%lds\n",
                    t, n, maxgap, gap2_list.size(), (unsigned long long)checks,
                    (long)(time(nullptr) - t0));
    }
    uint64_t gap_sum = 0, hist_hash = 0, gap2_hash = 0;
    for (uint32_t g = 1; g <= maxgap; ++g) {
        gap_sum += gaps[g];
        hist_hash = hist_hash * 1315423911ULL + g * 1000003ULL + gaps[g];
    }
    for (uint32_t a : gap2_list) gap2_hash = gap2_hash * 1315423911ULL + a;
    printf("AUDIT X=%u count=%u last=%u maxgap=%u gap2=%zu gap_sum=%llu checks=%llu "
           "hist_hash=%llu gap2_hash=%llu elapsed=%lds\n",
           X, n, prev, maxgap, gap2_list.size(), (unsigned long long)gap_sum,
           (unsigned long long)checks, (unsigned long long)hist_hash,
           (unsigned long long)gap2_hash, (long)(time(nullptr) - t0));
    return 0;
}
