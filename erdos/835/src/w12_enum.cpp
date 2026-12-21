// Erdos #835 -- exhaustive, exact enumeration of every copy of W_12 = S(5,6,12)
// on the 12 points (expected |S_12| / |Aut(W_12)| = 5040).
// Algorithm X over the 792 5-subsets with incremental candidate counts.
#include <cstdio>
#include <cstdint>
#include <vector>
#include <array>
#include <chrono>
using u64 = uint64_t;
static int POP[1 << 16];
static inline int pc(u64 x) {
    return POP[x & 0xffff] + POP[(x >> 16) & 0xffff] + POP[(x >> 32) & 0xffff] + POP[(x >> 48) & 0xffff];
}
static int rank5[4096], rank6[4096];
static std::vector<int> sub5, sub6;
static void init_tables() {
    for (int i = 0; i < (1 << 16); i++) { int c = 0, x = i; while (x) { c += x & 1; x >>= 1; } POP[i] = c; }
    for (int m = 0; m < 4096; m++) rank5[m] = rank6[m] = -1;
    for (int m = 0; m < 4096; m++) if (pc(m) == 5) { rank5[m] = (int)sub5.size(); sub5.push_back(m); }
    for (int m = 0; m < 4096; m++) if (pc(m) == 6) { rank6[m] = (int)sub6.size(); sub6.push_back(m); }
}
static void fives_of(int m6, int out[6]) {
    int pts[6], n = 0;
    for (int i = 0; i < 12; i++) if (m6 >> i & 1) pts[n++] = i;
    for (int d = 0; d < 6; d++) out[d] = rank5[m6 & ~(1 << pts[d])];
}

int main() {
    init_tables();
    const int N5 = (int)sub5.size(), N6 = (int)sub6.size();
    // 5-subset -> its 7 extensions (6-subsets containing it)
    std::vector<std::array<int,7>> ext(N5);
    {
        std::vector<int> cnt(N5, 0);
        for (int b = 0; b < N6; b++) {
            int f[6]; fives_of(sub6[b], f);
            for (int j = 0; j < 6; j++) ext[f[j]][cnt[f[j]]++] = b;
        }
    }
    std::vector<char> used(N6, 0), covered(N5, 0);
    std::vector<int> avail(N5, 7), chosen;
    std::vector<std::vector<int>> designs;
    long long nodes = 0;
    auto t0 = std::chrono::steady_clock::now();
    // recursive lambda via explicit struct to keep it simple
    struct Rec {
        const std::vector<std::array<int,7>>& ext;
        std::vector<char>& used; std::vector<char>& covered;
        std::vector<int>& avail; std::vector<int>& chosen;
        std::vector<std::vector<int>>& designs; long long& nodes;
        int N5;
        void go(int remaining) {
            nodes++;
            if (remaining == 0) { designs.push_back(chosen); return; }
            int best_e = -1, best_c = 1 << 30;
            for (int e = 0; e < N5; e++) if (!covered[e] && avail[e] < best_c) {
                best_c = avail[e]; best_e = e;
                if (best_c <= 1) break;
            }
            if (best_c == 0) return;
            for (int j = 0; j < 7; j++) {
                int b = ext[best_e][j];
                if (used[b]) continue;
                used[b] = 1; chosen.push_back(b);
                int f[6]; fives_of(sub6[b], f);
                for (int q = 0; q < 6; q++) { covered[f[q]]++; avail[f[q]]--; }
                go(remaining - 6);
                for (int q = 0; q < 6; q++) { covered[f[q]]--; avail[f[q]]++; }
                chosen.pop_back(); used[b] = 0;
            }
        }
    } rec{ext, used, covered, avail, chosen, designs, nodes, N5};
    rec.go(N5);
    long long ms = std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::steady_clock::now() - t0).count();
    printf("W_12 copies: %zu  (expected 5040)   nodes: %lld   time: %lld ms\n", designs.size(), nodes, ms);
    FILE* f = fopen("out/w12_copies.txt", "w");
    for (auto& d : designs) {
        for (size_t j = 0; j < d.size(); j++) fprintf(f, "%d%s", sub6[d[j]], j + 1 == d.size() ? "" : ",");
        fprintf(f, "\n");
    }
    fclose(f);
    return 0;
}
