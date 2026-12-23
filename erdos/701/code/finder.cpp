// Exhaustive verification of Chvatal's conjecture (Erdos #701) for ground sets
// of size n <= 6, with per-isomorphism-class certificates.
//
// Build:  g++ -O2 -march=native -fopenmp -o finder finder.cpp
// Run:    ./finder 6 > certs_n6.txt
//
// Conventions
// -----------
// Ground set [n] = {0,...,n-1}.  Subsets are bitmasks 0..2^n-1.  A family is a
// 2^n-bit mask F (bit A set  <=>  A in F).  "Intersecting" is Mathlib's
// Set.Intersecting: every pair a,b in F' (a = b allowed) is non-disjoint,
// hence no member of F' is empty.
//
// For every down-set F (family closed under subsets) we compute exactly
//   m(F)   = max |F'| over intersecting F' subset of F,
//   s(F)   = max_x |{A in F : x in A}|,
// and certify m(F) <= s(F) by:
//   * a witness intersecting family of size m(F)   (proves m >= value),
//   * a partition of F into m(F) pairwise-disjoint groups (each group is a
//     set of pairwise disjoint members, so an intersecting family meets it at
//     most once; proves m <= number of groups).
// If the intersection graph cannot be coloured with m(F) colours the
// partition field is "-" and the value relies on the exact branch-and-bound
// plus the separate independent checkers.
//
// Every down-set on [n] is enumerated (standard Dedekind recursion), grouped
// by S_n orbit; the "count" field is the number of labelled down-sets in the
// orbit.  Sum of counts must equal the Dedekind number.

#include <cstdio>
#include <cstdint>
#include <cstring>
#include <cstdlib>
#include <vector>
#include <algorithm>
#include <numeric>
#include <string>
#include <omp.h>

using u64 = uint64_t;

static int n, N;           // N = 2^n
static u64 submasks_of[64]; // bitmask of all subsets of S, as a 2^n-bit mask
static std::vector<u64> allF;

// ---- enumeration of all down-sets -----------------------------------------
static void gen(int S, u64 in, u64 out) {
    if (S == N) { allF.push_back(in); return; }
    if (out & submasks_of[S]) {
        gen(S + 1, in, out | (1ULL << S));
    } else {
        gen(S + 1, in | (1ULL << S), out);
        gen(S + 1, in, out | (1ULL << S));
    }
}

// ---- permutations ----------------------------------------------------------
static int nperm;
static int permImg[720][64];  // permImg[p][S] = image of subset S under perm p

static void buildPerms() {
    std::vector<int> p(n);
    std::iota(p.begin(), p.end(), 0);
    nperm = 0;
    do {
        for (int S = 0; S < N; S++) {
            int t = 0;
            for (int i = 0; i < n; i++)
                if (S >> i & 1) t |= 1 << p[i];
            permImg[nperm][S] = t;
        }
        nperm++;
    } while (std::next_permutation(p.begin(), p.end()));
}

static inline u64 imageMask(u64 F, int p) {
    u64 r = 0;
    while (F) {
        int A = __builtin_ctzll(F);
        F &= F - 1;
        r |= 1ULL << permImg[p][A];
    }
    return r;
}

// ---- exact maximum clique (MCS: branch and bound with greedy colour bound) -
struct Clique {
    int k;
    u64 adj[64];
    int best;
    std::vector<int> cur, bestClique;

    void expand(u64 P, int size) {
        if (!P) {
            if (size > best) { best = size; bestClique = cur; }
            return;
        }
        int order[64], bound[64], cnt = 0;
        {
            u64 Q = P;
            int colour = 0;
            while (Q) {
                colour++;
                u64 R = Q, cls = 0;
                while (R) {
                    int v = __builtin_ctzll(R);
                    R &= ~(1ULL << v);
                    R &= ~adj[v];
                    order[cnt] = v; bound[cnt] = colour; cnt++;
                    cls |= 1ULL << v;
                }
                Q &= ~cls;
            }
        }
        for (int i = cnt - 1; i >= 0; i--) {
            if (size + bound[i] <= best) return;
            int v = order[i];
            cur.push_back(v);
            expand(P & adj[v], size + 1);
            cur.pop_back();
            P &= ~(1ULL << v);
        }
    }

    int solve(const std::vector<int>& members) {
        k = (int)members.size();
        for (int i = 0; i < k; i++) {
            adj[i] = 0;
            for (int j = 0; j < k; j++)
                if (i != j && (members[i] & members[j])) adj[i] |= 1ULL << j;
        }
        best = 0;
        cur.clear(); bestClique.clear();
        u64 P = k == 64 ? ~0ULL : ((1ULL << k) - 1);
        expand(P, 0);
        return best;
    }
};

// ---- exact m-colouring of the intersection graph --------------------------
// Backtracking DSATUR with colour symmetry breaking and a node budget.
// Success with k = m(F) colours yields the partition certificate
// (each colour class is a set of pairwise disjoint members of F).
struct Colouring {
    int k, ncol;
    u64 adj[64];
    int col[64];
    long long budget;

