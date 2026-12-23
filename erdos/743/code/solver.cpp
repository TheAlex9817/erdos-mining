// solver.cpp -- exact tree-packing search for instances of the tree packing
// conjecture (Erdos #743): trees T_2,...,T_n with |V(T_k)| = k pack edge-disjointly
// into K_n.
//
// Modes
//   enumerate --n N --treedir DIR --blocks OUT --stats OUT [--certs OUT]
//        Exhaustively solve every combination of unlabeled tree shapes
//        (Cartesian product over k = 2..N).  Writes a per-block 128-bit
//        certificate digest stream (deterministic) and per-block statistics.
//   cert --n N --treedir DIR --seq IDX
//        Print the certificate of one combination (JSON) or sat:false.
//   instance --n N --file F
//        Solve one explicit instance: first line N, then one line per tree
//        "k u1 v1 u2 v2 ...".  Used for controls.  Exit 10 when UNSAT.
//   rand --n N --treedir DIR --count C --seed S [--nonstar]
//        Solve C random combinations, print JSONL certificates.
//
// Build: g++ -O3 -march=native -fopenmp -std=c++17 -o solver solver.cpp

#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <vector>
#include <string>
#include <algorithm>
#include <omp.h>

using namespace std;

typedef uint64_t u64;

static inline int popc(u64 x){ return __builtin_popcountll(x); }
static inline int ctz(u64 x){ return __builtin_ctzll(x); }

struct Rng { // splitmix64
    u64 s;
    explicit Rng(u64 seed): s(seed) {}
    u64 next(){ u64 z = (s += 0x9e3779b97f4a7c15ULL);
        z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
        z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
        return z ^ (z >> 31); }
    u64 below(u64 m){ return next() % m; }
};

// ---------------------------------------------------------------- tree data

struct Tree {
    int k = 0;
    vector<pair<int,int>> edges;
    vector<u64> adj;      // adj[u] over tree vertices
    vector<int> deg;
    vector<int> ord;      // placement order (BFS from a high-degree root)
    vector<int> par;      // parent index in ord (-1 for root)
    vector<int> nch;      // number of children (in ord) of each ord index
    int maxdeg = 0;
};

static bool read_tree(const string& line, int k, Tree& t){
    t.k = k;
    t.edges.clear();
    t.adj.assign(k, 0);
    t.deg.assign(k, 0);
    vector<int> tok;
    {
        const char* p = line.c_str();
        while (*p){
            while (*p == ' ') ++p;
            if (!*p) break;
            tok.push_back((int)strtol(p, (char**)&p, 10));
        }
    }
    if ((int)tok.size() != 2*(k-1)) return false;
    for (int i = 0; i + 1 < (int)tok.size(); i += 2){
        int u = tok[i], v = tok[i+1];
        if (u < 0 || v < 0 || u >= k || v >= k || u == v) return false;
        t.edges.push_back({u, v});
        t.adj[u] |= 1ULL << v;
        t.adj[v] |= 1ULL << u;
        t.deg[u]++; t.deg[v]++;
    }
    { // connected check (k-1 edges + connected => tree)
        vector<int> seen(k, 0);
        vector<int> st{0};
        seen[0] = 1;
        int cnt = 1;
        while (!st.empty()){
            int v = st.back(); st.pop_back();
            u64 m = t.adj[v];
            while (m){ int w = ctz(m); m &= m-1; if (!seen[w]){ seen[w]=1; cnt++; st.push_back(w);} }
        }
        if (cnt != k) return false;
    }
    t.maxdeg = 0;
    for (int d : t.deg) t.maxdeg = max(t.maxdeg, d);
    // placement order: BFS from max-degree vertex, children by decreasing degree
    int root = 0;
    for (int v = 1; v < k; v++) if (t.deg[v] > t.deg[root]) root = v;
    t.ord.clear(); t.par.clear();
    vector<int> q{root};
    vector<char> vis(k, 0);
    vis[root] = 1;
    t.ord.push_back(root); t.par.push_back(-1);
    for (size_t qi = 0; qi < q.size(); qi++){
        int v = q[qi];
        vector<int> ch;
        u64 m = t.adj[v];
        while (m){ int w = ctz(m); m &= m-1; if (!vis[w]){ vis[w]=1; ch.push_back(w);} }
        sort(ch.begin(), ch.end(), [&](int a, int b){ return t.deg[a] > t.deg[b]; });
        for (int w : ch){ q.push_back(w); t.ord.push_back(w); t.par.push_back(-1); }
    }
    for (int i = 0; i < k; i++){
        int u = t.ord[i];
        if (u == root) continue;
        u64 m = t.adj[u];
        int p = -1;
        while (m){ int w = ctz(m); m &= m-1;
            for (int j = 0; j < i; j++) if (t.ord[j] == w){ p = j; break; }
            if (p >= 0) break;
        }
        t.par[i] = p;
    }
    t.nch.assign(k, 0);
    for (int i = 0; i < k; i++) if (t.par[i] >= 0) t.nch[t.par[i]]++;
    return true;
}

