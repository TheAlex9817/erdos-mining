// enum_convex.cpp -- exhaustive search for Erdos #982 over lattice convex n-gons.
//
// Problem (#982): for n distinct points in R^2 forming a convex polygon, some
// vertex has at least floor(n/2) different distances to the other vertices.
//
// This program enumerates ALL n-subsets of the integer grid [0,L]^2 that are in
// convex position (every point is a strict vertex of the convex hull), and for
// each computes
//    M(P) = max over vertices v of #{ distinct squared distances from v }.
// Squared distances are exact integers, so the arithmetic is exact.
//
// Completeness of the enumeration:
//   Subsets are generated in increasing grid-index order.  A prefix is pruned
//   as soon as one of its points is not a vertex of the prefix convex hull,
//   because such a point lies in the convex hull of points already chosen and
//   can never become an extreme point of a larger set.  Every convex-position
//   n-set has all its prefixes in convex position, so no set is lost; at every
//   leaf the full n-set is checked again.
//
// What a run establishes: the minimum of M over ALL convex n-gons with integer
// vertices in the box, exactly.  It is a finite statement about one box only.
//
// Usage: enum_convex --L <L> --n <n> [--maxstore K]
// Output is deterministic plain text (see main()).

#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>

struct Pt { int x, y; };

static int L = 0, N = 0, maxStore = 64;
static std::vector<Pt> grid;  // grid[idx], idx = y*(L+1)+x
static long long totalConvex = 0;
static std::vector<long long> hist;      // hist[M]
static int minM = 1 << 30;
static long long nMin = 0;
static std::vector<std::vector<int>> minStore;
static long long nEq = 0;                // polygons with M <= floor(n/2)
static std::vector<std::vector<int>> eqStore;
static int cur[64];

static inline long long cross(const Pt& o, const Pt& a, const Pt& b) {
    return 1LL * (a.x - o.x) * (b.y - o.y) - 1LL * (a.y - o.y) * (b.x - o.x);
}

// Strict convex hull of the k prefix points (collinear points removed).
// Returns the number of hull vertices; hull receives their grid indices in CCW order.
static int hullOf(const int* idx, int k, int* hull) {
    if (k <= 2) {  // grid indices are distinct: the strict hull is the whole set
        for (int i = 0; i < k; i++) hull[i] = idx[i];
        return k;
    }
    int ord[64];
    for (int i = 0; i < k; i++) ord[i] = idx[i];
    // insertion sort by (x, then y)
    for (int i = 1; i < k; i++) {
        int t = ord[i], j = i;
        while (j > 0) {
            const Pt &a = grid[ord[j - 1]], &b = grid[t];
            if (a.x < b.x || (a.x == b.x && a.y < b.y)) break;
            ord[j] = ord[j - 1];
            j--;
        }
        ord[j] = t;
    }
    int h[128], m = 0;
    for (int i = 0; i < k; i++) {
        while (m >= 2 && cross(grid[h[m - 2]], grid[h[m - 1]], grid[ord[i]]) <= 0) m--;
        h[m++] = ord[i];
    }
    for (int i = k - 2, t = m + 1; i >= 0; i--) {
        while (m >= t && cross(grid[h[m - 2]], grid[h[m - 1]], grid[ord[i]]) <= 0) m--;
        h[m++] = ord[i];
    }
    m--;  // last hull point repeats the first
    for (int i = 0; i < m; i++) hull[i] = h[i];
    return m;
}

// Canonical cyclic description of a convex polygon given in CCW hull order:
// start at the smallest grid index, choose the direction giving the
// lexicographically smaller sequence.
static std::vector<int> canonical(const int* hull, int n) {
    int s = 0;
    for (int i = 1; i < n; i++)
        if (hull[i] < hull[s]) s = i;
    std::vector<int> a(n), b(n);
    for (int i = 0; i < n; i++) {
        a[i] = hull[(s + i) % n];
        b[i] = hull[(s - i + n) % n];
    }
    return std::lexicographical_compare(b.begin(), b.end(), a.begin(), a.end()) ? b : a;
}

