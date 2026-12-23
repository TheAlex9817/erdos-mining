// check580.cpp -- exhaustive checker for Erdos problem #580 and its
// Komlos-Sos generalisation.
//
// Statement checked (original, erdosproblems.com/580):
//   Let G be a graph on n vertices with at least n/2 vertices of degree at
//   least n/2.  Then G contains every tree on at most n/2 vertices.
//   Integer form (FormalConjectures Erdos580.erdos_580):
//   if  n <= 2*#{v : n <= 2*deg v}  then for every m with 2m <= n every
//   m-vertex tree is contained in G.
//
// Komlos-Sos generalisation (Erdos580.variants.komlos_sos):
//   for every n>0 and k, if n <= 2*#{v : k <= deg v} then G contains every
//   k-vertex tree.
//   For a fixed G, the hypothesis holds exactly for k <= k0, where k0 is the
//   (ceil(n/2))-th largest degree (0 if that degree is 0).  Containment of all
//   k0-vertex trees implies containment of all k-vertex trees for k < k0
//   (every k-tree is a subtree of some k0-tree), so checking k = k0 is
//   equivalent; --ks-exact re-checks every k <= k0 as a control.
//
// Input: graph6, one graph per line (nauty geng -q output).
// Output: counters on stdout; failure certificates on stderr.
//
// Build: g++ -O3 -march=native -o check580 check580.cpp

#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <functional>
#include <iostream>
#include <map>
#include <queue>
#include <set>
#include <string>
#include <vector>

using namespace std;
typedef unsigned long long u64;
typedef uint32_t u32;

struct Tree {
    int t = 0;
    vector<pair<int, int>> edges;
    vector<u32> adj;   // adjacency bitmask over tree vertices
    vector<int> deg;   // per tree vertex
    vector<int> sdeg;  // degrees sorted descending
    vector<int> order; // embedding order
};

// ---------- canonical form (AHU rooted at centre(s)) ----------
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

static string canonTree(const vector<vector<int>> &adj) {
    int n = (int)adj.size();
    if (n == 1) return "()";
    vector<int> d(n), leaves;
    for (int i = 0; i < n; i++) d[i] = (int)adj[i].size();
    queue<int> q;
    vector<char> dead(n, 0);
    for (int i = 0; i < n; i++)
        if (d[i] <= 1) q.push(i);
    int alive = n;
    while (alive > 2) {
        int sz = (int)q.size();
        for (int it = 0; it < sz; it++) {
            int v = q.front();
            q.pop();
            dead[v] = 1;
            alive--;
            for (int w : adj[v])
                if (!dead[w] && --d[w] == 1) q.push(w);
        }
    }
    vector<int> centers;
    for (int i = 0; i < n; i++)
        if (!dead[i]) centers.push_back(i);
    string best;
    for (int c : centers) {
        string s = canonRec(c, -1, adj);
        if (best.empty() || s < best) best = s;
    }
    return best;
}

// ---------- non-isomorphic trees on t vertices ----------
// generated incrementally from t-1 by attaching one leaf; dedup by canonical form
static vector<Tree> treesOn(int t, const vector<Tree> &prev) {
    // adjacency lists of previous trees
    vector<vector<vector<int>>> raw; // per tree adjacency lists
    for (auto &tr : prev) {
        vector<vector<int>> a(tr.t);
        for (auto &e : tr.edges) {
            a[e.first].push_back(e.second);
            a[e.second].push_back(e.first);
        }
        raw.push_back(a);
    }
    map<string, vector<vector<int>>> uniq;
    for (auto &a : raw) {
        int s = (int)a.size();
        for (int v = 0; v < s; v++) {
            vector<vector<int>> b = a;
            b[v].push_back(s);
            b.push_back({v});
            string key = canonTree(b);
            if (!uniq.count(key)) uniq[key] = b;
        }
    }
    vector<Tree> out;
    for (auto &kv : uniq) {
        Tree tr;
        auto &a = kv.second;
        tr.t = (int)a.size();
        for (int v = 0; v < tr.t; v++)
            for (int w : a[v])
                if (v < w) tr.edges.push_back({v, w});
        tr.adj.assign(tr.t, 0);
        tr.deg.assign(tr.t, 0);
        for (auto &e : tr.edges) {
            tr.adj[e.first] |= 1u << e.second;
            tr.adj[e.second] |= 1u << e.first;
            tr.deg[e.first]++;
            tr.deg[e.second]++;
        }
        tr.sdeg = tr.deg;
        sort(tr.sdeg.rbegin(), tr.sdeg.rend());
        // embedding order: start at max degree, then max placed-neighbour count
        vector<int> ord;
        vector<char> used(tr.t, 0);
        int start = max_element(tr.deg.begin(), tr.deg.end()) - tr.deg.begin();
        ord.push_back(start);
        used[start] = 1;
        while ((int)ord.size() < tr.t) {
            int best = -1, bk = -1, bd = -1;
            for (int v = 0; v < tr.t; v++) {
                if (used[v]) continue;
                int nb = 0;
                for (int j = 0; j < (int)ord.size(); j++)
                    if ((tr.adj[v] >> ord[j]) & 1u) nb++;
                if (nb > bk || (nb == bk && tr.deg[v] > bd)) {
                    best = v;
                    bk = nb;
                    bd = tr.deg[v];
                }
            }
            ord.push_back(best);
            used[best] = 1;
        }
        tr.order = ord;
        out.push_back(move(tr));
    }
    return out;
}

