// emc_exact.cpp -- exact computation of ex(n, M_{r,k}) = max #edges of an
// r-uniform hypergraph on n vertices with matching number <= k-1.
//
// Method: exhaustive enumeration of shifted (left-compressed) families.
// Justification (shifting lemma): for every family H with nu(H) <= s there is
// a shifted family H' with |H'| >= |H| and nu(H') <= s.  Hence the maximum is
// attained by a shifted family and an exhaustive search over shifted families
// is exact.
//
// The search enumerates order ideals of the poset of r-subsets of [n] ordered
// coordinate-wise.  Every node is checked exactly for nu <= s (bitset
// matching search).  Exhaustive: when it terminates the value is exact; with
// a node limit it reports UNKNOWN, never a wrong value.
//
// Build: g++ -O2 -o emc_exact emc_exact.cpp
// Run:   ./emc_exact n r k [node_limit]
// Output: EXACT n r k value nodes=<n>   + FAMILY <edge ids>
//         UNKNOWN n r k nodes=<n>

#include <bits/stdc++.h>
using namespace std;
typedef unsigned long long u64;

int n, r, s, E, W;
vector<vector<int>> edges;      // all r-subsets, lexicographic order
vector<vector<u64>> disj;       // disj[e] = bitset of edges disjoint from e
vector<char> inc;              // current ideal
vector<int> fam;               // current family (edge ids)
int best = -1;
vector<int> bestFam;
long long nodes = 0, nodeLimit = LLONG_MAX;
bool aborted = false;

static inline bool inter(int a, int b) {
    auto &A = edges[a], &B = edges[b];
    int i = 0, j = 0;
    while (i < r && j < r) {
        if (A[i] == B[j]) return true;
        if (A[i] < B[j]) i++; else j++;
    }
    return false;
}

// exact: does bitset family F contain t mutually disjoint edges (ids >= start)?
bool hasMatch(vector<u64> &F, int t, int start) {
    if (t == 0) return true;
    for (int e = start; e < E; e++) {
        if (!(F[e >> 6] >> (e & 63) & 1)) continue;
        if (t == 1) return true;
        vector<u64> G(W);
        for (int w = 0; w < W; w++) G[w] = F[w] & disj[e][w];
        if (hasMatch(G, t - 1, e + 1)) return true;
    }
    return false;
}

bool okFamily(const vector<int> &F) {
    vector<u64> bits(W, 0);
    for (int e : F) bits[e >> 6] |= 1ULL << (e & 63);
    return !hasMatch(bits, s + 1, 0);
}

// add edge e and its down-set (all f with f_i <= e_i); false if nu > s appears
bool tryInclude(int e, vector<int> &added) {
    for (int f = 0; f <= e; f++) {
        if (inc[f]) continue;
        bool le = true;
        for (int i = 0; i < r; i++) if (edges[f][i] > edges[e][i]) { le = false; break; }
        if (!le) continue;
        inc[f] = 1; fam.push_back(f); added.push_back(f);
        if (!okFamily(fam)) return false;
    }
    sort(fam.begin(), fam.end());
    return true;
}
void undoInclude(const vector<int> &added) {
    for (int f : added) inc[f] = 0;
    for (int a = (int)added.size() - 1; a >= 0; a--) {
        auto it = find(fam.begin(), fam.end(), added[a]);
        if (it != fam.end()) fam.erase(it);
    }
}

void dfs(int pos) {
    if (aborted) return;
    if (++nodes > nodeLimit) { aborted = true; return; }
    while (pos >= 0 && inc[pos]) pos--;
    if (pos < 0) {
        if ((int)fam.size() > best) { best = fam.size(); bestFam = fam; }
        return;
    }
    dfs(pos - 1);                 // exclude pos
    if (aborted) return;
    vector<int> added;
    if (tryInclude(pos, added)) dfs(pos - 1);   // include pos (forces down-set)
    undoInclude(added);
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: %s n r k [node_limit]\n", argv[0]); return 1; }
    n = atoi(argv[1]); r = atoi(argv[2]); s = atoi(argv[3]) - 1;
    if (argc > 4) nodeLimit = atoll(argv[4]);
    if (s < 0) { printf("EXACT %d %d 1 0 nodes=0\nFAMILY\n", n, r); return 0; }
    vector<int> comb(r);
    for (int i = 0; i < r; i++) comb[i] = i;
    while (true) {
        edges.push_back(comb);
        int i = r - 1;
        while (i >= 0 && comb[i] == n - r + i) i--;
        if (i < 0) break;
        comb[i]++;
        for (int j = i + 1; j < r; j++) comb[j] = comb[j - 1] + 1;
    }
    E = edges.size(); W = (E + 63) / 64;
    disj.assign(E, vector<u64>(W, 0));
    for (int a = 0; a < E; a++) for (int b = a + 1; b < E; b++)
        if (!inter(a, b)) { disj[a][b >> 6] |= 1ULL << (b & 63); disj[b][a >> 6] |= 1ULL << (a & 63); }
    inc.assign(E, 0);
    dfs(E - 1);
    if (aborted) { printf("UNKNOWN %d %d %d nodes=%lld\n", n, r, s + 1, nodes); return 2; }
    printf("EXACT %d %d %d %d nodes=%lld\n", n, r, s + 1, best, nodes);
    printf("FAMILY");
    for (int e : bestFam) printf(" %d", e);
    printf("\n");
    return 0;
}
