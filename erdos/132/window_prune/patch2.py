# Build lensc5.c = lensc4.c + PENT (pentagon rigidity) + CLQ3 (g(3)=7 clique)
src = open("lensc4.c").read()

HELPERS = r'''
/* ---------- pentagon rigidity ----------
   The only planar 5-point set with at most 2 distinct distances is the
   regular pentagon (Theorem C of ../structural, checked exactly in
   ../structural/scripts/two_distance.py): 5 sides at s and 5 diagonals at
   phi^2 s, phi^2 = (3+sqrt5)/2.  Hence if 5 lens points have every mutual
   distance forced into one {t1,t2}, either the class counts are < 5 or the
   two class values are not in ratio phi^2: impossible. */
static int ratio_ok(Iv small, Iv big) {
    /* 2.618 < phi^2 < 2.619 (exact rational brackets: (2*2618/1000-3)^2 < 5
       and (2*2619/1000-3)^2 > 5).  Need big cap [2.618 slo, 2.619 shi] != 0. */
    i128 lo = fdiv(small.lo * 2618, 1000);
    i128 hi = cdiv(small.hi * 2619, 1000);
    return big.lo <= hi && lo <= big.hi;
}
#ifdef PENT
static long g_pent_found, g_pent_kill;
static int pentagon(const Match *M, int V, int ncls, const int pidx[MAXV][MAXV],
                    const int *cnt, const Iv *U) {
    for (int t1 = 0; t1 < ncls; t1++)
    for (int t2 = t1 + 1; t2 < ncls; t2++) {
        unsigned adj[MAXV];
        for (int z = 0; z < V; z++) adj[z] = 0u;
        for (int a = 2; a < V; a++)
        for (int b = a + 1; b < V; b++) {
            int p = pidx[a][b], ok = 1;
            for (int z = 0; z < M->nposs[p]; z++) {
                int q = M->poss[p][z];
                if (q != t1 && q != t2) { ok = 0; break; }
            }
            if (ok) { adj[a] |= 1u << b; adj[b] |= 1u << a; }
        }
        unsigned cand = 0u;
        for (int a = 2; a < V; a++) cand |= 1u << a;
        if (!clique_rec(adj, cand, 5)) continue;
        g_pent_found++;
        if (cnt[t1] < 5 || cnt[t2] < 5) { g_pent_kill++; return 1; }
        if (!ratio_ok(U[t1], U[t2]) && !ratio_ok(U[t2], U[t1])) { g_pent_kill++; return 1; }
    }
    return 0;
}
#endif

#ifdef CLQ3
/* g(3) = 7 [LITERATURE: Erdos-Fishburn; used by ../n8 and ../n9]: 8 points
   with every mutual distance in a fixed triple of classes is impossible. */
static int three_class_clique(const Match *M, int V, int ncls) {
    for (int t1 = 0; t1 < ncls; t1++)
    for (int t2 = t1 + 1; t2 < ncls; t2++)
    for (int t3 = t2 + 1; t3 < ncls; t3++) {
        unsigned adj[MAXV];
        for (int z = 0; z < V; z++) adj[z] = 0u;
        int p = 0;
        for (int a = 0; a < V; a++)
        for (int b = a + 1; b < V; b++) {
            if (a == 0 && b == 1) continue;
            int ok = 1;
            for (int z = 0; z < M->nposs[p]; z++) {
                int q = M->poss[p][z];
                if (q != t1 && q != t2 && q != t3) { ok = 0; break; }
            }
            if (ok) { adj[a] |= 1u << b; adj[b] |= 1u << a; }
            p++;
        }
        unsigned all = (V >= 32) ? ~0u : ((1u << V) - 1u);
        if (clique_rec(adj, all, 8)) return 1;
    }
    return 0;
}
#endif
'''

anchor1 = "/* returns 1 iff the box may contain a solution (all prunes are necessary) */"
assert src.count(anchor1) == 1
src = src.replace(anchor1, HELPERS + "\n" + anchor1)

anchor2 = "    if (two_class_clique(&M, V, ncls)) return 0;"
assert src.count(anchor2) == 1
add = anchor2
add += "\n#ifdef PENT\n    if (pentagon(&M, V, ncls, pidx, cnt, U)) return 0;\n#endif"
add += "\n#ifdef CLQ3\n    if (three_class_clique(&M, V, ncls)) return 0;\n#endif"
src = src.replace(anchor2, add)


old = '    printf("SUMMARY cases=%ld nodes=%ld capped=%ld survivor_cases=%ld threads=%d "'
assert src.count(old) == 1
src = src.replace(old, '#ifdef PENT\n    fprintf(stderr, "PENT found=%ld kill=%ld\\n", g_pent_found, g_pent_kill);\n#endif\n' + old)

open("lensc5.c", "w").write(src)
print("lensc5.c written")
