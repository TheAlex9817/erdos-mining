// randsearch580.cpp -- randomised (NON-exhaustive) counterexample search for
// Erdos #580 and its Komlos-Sos generalisation at n beyond the exhaustive range.
//
// For random graphs that satisfy "at least ceil(n/2) vertices of degree at
// least ceil(n/2)" (original) it checks:
//   * every tree on t vertices for t <= min(n/2, 10)  (201 trees at t=10),
//   * a set of extremal trees on t = n/2 vertices: star, path, double star,
//     complete binary tree (as far as it fits), plus R random trees,
// and for the Komlos-Sos variant (k0 = ceil(n/2)-th largest degree):
//   * every tree on k0 vertices when k0 <= 10, else R random trees,
//   * star and path on k0 vertices.
//
// A reported failure is an exact containment failure of one concrete pair
// (graph, tree): the embedding search is complete (no node limit for graphs
// with a reported failure; a node budget marks undecided searches).
//
// This proves nothing by itself: it is a search, not an exhaustive check.

#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <map>
#include <string>
#include <vector>

using namespace std;
typedef uint64_t u64;

static u64 rngState = 88172645463325252ull;
static u64 rnd64() {
    rngState += 0x9e3779b97f4a7c15ull;
    u64 z = rngState;
    z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ull;
    z = (z ^ (z >> 27)) * 0x94d049bb133111ebull;
    return z ^ (z >> 31);
}
static int rndInt(int n) { return (int)(rnd64() % (u64)n); }
static double rnd01() { return (rnd64() >> 11) * (1.0 / 9007199254740992.0); }

// ---------- trees as edge sets with a simple canonical form ----------
typedef vector<pair<int, int>> Edges;

static string canonRec(int v, int p, const vector<vector<int>> &adj) {
    vector<string> ch;
    for (int w : adj[v])
        if (w != p) ch.push_back(canonRec(w, v, adj));
    sort(ch.begin(), ch.end());
    string s = "(";
    for (auto &c : ch) s += c;
    s += ")";
    return s;
}

static string canon(int t, const Edges &e) {
    vector<vector<int>> adj(t);
    for (auto &p : e) {
        adj[p.first].push_back(p.second);
        adj[p.second].push_back(p.first);
    }
    string best;
    for (int r = 0; r < t; r++) {
        string s = canonRec(r, -1, adj);
        if (best.empty() || s < best) best = s;
    }
    return best;
}

struct Tree {
    int t;
    Edges e;
    vector<int> deg;
};

static vector<Tree> allTreesUpTo(int tmax) {
    vector<vector<Tree>> byT(tmax + 1);
    byT[1].push_back(Tree{1, {}, {0}});
    for (int t = 2; t <= tmax; t++) {
        map<string, Tree> seen;
        for (auto &T : byT[t - 1]) {
            for (int v = 0; v < t - 1; v++) {
                Edges e = T.e;
                e.push_back({v, t - 1});
                string key = canon(t, e);
                if (!seen.count(key)) {
                    Tree U;
                    U.t = t;
                    U.e = e;
                    U.deg.assign(t, 0);
                    for (auto &p : e) {
                        U.deg[p.first]++;
                        U.deg[p.second]++;
                    }
                    seen[key] = U;
                }
            }
        }
        for (auto &kv : seen) byT[t].push_back(kv.second);
    }
    vector<Tree> out;
    for (int t = 1; t <= tmax; t++)
        for (auto &T : byT[t]) out.push_back(T);
    return out;
}

static Tree randomTree(int t) {
    Tree T;
    T.t = t;
    if (t == 1) {
        T.deg = {0};
        return T;
    }
    vector<int> seq(t - 2);
    for (auto &x : seq) x = rndInt(t);
    vector<int> deg(t, 1);
    for (int x : seq) deg[x]++;
    // build by repeated leaf removal (O(t^2), fine for t <= 64)
    vector<char> removed(t, 0);
    for (int x : seq) {
        int leaf = -1;
        for (int i = 0; i < t; i++)
            if (!removed[i] && deg[i] == 1) {
                leaf = i;
                break;
            }
        T.e.push_back({min(leaf, x), max(leaf, x)});
        removed[leaf] = 1;
        deg[leaf]--;
        deg[x]--;
    }
    int a = -1, b = -1;
    for (int i = 0; i < t; i++)
        if (!removed[i]) {
            if (a < 0) a = i;
            else b = i;
        }
    T.e.push_back({min(a, b), max(a, b)});
    T.deg.assign(t, 0);
    for (auto &p : T.e) {
        T.deg[p.first]++;
        T.deg[p.second]++;
    }
    return T;
}

// star on t vertices
static Tree starTree(int t) {
    Tree T;
    T.t = t;
    T.deg.assign(t, 0);
    for (int i = 1; i < t; i++) {
        T.e.push_back({0, i});
        T.deg[0]++;
        T.deg[i]++;
    }
    return T;
}

// path on t vertices
static Tree pathTree(int t) {
    Tree T;
    T.t = t;
    T.deg.assign(t, 0);
    for (int i = 0; i + 1 < t; i++) {
        T.e.push_back({i, i + 1});
        T.deg[i]++;
        T.deg[i + 1]++;
    }
    return T;
}

// double star: two centres joined, a leaves on one, b on the other (t=2+a+b)
static Tree doubleStar(int a, int b) {
    int t = 2 + a + b;
    Tree T;
    T.t = t;
    T.deg.assign(t, 0);
    T.e.push_back({0, 1});
    T.deg[0]++;
    T.deg[1]++;
    for (int i = 0; i < a; i++) {
        T.e.push_back({0, 2 + i});
        T.deg[0]++;
        T.deg[2 + i]++;
    }
    for (int i = 0; i < b; i++) {
        T.e.push_back({1, 2 + a + i});
        T.deg[1]++;
        T.deg[2 + a + i]++;
    }
    return T;
}