static void record(const int* hull, int n, int M) {
    totalConvex++;
    hist[M]++;
    std::vector<int> c = canonical(hull, n);
    if (M < minM) {
        minM = M;
        nMin = 0;
        minStore.clear();
    }
    if (M == minM) {
        nMin++;
        if ((int)minStore.size() < maxStore) minStore.push_back(c);
    }
    if (M <= n / 2) {
        nEq++;
        if ((int)eqStore.size() < maxStore) eqStore.push_back(c);
    }
}

static void leaf(int k, const int* sel) {
    int hull[64];
    int h = hullOf(sel, k, hull);
    if (h != k) return;  // not in convex position
    // M(P): max over vertices of the number of distinct squared distances.
    int M = 0;
    for (int i = 0; i < k; i++) {
        long long d[64];
        int m = 0;
        for (int j = 0; j < k; j++) {
            if (j == i) continue;
            long long dx = grid[sel[j]].x - grid[sel[i]].x;
            long long dy = grid[sel[j]].y - grid[sel[i]].y;
            d[m++] = dx * dx + dy * dy;
        }
        std::sort(d, d + m);
        int u = 1;
        for (int t = 1; t < m; t++)
            if (d[t] != d[t - 1]) u++;
        if (u > M) M = u;
    }
    record(hull, k, M);
}

static void rec(int start, int k) {
    if (k == N) { leaf(k, cur); return; }
    int P = (L + 1) * (L + 1);
    int hull[64];
    for (int i = start; i < P; i++) {
        cur[k] = i;
        // sound pruning: every prefix point must be a hull vertex of the prefix
        if (hullOf(cur, k + 1, hull) != k + 1) continue;
        rec(i + 1, k + 1);
    }
}

int main(int argc, char** argv) {
    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "--L") && i + 1 < argc) L = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--n") && i + 1 < argc) N = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--maxstore") && i + 1 < argc) maxStore = atoi(argv[++i]);
        else { fprintf(stderr, "bad argument %s\n", argv[i]); return 2; }
    }
    if (L < 1 || N < 3 || N > 12) { fprintf(stderr, "need --L >=1 --n in 3..12\n"); return 2; }
    if (N > (L + 1) * (L + 1)) { printf("# enum_convex L=%d n=%d\nempty\n", L, N); return 0; }

    grid.resize((L + 1) * (L + 1));
    for (int y = 0; y <= L; y++)
        for (int x = 0; x <= L; x++) grid[y * (L + 1) + x] = {x, y};
    hist.assign(N + 2, 0);

    auto t0 = std::chrono::steady_clock::now();
    rec(0, 0);
    auto t1 = std::chrono::steady_clock::now();
    double secs = std::chrono::duration<double>(t1 - t0).count();

    printf("# enum_convex L=%d n=%d grid=%d points\n", L, N, (L + 1) * (L + 1));
    printf("count_convex %lld\n", totalConvex);
    printf("min_M %d\n", minM);
    printf("num_minimizers %lld\n", nMin);
    printf("equality_cases_M_le_floor_half %lld\n", nEq);
    printf("hist");
    for (int m = 0; m <= N + 1; m++)
        if (hist[m]) printf(" M=%d:%lld", m, hist[m]);
    printf("\n");
    printf("wall_seconds %.3f\n", secs);
    printf("# stored minimizers (canonical cyclic order, grid indices)\n");
    for (auto& c : minStore) {
        printf("MIN M=%d", minM);
        for (int v : c) printf(" %d", v);
        printf("\n");
    }
    printf("# stored equality cases M <= floor(n/2)\n");
    for (auto& c : eqStore) {
        // recompute M for the stored polygon (it was M <= n/2 when stored)
        int sel[64];
        for (size_t i = 0; i < c.size(); i++) sel[i] = c[i];
        int M = 0;
        for (int i = 0; i < N; i++) {
            long long d[64]; int m = 0;
            for (int j = 0; j < N; j++) {
                if (j == i) continue;
                long long dx = grid[sel[j]].x - grid[sel[i]].x;
                long long dy = grid[sel[j]].y - grid[sel[i]].y;
                d[m++] = dx * dx + dy * dy;
            }
            std::sort(d, d + m);
            int u = 1;
            for (int t = 1; t < m; t++) if (d[t] != d[t-1]) u++;
            if (u > M) M = u;
        }
        printf("EQ M=%d", M);
        for (int v : c) printf(" %d", v);
        printf("\n");
    }
    return 0;
}
