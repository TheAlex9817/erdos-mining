// Direct O(N^2) reference Ulam generator: exact, no wavelength assumption.
// cnt[s] = min(2, #unordered pairs of distinct earlier Ulam numbers summing to s).
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <vector>
#include <algorithm>
#include <cstring>

int main(int argc, char** argv) {
    uint32_t X = argc > 1 ? (uint32_t)strtoul(argv[1], nullptr, 10) : 1000000;
    const char* out = argc > 2 ? argv[2] : "/tmp/opencode/342/direct.txt";
    std::vector<uint8_t> cnt((size_t)X + 3, 0);
    std::vector<uint32_t> u;
    u.reserve((size_t)(X * 0.08) + 100);
    u.push_back(1); u.push_back(2);
    uint32_t last = 2;
    // cnt[3] already 1 from 1+2
    cnt[3] = 1;
    while (true) {
        // find smallest m > last with cnt[m] == 1
        uint32_t p = last + 1;
        while (p <= X && cnt[p] != 1) ++p;
        if (p > X) break;
        // append p: all previous terms v give sum p+v
        for (uint32_t v : u) {
            uint32_t s = p + v;
            if (s > X + 2) break;
            if (cnt[s] < 2) ++cnt[s];
        }
        u.push_back(p);
        last = p;
    }
    FILE* f = fopen(out, "w");
    if (!f) { perror("fopen"); return 1; }
    for (size_t i = 0; i < u.size(); ++i) fprintf(f, "%u\n", u[i]);
    fclose(f);
    fprintf(stderr, "X=%u count=%zu last=%u\n", X, u.size(), last);
    return 0;
}