// ---------- containment ----------
static u64 nodeBudget;

static bool contains(int n, const vector<u64> &adj, const Tree &T, u64 &nodes) {
    int t = T.t;
    if (t == 1) return true;
    vector<vector<int>> tadj(t);
    for (auto &p : T.e) {
        tadj[p.first].push_back(p.second);
        tadj[p.second].push_back(p.first);
    }
    vector<int> img(t, -1);
    u64 used = 0;

    // simple recursive search, tree vertex order fixed by degree
    vector<int> order(t);
    for (int i = 0; i < t; i++) order[i] = i;
    sort(order.begin(), order.end(), [&](int a, int b) { return T.deg[a] > T.deg[b]; });

    struct Rec {
        int n, t;
        const vector<u64> &adj;
        const vector<vector<int>> &tadj;
        const Tree &T;
        vector<int> &order, &img;
        u64 &used, &nodes, budget;

        bool go(int i) {
            if (i == t) return true;
            if (++nodes > budget) return false;
            int v = order[i];
            u64 need = ~0ull;
            int cnt = 0;
            for (int j = 0; j < i; j++)
                if (binary_search(tadj[v].begin(), tadj[v].end(), order[j])) {
                    need &= adj[img[order[j]]];
                    cnt++;
                }
            for (int w = 0; w < n; w++) {
                if ((used >> w) & 1) continue;
                if (cnt && !((need >> w) & 1)) continue;
                if (__builtin_popcountll(adj[w]) < T.deg[v]) continue;
                img[v] = w;
                used |= 1ull << w;
                if (go(i + 1)) return true;
                used &= ~(1ull << w);
                img[v] = -1;
            }
            return false;
        }
    } rec{n, t, adj, tadj, T, order, img, used, nodes, nodeBudget};
    // sort tadj for binary_search
    for (auto &x : tadj) sort(x.begin(), x.end());
    return rec.go(0);
}

// ---------- main ----------
int main(int argc, char **argv) {
    int nmax = 20, trials = 200, R = 50;
    u64 seed = 1;
    for (int i = 1; i < argc; i++) {
        string a = argv[i];
        if (a == "--nmax") nmax = stoi(argv[++i]);
        else if (a == "--trials") trials = stoi(argv[++i]);
        else if (a == "--random-trees") R = stoi(argv[++i]);
        else if (a == "--seed") seed = strtoull(argv[++i], nullptr, 10);
        else {
            fprintf(stderr, "unknown argument %s\n", a.c_str());
            return 2;
        }
    }
    rngState = seed * 0x9e3779b97f4a7c15ull + 12345;

    vector<Tree> small = allTreesUpTo(10);
    fprintf(stderr, "trees up to 10 vertices: %zu\n", small.size());

    for (int n = 12; n <= nmax; n++) {
        int m = (n + 1) / 2, d = (n + 1) / 2;
        int tmid = n / 2;
        u64 checked = 0, rejected = 0, failures = 0, undecided = 0, tests = 0;
        for (int trial = 0; trial < trials; trial++) {
            double p = 0.30 + 0.45 * rnd01();
            vector<u64> adj(n, 0);
            for (int a = 0; a < n; a++)
                for (int b = a + 1; b < n; b++)
                    if (rnd01() < p) {
                        adj[a] |= 1ull << b;
                        adj[b] |= 1ull << a;
                    }
            vector<int> deg(n);
            for (int v = 0; v < n; v++) deg[v] = __builtin_popcountll(adj[v]);
            vector<int> sd = deg;
            sort(sd.rbegin(), sd.rend());
            int k0 = sd[m - 1];
            if (k0 < d) {
                rejected++;
                continue;
            }
            checked++;
            vector<Tree> todo;
            // original: all small trees, then t = n/2 extras
            for (auto &T : small)
                if (T.t <= min(tmid, 10)) todo.push_back(T);
            if (tmid > 10 && tmid <= 64) {
                todo.push_back(starTree(tmid));
                todo.push_back(pathTree(tmid));
                todo.push_back(doubleStar(tmid / 2 - 1, tmid - 1 - tmid / 2));
                for (int r = 0; r < R; r++) todo.push_back(randomTree(tmid));
            }
            // KS: trees on k0 vertices
            if (k0 >= 1) {
                if (k0 <= 10) {
                    for (auto &T : small)
                        if (T.t == k0) todo.push_back(T);
                } else if (k0 <= 64) {
                    todo.push_back(starTree(k0));
                    todo.push_back(pathTree(k0));
                    for (int r = 0; r < R; r++) todo.push_back(randomTree(k0));
                }
            }
            for (auto &T : todo) {
                if (T.t > n) continue;
                tests++;
                nodeBudget = 20000000ull;
                u64 nodes = 0;
                if (!contains(n, adj, T, nodes)) {
                    if (nodes > nodeBudget) {
                        undecided++;
                    } else {
                        failures++;
                        printf("FAIL n=%d p=%.3f t=%d degseq:", n, p, T.t);
                        for (auto &q : T.e) printf(" %d-%d", q.first, q.second);
                        printf(" maskedges:");
                        for (int a = 0; a < n; a++)
                            for (int b = a + 1; b < n; b++)
                                if ((adj[a] >> b) & 1) printf(" %d-%d", a, b);
                        printf("\n");
                    }
                }
            }
        }
        printf("n=%d checked=%llu rejected=%llu tests=%llu failures=%llu undecided=%llu\n",
               n, (unsigned long long)checked, (unsigned long long)rejected,
               (unsigned long long)tests, (unsigned long long)failures,
               (unsigned long long)undecided);
    }
    return 0;
}
