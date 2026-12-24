// Exact Ulam-number generator with residue-ordered candidate pruning (Gibbs 2015),
// using an exact rational modulus lambda = P/Q for residue arithmetic.
//
// Correctness does NOT depend on any conjecture about the residue distribution:
// for any modulus lambda > 0, if x + y = t then the residues r_x, r_y in [0,lambda)
// satisfy r_x + r_y = r_t or r_t + lambda, hence min(r_x,r_y) <= r_t/2 or
// max(r_x,r_y) >= (r_t + lambda)/2.  Both candidate families are scanned exhaustively
// (with a generous integer slack for bucket alignment), so every representation is seen.
//
// Compile: g++ -O3 -march=native -std=c++17 -o ulam_fast ulam_fast.cpp
// Usage:   ./ulam_fast <X> <out_prefix>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <vector>
#include <string>
#include <algorithm>
#include <ctime>

static constexpr uint64_t P = 856371966ULL; // lambda = P/Q = 2.443442967784743433...
static constexpr uint64_t Q = 350477575ULL;
static constexpr uint64_t SLACK = P / 100000; // 1e-5 in normalized residue units

static inline uint32_t zres(uint64_t x) {
    return (uint32_t)(((__uint128_t)x * Q) % P);
}

int main(int argc, char** argv) {
    if (argc < 3) {
        fprintf(stderr, "usage: %s <X> <out_prefix>\n", argv[0]);
        return 2;
    }
    uint32_t X = (uint32_t)strtoul(argv[1], nullptr, 10);
    std::string prefix = argv[2];

    size_t capU = (size_t)(X / 12.0) + 100000; // ~0.074*X Ulam numbers
    std::vector<uint64_t> bits((size_t)X / 64 + 4, 0);
    std::vector<uint32_t> u(capU), nx(capU), pv(capU);
    auto isUlam = [&](uint32_t x) -> bool {
        return (bits[x >> 6] >> (x & 63)) & 1ULL;
    };
    auto setUlam = [&](uint32_t x) {
        bits[x >> 6] |= 1ULL << (x & 63);
    };
    auto zU = [&](uint32_t idx) -> uint32_t {
        return idx ? zres(u[idx]) : 0;
    };

    constexpr int NINDEX = 10000;
    uint32_t index_[NINDEX];
    memset(index_, 0, sizeof(index_));

    uint32_t n = 2;
    u[1] = 1; u[2] = 2;
    setUlam(1); setUlam(2);
    // ordered by residue: sentinel 0 sits at both ends
    uint32_t z1 = zres(1), z2 = zres(2);
    if (z1 < z2) {
        nx[0] = 1; pv[1] = 0; nx[1] = 2; pv[2] = 1; nx[2] = 0; pv[0] = 2;
    } else {
        nx[0] = 2; pv[2] = 0; nx[2] = 1; pv[1] = 2; nx[1] = 0; pv[0] = 1;
    }
    // rebuild index_ to be consistent with initial 2 elements
    for (int j = 0; j < NINDEX; ++j) {
        uint64_t thresh = (uint64_t)j * P / NINDEX;
        if (z2 < thresh) index_[j] = 2;
        else if (z1 < thresh) index_[j] = 1;
        else index_[j] = 0;
    }

    std::vector<uint64_t> gap_count(4096, 0);
    std::vector<uint32_t> gap_first(4096, 0);
    // seed gap (1,2)
    gap_count[1] = 1;
    gap_first[1] = 1;
    std::vector<uint32_t> gap2_pairs;
    gap2_pairs.reserve(100000);
    uint64_t low_outliers = 0, high_outliers = 0, cos_violations = 0;
    uint32_t maxgap = 0;
    uint64_t n_checks = 0;

    // checkpoints: n-values and X-values
    const uint32_t checkpoint_n[] = {10000, 100000, 1000000, 10000000, 100000000, 1000000000};
    size_t cpi = 0;
    const uint32_t checkpoint_x[] = {10, 100, 1000, 10000, 100000, 1000000,
                                     10000000, 100000000, 1000000000};
    size_t cpx = 0;
    std::vector<std::pair<uint32_t,uint32_t>> ck_n;
    std::vector<std::pair<uint32_t,uint32_t>> ck_x;

    time_t t0 = time(nullptr);
    uint32_t prev = 2;
    for (uint32_t t = 3; t <= X; ++t) {
        uint32_t zt = zres(t);
        int found = 0;
        uint32_t p1 = 0, p2 = 0;
        bool more = true;
        auto add_pair = [&](uint32_t x, uint32_t y) {
            if (x == y) return;
            if (x > y) std::swap(x, y);
            if (found == 0) { p1 = x; p2 = y; found = 1; }
            else if (x != p1 || y != p2) { found = 2; more = false; }
        };

        if (zt * 100ULL < 24ULL * P || zt * 100ULL > 80ULL * P) {
            // brute scan of all Ulam numbers y > t/2
            for (uint32_t j = n; j >= 1 && more; --j) {
                uint32_t y = u[j];
                if (2ULL * y <= t) break;
                uint32_t x = t - y;
                ++n_checks;
                if (isUlam(x)) add_pair(x, y);
            }
            more = found < 2;
        }

        // small-residue candidates: 2*z_i <= z_t + SLACK
        if (more) {
            uint32_t i = nx[0];
            while (more && i != 0) {
                uint32_t xi = u[i];
                if (2ULL * zU(i) > (uint64_t)zt + SLACK) break;
                uint32_t y = t - xi;
                ++n_checks;
                if (y <= X && isUlam(y)) add_pair(xi, y);
                i = nx[i];
            }
        }

        // large-residue candidates: 2*(P - z_i) <= (P - z_t) + SLACK
        if (more) {
            uint32_t i = pv[0];
            while (more && i != 0) {
                uint32_t xi = u[i];
                if (2ULL * (P - zU(i)) > (uint64_t)(P - zt) + SLACK) break;
                uint32_t y = t - xi;
                ++n_checks;
                if (y <= X && isUlam(y)) add_pair(xi, y);
                i = pv[i];
            }
        }

        if (found == 1) {
            ++n;
            setUlam(t);
            u[n] = t;

            // insert n into residue-ordered linked list
            uint32_t zn = zt;
            int j = (int)((uint64_t)NINDEX * zn / P);
            if (j >= NINDEX) j = NINDEX - 1;
            uint32_t pvi = index_[j];
            while (true) {
                uint32_t i = nx[pvi];
                if (i == 0) break;
                if (zU(i) < zn) pvi = i; else break;
            }
            uint32_t nxi = nx[pvi];
            pv[n] = pvi; nx[pvi] = n;
            nx[n] = nxi; pv[nxi] = n;
            ++j;
            while (j < NINDEX) {
                uint32_t cur = index_[j];
                if (cur == 0 || zU(cur) < zn) { index_[j] = n; ++j; }
                else break;
            }

            uint32_t g = t - prev;
            if (g >= gap_count.size()) {
                gap_count.resize(g + 1024, 0);
                gap_first.resize(g + 1024, 0);
            }
            if (gap_count[g] == 0) gap_first[g] = prev;
            ++gap_count[g];
            if (g > maxgap) maxgap = g;
            if (g == 2) gap2_pairs.push_back(prev);
            if (zt * 3ULL < P) ++low_outliers;
            if (zt * 3ULL > 2ULL * P) ++high_outliers;
            if (t > 69 && (zt * 4ULL <= P || zt * 4ULL >= 3ULL * P)) ++cos_violations;
            prev = t;

            while (cpi < 6 && n == checkpoint_n[cpi]) {
                ck_n.push_back({n, t}); ++cpi;
            }
        }
        while (cpx < 9 && t == checkpoint_x[cpx]) {
            ck_x.push_back({t, n}); ++cpx;
        }
        if (t % 10000000 == 0) {
            fprintf(stderr, "t=%u n=%u maxgap=%u gap2=%zu checks=%llu elapsed=%lds\n",
                    t, n, maxgap, gap2_pairs.size(), (unsigned long long)n_checks,
                    (long)(time(nullptr) - t0));
        }
    }

    // ---- write outputs ----
    FILE* f = fopen((prefix + ".summary").c_str(), "w");
    if (!f) { perror("fopen summary"); return 1; }
    fprintf(f, "X %u\n", X);
    fprintf(f, "count_le_X %u\n", n);
    fprintf(f, "last_ulam %u\n", prev);
    fprintf(f, "n_checks %llu\n", (unsigned long long)n_checks);
    fprintf(f, "max_gap %u\n", maxgap);
    fprintf(f, "gap2_pairs_both_le_X %zu\n", gap2_pairs.size());
    fprintf(f, "low_outliers %llu\n", (unsigned long long)low_outliers);
    fprintf(f, "high_outliers %llu\n", (unsigned long long)high_outliers);
    fprintf(f, "cos_nonneg_violations_after_69 %llu\n", (unsigned long long)cos_violations);
    fprintf(f, "elapsed_seconds %ld\n", (long)(time(nullptr) - t0));
    for (auto& p : ck_n) fprintf(f, "a_n %u %u\n", p.first, p.second);
    for (auto& p : ck_x) fprintf(f, "K_x %u %u\n", p.first, p.second);
    fclose(f);

    f = fopen((prefix + ".gaps").c_str(), "w");
    if (!f) { perror("fopen gaps"); return 1; }
    for (uint32_t g = 1; g <= maxgap; ++g)
        fprintf(f, "%u %llu %u\n", g, (unsigned long long)gap_count[g], gap_first[g]);
    fclose(f);

    f = fopen((prefix + ".gap2").c_str(), "w");
    if (!f) { perror("fopen gap2"); return 1; }
    for (size_t i = 0; i < gap2_pairs.size(); ++i)
        fprintf(f, "%zu %u\n", i + 1, gap2_pairs[i]);
    fclose(f);

    if (argc > 3 && strcmp(argv[3], "--full") == 0) {
        f = fopen((prefix + ".ulam").c_str(), "w");
        if (!f) { perror("fopen ulam"); return 1; }
        for (uint32_t i = 1; i <= n; ++i) fprintf(f, "%u\n", u[i]);
        fclose(f);
    }
    return 0;
}