// ---------------------------------------------------------------- search

static const int MAXN = 32;
static const int MAXT = 32;

struct Solver {
    int n = 0;
    u64 rem[MAXN];        // rem[v]: unused neighbours of v
    int sol[MAXT*MAXN];   // certificate: sol[ti*n + v]
    long long nodes = 0;
    long long nodeLimit = (long long)4e8;
    bool aborted = false;
    const Tree* trees[MAXT];
    int nt = 0;
    bool fixFirst = true;

    void init(int n_, const Tree* const* ts, int nt_, long long limit){
        n = n_; nt = nt_;
        u64 full = (n == 64) ? ~0ULL : ((1ULL<<n)-1);
        for (int a = 0; a < n; a++) rem[a] = full & ~(1ULL<<a);
        for (int i = 0; i < nt; i++) trees[i] = ts[i];
        nodes = 0; nodeLimit = limit; aborted = false;
    }

    // necessary condition: degree majorisation between remaining tree
    // vertices and remaining K_n degrees
    bool degreePrune(int ti){
        int ca[MAXN] = {0}, cc[MAXN] = {0};
        for (int i = ti; i < nt; i++)
            for (int d : trees[i]->deg) ca[d]++;
        for (int v = 0; v < n; v++) cc[popc(rem[v])]++;
        int sa = 0, sc = 0, dv = n-1;
        for (int d = n-1; d >= 0; d--){
            for (int t = 0; t < ca[d]; t++){
                sa += d;
                while (sc < sa && dv >= 0){
                    if (cc[dv] == 0){ dv--; continue; }
                    sc += dv; cc[dv]--;
                }
                if (sc < sa) return false;
            }
        }
        return true;
    }

    bool solveFrom(int ti){
        if (ti == nt) return true;
        if (aborted) return false;
        if (nodes > nodeLimit){ aborted = true; return false; }
        if (!degreePrune(ti)) return false;
        int pos[MAXN];       // per-tree state: no clobbering across recursion
        u64 usedMask = 0;
        return place(ti, 0, pos, usedMask, -1);
    }