    bool rec(int done) {
        if (done == k) return true;
        if (--budget < 0) return false;
        int v = -1, bestSat = -1, bestDeg = -1;
        for (int i = 0; i < k; i++) if (col[i] < 0) {
            u64 nb = 0;
            for (int j = 0; j < k; j++) if (col[j] >= 0 && (adj[i] >> j & 1)) nb |= 1ULL << col[j];
            int sat = __builtin_popcountll(nb);
            int d = __builtin_popcountll(adj[i]);
            if (sat > bestSat || (sat == bestSat && d > bestDeg)) { v = i; bestSat = sat; bestDeg = d; }
        }
        u64 forbidden = 0;
        int used = 0;
        for (int j = 0; j < k; j++) if (col[j] >= 0) {
            used = std::max(used, col[j] + 1);
            if (adj[v] >> j & 1) forbidden |= 1ULL << col[j];
        }
        // symmetry breaking: colours 0..used are the only ones to try (plus first new one)
        int maxc = std::min(ncol - 1, used);
        for (int c = 0; c <= maxc; c++) {
            if (forbidden >> c & 1) continue;
            col[v] = c;
            if (rec(done + 1)) return true;
            col[v] = -1;
        }
        return false;
    }

    bool solve(int colours) {
        ncol = colours;
        budget = 20000000;
        for (int i = 0; i < k; i++) col[i] = -1;
        if (k == 0) return true;
        if (colours <= 0) return false;
        return rec(0);
    }
};

// ---- main ------------------------------------------------------------------
int main(int argc, char** argv) {
    n = argc > 1 ? atoi(argv[1]) : 6;
    N = 1 << n;
    for (int S = 0; S < N; S++) {
        u64 m = 0, sub = S;
        while (true) { m |= 1ULL << sub; if (sub == 0) break; sub = (sub - 1) & S; }
        submasks_of[S] = m;
    }
    buildPerms();

    gen(0, 0, 0);
    fprintf(stderr, "n=%d labelled downsets=%zu (Dedekind)\n", n, allF.size());

    std::vector<u64> canon(allF.size());
    #pragma omp parallel for schedule(dynamic, 1024)
    for (size_t i = 0; i < allF.size(); i++) {
        u64 best = ~0ULL;
        for (int p = 0; p < nperm; p++) best = std::min(best, imageMask(allF[i], p));
        canon[i] = best;
    }
    std::sort(canon.begin(), canon.end());
    struct Cls { u64 mask; u64 count; };
    std::vector<Cls> classes;
    for (size_t i = 0; i < canon.size();) {
        size_t j = i;
        while (j < canon.size() && canon[j] == canon[i]) j++;
        classes.push_back({canon[i], (u64)(j - i)});
        i = j;
    }
    fprintf(stderr, "isomorphism classes=%zu\n", classes.size());
    u64 tot = 0; for (auto& c : classes) tot += c.count;
    fprintf(stderr, "sum of orbit counts=%llu\n", (unsigned long long)tot);

    std::vector<std::string> lines(classes.size());
    #pragma omp parallel for schedule(dynamic, 1)
    for (size_t idx = 0; idx < classes.size(); idx++) {
        u64 F = classes[idx].mask;
        std::vector<int> members, nz;   // nz: nonempty members (0 can never be
        for (int A = 0; A < N; A++) if (F >> A & 1) {  // in an intersecting family)
            members.push_back(A);
            if (A) nz.push_back(A);
        }

        Clique cq;
        int m = cq.solve(nz);

        int maxstar = -1, xstar = -1;
        for (int x = 0; x < n; x++) {
            int s = 0;
            for (int A : members) if (A >> x & 1) s++;
            if (s > maxstar) { maxstar = s; xstar = x; }
        }

        Colouring col;
        col.k = (int)nz.size();
        for (int i = 0; i < col.k; i++) {
            col.adj[i] = 0;
            for (int j = 0; j < col.k; j++)
                if (i != j && (nz[i] & nz[j])) col.adj[i] |= 1ULL << j;
        }
        bool coloured = col.solve(m);

        std::string part = "-";
        if (coloured && m > 0) {
            part.clear();
            for (int c = 0; c < m; c++) {
                if (c) part += ';';
                bool first = true;
                for (int i = 0; i < col.k; i++) if (col.col[i] == c) {
                    if (!first) part += ',';
                    part += std::to_string(nz[i]);
                    first = false;
                }
            }
        }

        std::string wit = "-";
        if (!cq.bestClique.empty()) {
            wit.clear();
            for (size_t i = 0; i < cq.bestClique.size(); i++) {
                if (i) wit += ',';
                wit += std::to_string(nz[cq.bestClique[i]]);
            }
        }

        char buf[4096];
        snprintf(buf, sizeof buf, "%d %llx %d %d %d %d %s %s %llu", n,
                 (unsigned long long)F, (int)members.size(), m, maxstar, xstar,
                 wit.c_str(), part.c_str(), (unsigned long long)classes[idx].count);
        lines[idx] = buf;
        if (m > maxstar)
            fprintf(stderr, "VIOLATION at mask %llx m=%d star=%d\n",
                    (unsigned long long)F, m, maxstar);
    }
    for (auto& l : lines) printf("%s\n", l.c_str());
    return 0;
}