// ---------- graph6 ----------
static u32 g6val(char c) { return (u32)(c - 63); }

static int parseG6(const string &s, vector<u32> &adj) {
    if (s.empty()) return -1;
    int n;
    if (s[0] == '~') return -1; // only n <= 62 supported here
    n = s[0] - 63;
    adj.assign(n, 0);
    int bitpos = 0;
    for (size_t i = 1; i < s.size(); i++) {
        u32 v = g6val(s[i]);
        for (int b = 5; b >= 0; b--) {
            int bit = (v >> b) & 1u;
            if (bitpos < n * (n - 1) / 2 && bit) {
                // position -> (i<j) pair in row-major order
                int idx = bitpos;
                int a = 0;
                while (idx >= n - 1 - a) {
                    idx -= n - 1 - a;
                    a++;
                }
                int bb = a + 1 + idx;
                adj[a] |= 1u << bb;
                adj[bb] |= 1u << a;
            }
            bitpos++;
        }
    }
    return n;
}

static string toG6(int n, const vector<u32> &adj) {
    string s;
    s.push_back((char)(n + 63));
    int cur = 0, cnt = 0;
    for (int a = 0; a < n; a++)
        for (int b = a + 1; b < n; b++) {
            cur = (cur << 1) | (int)((adj[a] >> b) & 1u);
            if (++cnt == 6) {
                s.push_back((char)(cur + 63));
                cur = 0;
                cnt = 0;
            }
        }
    if (cnt) {
        cur <<= (6 - cnt);
        s.push_back((char)(cur + 63));
    }
    return s;
}

// ---------- containment ----------
static bool containsTree(int n, const vector<u32> &adjG, const vector<int> &degG,
                         const vector<int> &sdG, const vector<int> &vorder,
                         const Tree &T) {
    // degree dominance necessary condition
    {
        for (int i = 0, j = 0; i < T.t; i++) {
            if (T.sdeg[i] == 0) continue;
            if (j >= n || sdG[j] < T.sdeg[i]) return false;
            j++;
        }
    }
    if (T.t == 1) return true;
    vector<int> img(T.t, -1);
    u32 used = 0;
    u32 all = (n >= 32) ? 0xffffffffu : ((1u << n) - 1);

    function<bool(int)> bt = [&](int i) -> bool {
        if (i == T.t) return true;
        int v = T.order[i];
        u32 cand = all & ~used;
        for (int j = 0; j < i; j++) {
            int u = T.order[j];
            if ((T.adj[v] >> u) & 1u) cand &= adjG[img[u]];
        }
        for (int w : vorder) {
            if (!((cand >> w) & 1u)) continue;
            if (degG[w] < T.deg[v]) continue;
            img[v] = w;
            used |= 1u << w;
            if (bt(i + 1)) return true;
            used &= ~(1u << w);
            img[v] = -1;
        }
        return false;
    };
    return bt(0);
}