    bool place(int ti, int idx, int* pos, u64& usedMask, int lastLeaf){
        const Tree& t = *trees[ti];
        int k = t.k;
        if (idx == k){
            int pa[MAXN], pb[MAXN];
            for (int e = 0; e < k-1; e++){
                int a = pos[t.edges[e].first], b = pos[t.edges[e].second];
                pa[e] = a; pb[e] = b;
                rem[a] &= ~(1ULL<<b);
                rem[b] &= ~(1ULL<<a);
            }
            for (int v = 0; v < k; v++) sol[ti*n + v] = pos[v];
            bool ok = false;
            if (ti+1 == nt) ok = true;
            else if (solveFrom(ti+1)) ok = true;
            if (ok) return true;
            for (int e = 0; e < k-1; e++){
                rem[pa[e]] |= 1ULL<<pb[e];
                rem[pb[e]] |= 1ULL<<pa[e];
            }
            return false;
        }
        nodes++;
        if (nodes > nodeLimit){ aborted = true; return false; }
        int u = t.ord[idx];
        int pidx = t.par[idx];
        int p = (pidx < 0) ? -1 : t.ord[pidx];   // parent as tree vertex
        u64 cand;
        if (p < 0){
            if (ti == 0 && fixFirst && k == n){
                // all embeddings of a spanning tree are equivalent under S_n
                int w = u;
                if (usedMask & (1ULL<<w)) return false;
                pos[u] = w; usedMask |= 1ULL<<w;
                if (forwardCheck(t, idx, w, usedMask) && place(ti, idx+1, pos, usedMask, lastLeaf)) return true;
                usedMask &= ~(1ULL<<w);
                return false;
            }
            cand = (n == 64) ? ~0ULL : ((1ULL<<n)-1);
        } else {
            cand = rem[pos[p]] & ~usedMask;
        }
        while (cand){
            int w = ctz(cand);
            cand &= cand-1;
            if (usedMask & (1ULL<<w)) continue;
            // symmetry break for stars: leaves are interchangeable, so require
            // increasing leaf images (any leaf order gives the same edge set)
            int nl = lastLeaf;
            if (t.maxdeg == t.k-1 && idx > 0){
                if (idx > 1 && w <= lastLeaf) continue;
                nl = w;
            }
            pos[u] = w; usedMask |= 1ULL<<w;
            if (forwardCheck(t, idx, w, usedMask) && place(ti, idx+1, pos, usedMask, nl)) return true;
            usedMask &= ~(1ULL<<w);
        }
        return false;
    }

    bool forwardCheck(const Tree& t, int idx, int w, u64 usedMask){
        int unplaced = t.nch[idx];
        if (unplaced == 0) return true;
        return popc(rem[w] & ~usedMask) >= unplaced;
    }
};

// ---------------------------------------------------------------- hashing

static inline u64 fnv1a(u64 h, const unsigned char* p, size_t len, u64 prime){
    for (size_t i = 0; i < len; i++){ h ^= p[i]; h *= prime; }
    return h;
}
static const u64 P1 = 1099511628211ULL, O1 = 1469598103934665603ULL;
static const u64 P2 = 0x100000001b3ULL,  O2 = 0xcbf29ce484222325ULL;

static inline u64 fnv_u64(u64 h, u64 x, u64 prime){
    for (int i = 0; i < 8; i++){ h ^= (x >> (8*i)) & 0xff; h *= prime; }
    return h;
}

// ---------------------------------------------------------------- global

static vector<vector<Tree>> g_trees;

static bool load_trees(const string& dir, int nMax){
    g_trees.assign(nMax+1, {});
    for (int k = 2; k <= nMax; k++){
        char path[512];
        snprintf(path, sizeof path, "%s/trees_%d.txt", dir.c_str(), k);
        FILE* f = fopen(path, "rb");
        if (!f){ fprintf(stderr, "cannot open %s\n", path); return false; }
        char* line = nullptr; size_t cap = 0;
        ssize_t len;
        while ((len = getline(&line, &cap, f)) >= 0){
            if (len && line[len-1] == '\n') line[len-1] = 0;
            Tree t;
            if (!read_tree(line, k, t)){ fprintf(stderr, "bad tree line in %s\n", path); free(line); fclose(f); return false; }
            g_trees[k].push_back(t);
        }
        free(line); fclose(f);
        if (g_trees[k].empty()){ fprintf(stderr, "no trees for k=%d\n", k); return false; }
    }
    return true;
}

static long long total_seqs(int n){
    long long t = 1;
    for (int k = 2; k <= n; k++) t *= (long long)g_trees[k].size();
    return t;
}

