#!/usr/bin/env python3
"""Build lensc3.c = lensc2.c (C port + CAP reporting) plus the two-distance
clique prune proved by twodist.py.  The patch is textual and checked."""
src = open("lensc2.c").read()

HELPERS = r'''
/* ---------- two-distance clique prune (see ../window_close/twodist.py) ----------
   LEMMA (proved exactly by twodist.py): a planar set of >= 6 distinct points
   has at least 3 distinct pairwise distances.  Hence if >= 6 of our 10 points
   have every pairwise squared distance forced into one fixed pair {t1,t2} of
   classes, the box is infeasible.  Sound for every box: in a valid
   configuration every pair's true squared distance is a class value, so it
   lies in its poss set, and the 6 points are distinct. */
static int clique_rec(unsigned *adj, unsigned cand, int need) {
    if (need <= 0) return 1;
    while (cand) {
        int v = __builtin_ctz(cand);
        cand &= cand - 1u;
        if (__builtin_popcount(cand & adj[v]) < need - 1) continue;
        if (clique_rec(adj, cand & adj[v], need - 1)) return 1;
    }
    return 0;
}
static int two_class_clique(const Match *M, int V, int ncls) {
    for (int t1 = 0; t1 < ncls; t1++)
        for (int t2 = t1; t2 < ncls; t2++) {
            unsigned adj[MAXV];
            for (int z = 0; z < V; z++) adj[z] = 0u;
            int p = 0;
            for (int a = 0; a < V; a++)
                for (int b = a + 1; b < V; b++) {
                    if (a == 0 && b == 1) continue;   /* AB consumes no poss index */
                    int ok = 1;
                    for (int z = 0; z < M->nposs[p]; z++) {
                        int q = M->poss[p][z];
                        if (q != t1 && q != t2) { ok = 0; break; }
                    }
                    if (ok) { adj[a] |= 1u << b; adj[b] |= 1u << a; }
                    p++;
                }
            unsigned all = (V >= 32) ? ~0u : ((1u << V) - 1u);
            if (clique_rec(adj, all, 6)) return 1;
        }
    return 0;
}
'''

anchor1 = "/* returns 1 iff the box may contain a solution (all prunes are necessary) */"
assert src.count(anchor1) == 1
src = src.replace(anchor1, HELPERS + "\n" + anchor1)

anchor2 = "    if (!matching(&M)) return 0;"
assert src.count(anchor2) == 1
src = src.replace(anchor2, anchor2 + "\n\n    if (two_class_clique(&M, V, ncls)) return 0;")

open("lensc3.c", "w").write(src)
print("lensc3.c written,", len(src), "bytes")
