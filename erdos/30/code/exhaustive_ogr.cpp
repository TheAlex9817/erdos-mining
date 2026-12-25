// Exhaustive Golomb-ruler search used for independent local verification.
//
// For each mark count k = 2..Kmax we:
//   1) run a complete DFS at maximum allowed length L = target[k]-1 and
//      assert it finds no ruler (UNSAT certificate), and
//   2) run the same DFS at L = target[k] and print a witness ruler.
// Since the search at maximum length L covers every ruler of length <= L,
// the UNSAT run proves no k-mark ruler has length < target[k], while the
// witness proves target[k] is attained. Hence OGR(k) = target[k].
//
// Pruning uses only exact OGR values for smaller mark counts already proved
// in this same run (plus OGR(1)=0); the current target[k] is NOT used as a
// lower/upper bound while searching for order k.
//
// Single-threaded.  Supports L <= 127 via unsigned __int128 difference masks.
// Compile: g++ -O3 -march=native -o exhaustive_ogr exhaustive_ogr.cpp
// Usage:   nice -n 10 ./exhaustive_ogr [Kmax]

#include <bits/stdc++.h>
using namespace std;

static int K, L;
static int a[64];
static unsigned __int128 used = 0;
static unsigned long long nodes = 0;
static bool found = false;
static int sol[64];
static int ogr[64]; // exact OGR for orders already proved (current order left 0 while searching)

static bool dfs(int i) {
    nodes++;
    if (i == K) {
        found = true;
        for (int t = 0; t < K; ++t) sol[t] = a[t];
        return true;
    }
    int lo = ogr[i + 1];
    if (lo < a[i - 1] + 1) lo = a[i - 1] + 1;
    int hi = L - ogr[K - i];
    if (K >= 3 && i == 1 && hi > L / 2) hi = L / 2; // reflection symmetry for >=3 marks
    for (int x = lo; x <= hi; ++x) {
        unsigned __int128 mask = 0;
        for (int j = 0; j < i; ++j)
            mask |= ((unsigned __int128)1) << (x - a[j]);
        if (used & mask) continue;
        used |= mask;
        a[i] = x;
        if (dfs(i + 1)) return true;
        used &= ~mask;
    }
    return false;
}

struct RunResult {
    bool found;
    unsigned long long nodes;
    double sec;
    vector<int> marks;
};

static RunResult run_exists(int k, int maxlen) {
    K = k; L = maxlen;
    used = 0; nodes = 0; found = false;
    a[0] = 0;
    auto t0 = chrono::steady_clock::now();
    bool ok = dfs(1);
    auto t1 = chrono::steady_clock::now();
    RunResult r;
    r.found = ok;
    r.nodes = nodes;
    r.sec = chrono::duration<double>(t1 - t0).count();
    if (ok) r.marks.assign(sol, sol + k);
    return r;
}

static bool check_ruler(const vector<int>& r, int k, int maxlen) {
    if ((int)r.size() != k) return false;
    if (r[0] != 0 || r[k - 1] > maxlen) return false;
    for (int i = 1; i < k; ++i) if (r[i] <= r[i - 1]) return false;
    set<int> d;
    for (int i = 0; i < k; ++i)
        for (int j = i + 1; j < k; ++j) {
            int x = r[j] - r[i];
            if (d.count(x)) return false;
            d.insert(x);
        }
    return (int)d.size() == k * (k - 1) / 2;
}

int main(int argc, char** argv) {
    int Kmax = (argc > 1) ? atoi(argv[1]) : 13;
    // Published targets tested against the exhaustive search.
    // Index = mark count; target[1] = 0.
    const int target[29] = {0, 0, 1, 3, 6, 11, 17, 25, 34, 44, 55, 72, 85, 106,
                            127, 151, 177, 199, 216, 246, 283, 333, 356, 372,
                            425, 480, 492, 553, 585};
    if (Kmax > 28) Kmax = 28;
    memset(ogr, 0, sizeof(ogr));
    ogr[1] = 0;
    cout << "# Exhaustive Golomb-ruler verification, single thread\n";
    cout << "# Kmax=" << Kmax << "\n";
    for (int k = 2; k <= Kmax; ++k) {
        int Lopt = target[k];
        // The current order must remain 0 while proving its lower bound.
        ogr[k] = 0;
        RunResult u = run_exists(k, Lopt - 1);
        if (u.found) {
            cout << "ERROR k=" << k << " unexpected ruler at L=" << Lopt - 1 << "\n";
            return 2;
        }
        cout << "UNSAT k=" << k << " maxlen=" << Lopt - 1
             << " nodes=" << u.nodes << " sec=" << fixed << setprecision(3) << u.sec
             << " complete=1\n";
        if (Lopt - 1 > 127) {
            cout << "ERROR L too large for __int128 mask\n";
            return 2;
        }
        RunResult f = run_exists(k, Lopt);
        if (!f.found || !check_ruler(f.marks, k, Lopt)) {
            cout << "ERROR k=" << k << " no valid witness at L=" << Lopt << "\n";
            return 2;
        }
        cout << "WITNESS k=" << k << " L=" << Lopt
             << " nodes_found=" << f.nodes << " sec_found=" << fixed << setprecision(3) << f.sec
             << " marks=";
        for (int i = 0; i < k; ++i) cout << (i ? "," : "") << f.marks[i];
        cout << "\n";
        ogr[k] = Lopt; // now exact for use by larger orders
    }
    cout << "SUMMARY exact through k=" << Kmax << " OGR(" << Kmax << ")=" << ogr[Kmax] << "\n";
    return 0;
}