static void print_cert_json(int n, const Tree* const* inst, int nt, const Solver& S){
    printf("{\"n\": %d, \"sat\": true, \"trees\": [", n);
    for (int i = 0; i < nt; i++){
        if (i) printf(", ");
        printf("{\"k\": %d, \"map\": [", inst[i]->k);
        for (int v = 0; v < inst[i]->k; v++){
            if (v) printf(", ");
            printf("%d", S.sol[i*n + v]);
        }
        printf("], \"edges\": [");
        for (size_t e = 0; e < inst[i]->edges.size(); e++){
            if (e) printf(", ");
            int a = inst[i]->edges[e].first, b = inst[i]->edges[e].second;
            printf("[%d, %d]", S.sol[i*n + a], S.sol[i*n + b]);
        }
        printf("]}");
    }
    printf("]}");
}

// ---------------------------------------------------------------- main

struct Args {
    string mode;
    int n = 0;
    string treedir, blocksOut, statsOut, certsOut, file;
    long long seq = -1, count = 0, seed = 0, nodeLimit = (long long)4e8;
    bool nonstarOnly = false;
};

int main(int argc, char** argv){
    Args A;
    for (int i = 1; i < argc; i++){
        string s = argv[i];
        auto nxt = [&](){ return string(argv[++i]); };
        if (s == "enumerate") A.mode = s;
        else if (s == "cert") A.mode = s;
        else if (s == "instance") A.mode = s;
        else if (s == "rand") A.mode = s;
        else if (s == "--n") A.n = stoi(nxt());
        else if (s == "--treedir") A.treedir = nxt();
        else if (s == "--blocks") A.blocksOut = nxt();
        else if (s == "--stats") A.statsOut = nxt();
        else if (s == "--certs") A.certsOut = nxt();
        else if (s == "--file") A.file = nxt();
        else if (s == "--seq") A.seq = stoll(nxt());
        else if (s == "--count") A.count = stoll(nxt());
        else if (s == "--seed") A.seed = stoll(nxt());
        else if (s == "--limit") A.nodeLimit = stoll(nxt());
        else if (s == "--nonstar") A.nonstarOnly = true;
        else { fprintf(stderr, "unknown arg %s\n", s.c_str()); return 2; }
    }
    if (A.mode.empty() || A.n <= 0){ fprintf(stderr, "usage: see source header\n"); return 2; }
    if (A.mode != "instance" && !load_trees(A.treedir, A.n)) return 2;

    if (A.mode == "cert"){
        int dig[MAXN];
        {
            long long x = A.seq;
            for (int k = 2; k <= A.n; k++){ dig[k] = (int)(x % g_trees[k].size()); x /= (long long)g_trees[k].size(); }
        }
        const Tree* inst[MAXT];
        for (int k = A.n; k >= 2; k--) inst[A.n-k] = &g_trees[k][dig[k]];
        Solver S;
        S.init(A.n, inst, A.n-1, A.nodeLimit);
        bool sat = S.solveFrom(0);
        if (!sat){
            printf("{\"n\": %d, \"seq\": %lld, \"sat\": false, \"nodes\": %lld, \"aborted\": %s}\n",
                   A.n, A.seq, S.nodes, S.aborted ? "true" : "false");
            return S.aborted ? 11 : 10;
        }
        printf("{\"n\": %d, \"seq\": %lld, \"nodes\": %lld, \"cert\": ", A.n, A.seq, S.nodes);
        print_cert_json(A.n, inst, A.n-1, S);
        printf("}\n");
        return 0;
    }

    if (A.mode == "instance"){
        FILE* f = fopen(A.file.c_str(), "rb");
        if (!f){ fprintf(stderr, "cannot open %s\n", A.file.c_str()); return 2; }
        int n = A.n;
        vector<Tree> inst;
        char* line = nullptr; size_t cap = 0; ssize_t len;
        while ((len = getline(&line, &cap, f)) >= 0){
            if (len && line[len-1] == '\n') line[len-1] = 0;
            if (!len || line[0] == '#') continue;
            char* p = line;
            int k = (int)strtol(p, &p, 10);
            while (*p == ' ') ++p;
            if (!*p) continue; // header line "N"
            Tree t;
            if (!read_tree(string(p), k, t)){ fprintf(stderr, "bad instance line: %s\n", line); free(line); fclose(f); return 2; }
            inst.push_back(t);
        }
        free(line); fclose(f);
        sort(inst.begin(), inst.end(), [](const Tree& a, const Tree& b){ return a.k > b.k; });
        const Tree* ptrs[MAXT];
        for (int i = 0; i < (int)inst.size(); i++) ptrs[i] = &inst[i];
        Solver S;
        S.init(n, ptrs, (int)inst.size(), A.nodeLimit);
        bool sat = S.solveFrom(0);
        if (!sat){ printf("UNSAT nodes=%lld aborted=%d\n", S.nodes, (int)S.aborted); return S.aborted ? 11 : 10; }
        printf("SAT nodes=%lld\n", S.nodes);
        print_cert_json(n, ptrs, (int)inst.size(), S);
        return 0;
    }

    if (A.mode == "rand"){
        Rng rng((u64)A.seed);
        for (long long c = 0; c < A.count; c++){
            int dig[MAXN];
            for (int k = 2; k <= A.n; k++){
                int pick = (int)rng.below(g_trees[k].size());
                if (A.nonstarOnly){
                    for (int tries = 0; tries < 64; tries++){
                        const Tree& t = g_trees[k][pick];
                        if (t.maxdeg < k-1) break;
                        pick = (int)rng.below(g_trees[k].size());
                    }
                }
                dig[k] = pick;
            }
            const Tree* inst[MAXT];
            for (int k = A.n; k >= 2; k--) inst[A.n-k] = &g_trees[k][dig[k]];
            Solver S;
            S.init(A.n, inst, A.n-1, A.nodeLimit);
            bool sat = S.solveFrom(0);
            printf("{\"n\": %d, \"seed\": %lld, \"count\": %lld, \"digits\": [", A.n, A.seed, c);
            for (int k = 2; k <= A.n; k++) printf("%s%d", k > 2 ? ", " : "", dig[k]);
            printf("], \"sat\": %s, \"nodes\": %lld", sat ? "true" : "false", S.nodes);
            if (sat){
                printf(", \"cert\": ");
                print_cert_json(A.n, inst, A.n-1, S);
            } else {
                printf("}\n");
            }
            fflush(stdout);
        }
        return 0;
    }

    // ---------------- enumerate
    long long total = total_seqs(A.n);
    const long long BLOCK = (A.n >= 11) ? (1LL<<20) : (1LL<<16);
    long long nblocks = (total + BLOCK - 1) / BLOCK;
    fprintf(stderr, "n=%d total=%lld blocks=%lld block=%lld\n", A.n, total, nblocks, BLOCK);

    struct BlockRes {
        u64 h1 = O1, h2 = O2;
        long long sat = 0, unsat = 0, timeout = 0, sumNodes = 0, maxNodes = 0, hardest = -1;
        double secs = 0;
    };
    vector<BlockRes> res(nblocks);
    const long long hardThreshold = 200000; // dump certificates above this node count
    vector<vector<string>> hardCerts(nblocks);
    const int nt = A.n - 1;

    double t0 = omp_get_wtime();
    #pragma omp parallel
    {
        Solver S;
        vector<const Tree*> inst(nt);
        vector<unsigned char> buf;
        #pragma omp for schedule(dynamic, 1)
        for (long long b = 0; b < nblocks; b++){
            double tb = omp_get_wtime();
            BlockRes& R = res[b];
            long long lo = b*BLOCK, hi = min(total, (b+1)*BLOCK);
            for (long long seq = lo; seq < hi; seq++){
                long long x = seq;
                for (int k = 2; k <= A.n; k++){
                    int d = (int)(x % g_trees[k].size()); x /= (long long)g_trees[k].size();
                    inst[A.n-k] = &g_trees[k][d];
                }
                S.init(A.n, inst.data(), nt, A.nodeLimit);
                bool sat = S.solveFrom(0);
                R.sumNodes += S.nodes;
                if (S.nodes > R.maxNodes){ R.maxNodes = S.nodes; R.hardest = seq; }
                buf.clear();
                for (int i = 0; i < 8; i++) buf.push_back((unsigned char)((u64)seq >> (8*i)));
                unsigned char status = sat ? 1 : (S.aborted ? 2 : 0);
                buf.push_back(status);
                if (sat){
                    for (int ti = 0; ti < nt; ti++)
                        for (int v = 0; v < inst[ti]->k; v++)
                            buf.push_back((unsigned char)S.sol[ti*A.n + v]);
                    R.sat++;
                } else if (S.aborted){
                    R.timeout++;
                } else {
                    R.unsat++;
                }
                R.h1 = fnv1a(R.h1, buf.data(), buf.size(), P1);
                R.h2 = fnv1a(R.h2, buf.data(), buf.size(), P2);
                if ((!sat) || S.nodes > hardThreshold){
                    char line[4096];
                    int off = snprintf(line, sizeof line, "{\"n\": %d, \"seq\": %lld, \"sat\": %s, \"aborted\": %s, \"nodes\": %lld}",
                                       A.n, seq, sat ? "true" : "false", S.aborted ? "true" : "false", S.nodes);
                    (void)off;
                    hardCerts[b].push_back(string(line));
                }
            }
            R.secs = omp_get_wtime() - tb;
        }
    }
    double t1 = omp_get_wtime();

    {
        FILE* f = fopen(A.blocksOut.c_str(), "wb");
        if (!f){ fprintf(stderr, "cannot write %s\n", A.blocksOut.c_str()); return 2; }
        for (auto& R : res){
            u64 v[2] = {R.h1, R.h2};
            fwrite(v, 8, 2, f);
        }
        fclose(f);
    }
    {
        FILE* f = fopen(A.statsOut.c_str(), "w");
        if (!f){ fprintf(stderr, "cannot write %s\n", A.statsOut.c_str()); return 2; }
        fprintf(f, "# block lo hi sat unsat timeout sumNodes maxNodes hardestSeq secs\n");
        for (long long b = 0; b < nblocks; b++){
            auto& R = res[b];
            fprintf(f, "%lld %lld %lld %lld %lld %lld %lld %lld %lld %.3f\n",
                    b, b*BLOCK, min(total, (b+1)*BLOCK), R.sat, R.unsat, R.timeout,
                    R.sumNodes, R.maxNodes, R.hardest, R.secs);
        }
        fclose(f);
    }
    if (!A.certsOut.empty()){
        FILE* f = fopen(A.certsOut.c_str(), "w");
        if (f){
            for (auto& v : hardCerts) for (auto& s : v) fprintf(f, "%s\n", s.c_str());
            fclose(f);
        }
    }
    long long sat = 0, unsat = 0, timeout = 0, sumNodes = 0, maxNodes = 0, hardest = -1;
    for (auto& R : res){
        sat += R.sat; unsat += R.unsat; timeout += R.timeout;
        sumNodes += R.sumNodes;
        if (R.maxNodes > maxNodes){ maxNodes = R.maxNodes; hardest = R.hardest; }
    }
    printf("n=%d total=%lld sat=%lld unsat=%lld timeout=%lld sumNodes=%lld maxNodes=%lld hardestSeq=%lld wall=%.1fs\n",
           A.n, total, sat, unsat, timeout, sumNodes, maxNodes, hardest, t1-t0);
    return unsat ? 1 : 0;
}