int main(int argc, char **argv) {
    ios::sync_with_stdio(false);
    int n = -1;
    string mode = "both";
    bool verdicts = false, ksExact = false, dumpTrees = false;
    int minWitness = -1, degThreshold = -1, treeMax = -1;

    for (int i = 1; i < argc; i++) {
        string a = argv[i];
        auto next = [&]() { return string(argv[++i]); };
        if (a == "--n") n = stoi(next());
        else if (a == "--mode") mode = next();
        else if (a == "--verdicts") verdicts = true;
        else if (a == "--ks-exact") ksExact = true;
        else if (a == "--min-witness") minWitness = stoi(next());
        else if (a == "--deg-threshold") degThreshold = stoi(next());
        else if (a == "--tree-max") treeMax = stoi(next());
        else if (a == "--dump-trees") dumpTrees = true;
        else {
            fprintf(stderr, "unknown argument %s\n", a.c_str());
            return 2;
        }
    }
    if (n < 0) {
        fprintf(stderr, "usage: %s --n N [--mode orig|ks|both] [--verdicts] "
                        "[--ks-exact] [--min-witness M] [--deg-threshold D] "
                        "[--tree-max T]\n", argv[0]);
        return 2;
    }
    int m = minWitness >= 0 ? minWitness : (n + 1) / 2;      // ceil(n/2)
    int d = degThreshold >= 0 ? degThreshold : (n + 1) / 2;  // ceil(n/2)
    int tmax = treeMax >= 0 ? treeMax : n / 2;               // floor(n/2)
    bool doOrig = (mode == "orig" || mode == "both");
    bool doKs = (mode == "ks" || mode == "both");

    // trees 1..max(tmax, n-1)
    int need = max(tmax, n - 1);
    vector<vector<Tree>> trees(need + 1);
    if (need >= 1) {
        trees[1].push_back(Tree{1, {}, {0}, {0}, {0}, {0}});
        for (int t = 2; t <= need; t++) trees[t] = treesOn(t, trees[t - 1]);
    }

    if (dumpTrees) {
        for (int t = 1; t <= need; t++)
            for (auto &T : trees[t]) {
                vector<string> es;
                for (auto &e : T.edges)
                    es.push_back(to_string(e.first) + "-" + to_string(e.second));
                sort(es.begin(), es.end());
                printf("t=%d", t);
                for (auto &e : es) printf(" %s", e.c_str());
                printf("\n");
            }
        return 0;
    }

    u64 total = 0, sat580 = 0, miss580 = 0, satKS = 0, missKS = 0;
    vector<u64> k0hist(n + 1, 0);
    u64 ksExactMismatch = 0;
    string line;
    char buf[1 << 16];
    vector<u32> adj;
    string s;
    setvbuf(stdin, buf, _IOFBF, sizeof buf);
    while (getline(cin, s)) {
        if (s.empty()) continue;
        int nn = parseG6(s, adj);
        if (nn != n) {
            fprintf(stderr, "bad graph6 (n=%d expected %d): %s\n", nn, n, s.c_str());
            return 1;
        }
        total++;
        vector<int> deg(n, 0);
        for (int v = 0; v < n; v++) deg[v] = __builtin_popcount(adj[v]);
        vector<int> sd = deg;
        sort(sd.rbegin(), sd.rend());
        vector<int> vorder(n);
        for (int i = 0; i < n; i++) vorder[i] = i;
        sort(vorder.begin(), vorder.end(),
             [&](int a, int b) { return deg[a] > deg[b]; });
        int k0 = (m >= 1 && m <= n) ? sd[m - 1] : 0;
        k0hist[k0]++;

        bool s580 = (k0 >= d);
        bool ok580 = true, okKS = true;
        if (s580 && doOrig) {
            sat580++;
            for (int t = 1; t <= tmax && ok580; t++)
                for (auto &T : trees[t])
                    if (!containsTree(n, adj, deg, sd, vorder, T)) {
                        ok580 = false;
                        fprintf(stderr, "FAIL580 %s t=%d\n", s.c_str(), t);
                        break;
                    }
            if (!ok580) miss580++;
        }
        if (k0 >= 1 && doKs) {
            satKS++;
            // strongest required k is k0
            if (!trees[k0].empty()) {
                for (auto &T : trees[k0])
                    if (!containsTree(n, adj, deg, sd, vorder, T)) {
                        okKS = false;
                        fprintf(stderr, "FAILKS %s k=%d\n", s.c_str(), k0);
                        break;
                    }
            } else {
                // k0 > need should not happen for k0 <= n-1
                fprintf(stderr, "internal: no trees on %d vertices\n", k0);
                return 1;
            }
            if (!okKS) missKS++;
            if (ksExact && okKS) {
                for (int k = 1; k <= k0 && ksExact; k++)
                    for (auto &T : trees[k])
                        if (!containsTree(n, adj, deg, sd, vorder, T)) {
                            ksExactMismatch++;
                            fprintf(stderr, "EXACT-K-MISMATCH %s k=%d\n", s.c_str(), k);
                            break;
                        }
            }
        }
        if (verdicts) {
            printf("%s %d %d %d %d %d\n", s.c_str(), k0, (int)s580, (int)ok580,
                   (int)(k0 >= 1), (int)okKS);
        }
    }
    FILE *sum = verdicts ? stderr : stdout;
    fprintf(sum, "n=%d m=%d d=%d tmax=%d mode=%s\n", n, m, d, tmax, mode.c_str());
    fprintf(sum, "total=%llu sat580=%llu miss580=%llu satKS=%llu missKS=%llu ks_exact_mismatch=%llu\n",
            total, sat580, miss580, satKS, missKS, ksExactMismatch);
    fprintf(sum, "k0hist:");
    for (int k = 0; k <= n; k++)
        if (k0hist[k]) fprintf(sum, " %d:%llu", k, k0hist[k]);
    fprintf(sum, "\n");
    fprintf(sum, "trees:");
    for (int t = 1; t <= need; t++) fprintf(sum, " %d:%zu", t, trees[t].size());
    fprintf(sum, "\n");
    return (miss580 || missKS) ? 1 : 0;
}
