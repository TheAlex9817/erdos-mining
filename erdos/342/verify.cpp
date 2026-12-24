// Independent O(X^2) direct verifier for the Ulam prefix and derived gap statistics.
// Does not use the wavelength/residue algorithm at all.
// Compile: g++ -O3 -std=c++17 -o verify verify.cpp
// Usage:   ./verify <X> <ulam_list_file> [<gaps_file>] [<gap2_file>]
//   ulam_list_file: one Ulam number per line (ascending), containing all Ulam numbers <= X.
//   gaps_file (optional): lines "gap count first_small_endpoint" as produced by ulam_fast.
//   gap2_file (optional): lines "index smaller_endpoint" as produced by ulam_fast.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <vector>
#include <string>

int main(int argc, char** argv) {
    if (argc < 3) {
        fprintf(stderr, "usage: %s <X> <ulam_list_file> [<gaps_file>] [<gap2_file>]\n", argv[0]);
        return 2;
    }
    uint32_t X = (uint32_t)strtoul(argv[1], nullptr, 10);
    FILE* f = fopen(argv[2], "r");
    if (!f) { perror("fopen ulam_list"); return 1; }
    std::vector<uint32_t> u;
    uint32_t x;
    while (fscanf(f, "%u", &x) == 1) u.push_back(x);
    fclose(f);
    if (u.size() < 2 || u[0] != 1 || u[1] != 2) {
        fprintf(stderr, "FAIL: prefix must start 1,2\n");
        return 1;
    }
    std::vector<uint8_t> cnt((size_t)X + 3, 0);
    std::vector<uint8_t> isU((size_t)X + 3, 0);
    isU[1] = isU[2] = 1;
    cnt[3] = 1;
    uint32_t last = 2;
    size_t pos = 2;
    // Greedy reconstruction: append every earlier Ulam term's contribution to cnt[p+v]
    // whenever p is accepted, and independently scan for smallest m>last with cnt[m]==1.
    while (true) {
        uint32_t p = last + 1;
        while (p <= X && cnt[p] != 1) ++p;
        if (p > X) break;
        if (pos >= u.size() || u[pos] != p) {
            fprintf(stderr, "FAIL: mismatch at index %zu: expected %u, got %s\n",
                    pos + 1, p, pos < u.size() ? std::to_string(u[pos]).c_str() : "EOF");
            return 1;
        }
        for (size_t j = 0; j < pos; ++j) {
            uint32_t s = p + u[j];
            if (s > X + 2) break;
            if (cnt[s] < 2) ++cnt[s];
        }
        isU[p] = 1;
        ++pos;
        last = p;
    }
    if (pos != u.size() || u.back() > X) {
        fprintf(stderr, "FAIL: extra listed terms beyond X (%zu vs %zu)\n", pos, u.size());
        return 1;
    }
    // Verify representation counts for all m <= X: Ulam iff cnt[m]==1
    for (uint32_t m = 3; m <= X; ++m) {
        uint8_t expect = isU[m] ? 1 : 0;
        uint8_t actual = (cnt[m] == 1) ? 1 : 0;
        if (expect != actual) {
            fprintf(stderr, "FAIL: representation count mismatch at %u (cnt=%u, listed=%u)\n",
                    m, cnt[m], (unsigned)isU[m]);
            return 1;
        }
    }
    // Derived statistics
    std::vector<uint64_t> gc(4096, 0);
    std::vector<uint32_t> gf(4096, 0);
    std::vector<uint32_t> g2;
    uint32_t maxgap = 0;
    for (size_t i = 1; i < u.size(); ++i) {
        uint32_t g = u[i] - u[i-1];
        if (g >= gc.size()) { gc.resize(g + 1024, 0); gf.resize(g + 1024, 0); }
        if (gc[g] == 0) gf[g] = u[i-1];
        ++gc[g];
        if (g > maxgap) maxgap = g;
        if (g == 2) g2.push_back(u[i-1]);
    }
    if (argc > 3) {
        FILE* gf_f = fopen(argv[3], "r");
        if (!gf_f) { perror("fopen gaps_file"); return 1; }
        uint32_t g; uint64_t c; uint32_t first;
        size_t lines = 0;
        while (fscanf(gf_f, "%u %llu %u", &g, (unsigned long long*)&c, &first) == 3) {
            if (g > maxgap || gc[g] != c || (gc[g] && gf[g] != first)) {
                fprintf(stderr, "FAIL: gaps file mismatch at gap %u\n", g); return 1;
            }
            ++lines;
        }
        fclose(gf_f);
        if (lines != maxgap) { fprintf(stderr, "FAIL: gaps file has %zu lines, expected %u\n", lines, maxgap); return 1; }
    }
    if (argc > 4) {
        FILE* g2f = fopen(argv[4], "r");
        if (!g2f) { perror("fopen gap2_file"); return 1; }
        size_t idx; uint32_t val; size_t lines = 0;
        while (fscanf(g2f, "%zu %u", &idx, &val) == 2) {
            if (idx != lines + 1 || lines >= g2.size() || g2[lines] != val) {
                fprintf(stderr, "FAIL: gap2 file mismatch at index %zu\n", lines + 1); return 1;
            }
            ++lines;
        }
        fclose(g2f);
        if (lines != g2.size()) { fprintf(stderr, "FAIL: gap2 file has %zu lines, expected %zu\n", lines, g2.size()); return 1; }
    }
    printf("PASS X=%u count=%zu last=%u maxgap=%u gap2=%zu\n",
           X, u.size(), u.back(), maxgap, g2.size());
    return 0;
}
