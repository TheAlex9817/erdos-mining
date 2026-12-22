# Third pass (from lensc_muls.c = opt1 + 64x64 multiplies):
#  - 64-bit comparisons where every endpoint provably fits in int64
#  - no poss[] materialisation: matching and two_circles read the class mask
#  - per-node adjacency precomputed once per exact class mask, then OR-ed by
#    subset DP; the clique tests and the common-neighbour loop read it.
src = open('lensc_muls.c').read()

def rep(old, new):
    global src
    assert src.count(old) == 1, (src.count(old), old[:60])
    src = src.replace(old, new)

# A/B: 64-bit comparisons in the two mask loops.
rep('''                unsigned mask = 0;
                for (int q = 0; q < ncls; q++)
                    if (d2.lo <= Uall[q].hi && Uall[q].lo <= d2.hi) mask |= 1u << q;''',
'''                unsigned mask = 0;
                int64_t dl = (int64_t)d2.lo, dh = (int64_t)d2.hi;
                for (int q = 0; q < ncls; q++)
                    if (dl <= (int64_t)Uall[q].hi && (int64_t)Uall[q].lo <= dh) mask |= 1u << q;''')
rep('''                msk = 0;
                for (int q = 0; q < ncls; q++)
                    if (d2.lo <= Uall[q].hi && Uall[q].lo <= d2.hi) msk |= 1u << q;''',
'''                msk = 0;
                int64_t dl = (int64_t)d2.lo, dh = (int64_t)d2.hi;
                for (int q = 0; q < ncls; q++)
                    if (dl <= (int64_t)Uall[q].hi && (int64_t)Uall[q].lo <= dh) msk |= 1u << q;''')

# C: Match carries the class masks; no poss[] fill.
rep('    int ncls;\n} Match;', '    int ncls;\n    const unsigned *pm;\n} Match;')
rep('''            int m = 0;
            for (unsigned z = msk; z; z &= z - 1) M.poss[np][m++] = __builtin_ctz(z);
            M.nposs[np] = m;
            pm[np] = msk;''', '''            pm[np] = msk;''')
rep('''    for (int t = 0; t < ncls; t++) M.cap_left[t] = cnt[t];''',
    '''    M.pm = pm;
    for (int t = 0; t < ncls; t++) M.cap_left[t] = cnt[t];''')
rep('''    int p = M->six[sp];
    for (int a = 0; a < M->nposs[p]; a++) {
        int q = M->poss[p][a];
        if (seen[q]) continue;''',
'''    int p = M->six[sp];
    for (unsigned z = M->pm[p]; z; z &= z - 1) {
        int q = __builtin_ctz(z);
        if (seen[q]) continue;''')
rep('''                int p1 = pidx[a][c], p2 = pidx[b][c];
                if (M->nposs[p1] != 1 || M->nposs[p2] != 1) continue;
                int t1 = M->poss[p1][0], t2 = M->poss[p2][0];''',
'''                int p1 = pidx[a][c], p2 = pidx[b][c];
                unsigned m1 = M->pm[p1], m2 = M->pm[p2];
                if ((m1 & (m1 - 1)) || (m2 & (m2 - 1))) continue;
                int t1 = __builtin_ctz(m1), t2 = __builtin_ctz(m2);''')

# D: adjacency by exact mask + subset DP, used by the clique tests and the
#    common-neighbour loop.
rep('''    if (two_class_clique(pm, V, ncls)) return 0;''',
'''    static _Thread_local unsigned adjm[64][MAXV], adjS[64][MAXV];
    int nS = 1 << ncls;
    for (int m = 0; m < nS; m++)
        for (int v = 0; v < V; v++) adjm[m][v] = 0;
    for (int t = 0; t < V; t++)
        for (int s2 = t + 1; s2 < V; s2++) {
            if (t == 0 && s2 == 1) continue;
            int p = pidx[t][s2];
            adjm[pm[p]][t] |= 1u << s2;
            adjm[pm[p]][s2] |= 1u << t;
        }
    for (int m = 0; m < nS; m++) {
        if (__builtin_popcount((unsigned)m) > 3) continue;
        for (int v = 0; v < V; v++) adjS[m][v] = 0;
        for (unsigned sm = (unsigned)m; ; sm = (sm - 1) & (unsigned)m) {
            for (int v = 0; v < V; v++) adjS[m][v] |= adjm[sm][v];
            if (sm == 0) break;
        }
    }
    if (two_class_clique((const unsigned *)adjS, V, ncls)) return 0;''')
rep('    if (pentagon(&M, pm, V, ncls, pidx, cnt, U)) return 0;',
    '    if (pentagon(&M, (const unsigned *)adjS, V, ncls, pidx, cnt, U)) return 0;')
rep('    if (three_class_clique(pm, V, ncls)) return 0;',
    '    if (three_class_clique((const unsigned *)adjS, V, ncls)) return 0;')

# clique bodies: index adjS by the class subset
rep('''static int two_class_clique(const unsigned *pm, int V, int ncls) {
    for (int t1 = 0; t1 < ncls; t1++)
        for (int t2 = t1; t2 < ncls; t2++) {
            unsigned allowed = (1u << t1) | (1u << t2);
            unsigned adj[MAXV];
            for (int z = 0; z < V; z++) adj[z] = 0u;
            int p = 0;
            for (int a = 0; a < V; a++)
                for (int b = a + 1; b < V; b++) {
                    if (a == 0 && b == 1) continue;
                    if ((pm[p] & ~allowed) == 0) { adj[a] |= 1u << b; adj[b] |= 1u << a; }
                    p++;
                }
            unsigned all = (V >= 32) ? ~0u : ((1u << V) - 1u);
            if (clique_rec(adj, all, 6)) return 1;
        }
    return 0;
}''', '''static int two_class_clique(const unsigned *aS, int V, int ncls) {
    for (int t1 = 0; t1 < ncls; t1++)
        for (int t2 = t1; t2 < ncls; t2++) {
            const unsigned *adj = aS + (((1u << t1) | (1u << t2)) * MAXV);
            unsigned all = (V >= 32) ? ~0u : ((1u << V) - 1u);
            if (clique_rec(adj, all, 6)) return 1;
        }
    return 0;
}''')

rep('''static int pentagon(const Match *M, const unsigned *pm, int V, int ncls,
                    const int pidx[MAXV][MAXV], const int *cnt, const Iv *U) {
    for (int t1 = 0; t1 < ncls; t1++)
    for (int t2 = t1 + 1; t2 < ncls; t2++) {
        unsigned allowed = (1u << t1) | (1u << t2);
        unsigned adj[MAXV];
        for (int z = 0; z < V; z++) adj[z] = 0u;
        for (int a = 2; a < V; a++)
        for (int b = a + 1; b < V; b++) {
            int p = pidx[a][b];
            if ((pm[p] & ~allowed) == 0) { adj[a] |= 1u << b; adj[b] |= 1u << a; }
        }
        unsigned cand = 0u;
        for (int a = 2; a < V; a++) cand |= 1u << a;
        if (!clique_rec(adj, cand, 5)) continue;''',
'''static int pentagon(const Match *M, const unsigned *aS, int V, int ncls,
                    const int pidx[MAXV][MAXV], const int *cnt, const Iv *U) {
    for (int t1 = 0; t1 < ncls; t1++)
    for (int t2 = t1 + 1; t2 < ncls; t2++) {
        const unsigned *adj = aS + (((1u << t1) | (1u << t2)) * MAXV);
        unsigned cand = 0u;
        for (int a = 2; a < V; a++) cand |= 1u << a;
        if (!clique_rec(adj, cand, 5)) continue;''')

rep('''static int three_class_clique(const unsigned *pm, int V, int ncls) {
    for (int t1 = 0; t1 < ncls; t1++)
    for (int t2 = t1 + 1; t2 < ncls; t2++)
    for (int t3 = t2 + 1; t3 < ncls; t3++) {
        unsigned allowed = (1u << t1) | (1u << t2) | (1u << t3);
        unsigned adj[MAXV];
        for (int z = 0; z < V; z++) adj[z] = 0u;
        int p = 0;
        for (int a = 0; a < V; a++)
        for (int b = a + 1; b < V; b++) {
            if (a == 0 && b == 1) continue;
            if ((pm[p] & ~allowed) == 0) { adj[a] |= 1u << b; adj[b] |= 1u << a; }
            p++;
        }
        unsigned all = (V >= 32) ? ~0u : ((1u << V) - 1u);
        if (clique_rec(adj, all, 8)) return 1;
    }
    return 0;
}''', '''static int three_class_clique(const unsigned *aS, int V, int ncls) {
    for (int t1 = 0; t1 < ncls; t1++)
    for (int t2 = t1 + 1; t2 < ncls; t2++)
    for (int t3 = t2 + 1; t3 < ncls; t3++) {
        const unsigned *adj = aS + (((1u << t1) | (1u << t2) | (1u << t3)) * MAXV);
        unsigned all = (V >= 32) ? ~0u : ((1u << V) - 1u);
        if (clique_rec(adj, all, 8)) return 1;
    }
    return 0;
}''')

# common-neighbour loop reads the precomputed adjacency of one class
rep('''    for (int q = 0; q < ncls; q++) {
        static _Thread_local int adj[MAXV][MAXV];
        memset(adj, 0, sizeof adj);
        int p = 0;
        for (int t = 0; t < V; t++)
            for (int s2 = t + 1; s2 < V; s2++) {
                if (t == 0 && s2 == 1) continue;
                if (pm[p] == (1u << q)) adj[t][s2] = adj[s2][t] = 1;
                p++;
            }
        for (int a = 0; a < V; a++)
            for (int b = a + 1; b < V; b++) {
                if (!adj[a][b]) continue;
                int common[MAXV], ncom = 0;
                for (int c = 0; c < V; c++) if (adj[a][c] && adj[b][c]) common[ncom++] = c;''',
'''    for (int q = 0; q < ncls; q++) {
        const unsigned *adj = adjS[1u << q];
        for (int a = 0; a < V; a++)
            for (int b = a + 1; b < V; b++) {
                if (!((adj[a] >> b) & 1u)) continue;
                int common[MAXV], ncom = 0;
                for (int c = 0; c < V; c++) if ((adj[a] >> c) & 1u && (adj[b] >> c) & 1u) common[ncom++] = c;''')
rep('''                for (int ii = 0; ii < ncl; ii++)
                    for (int jj = ii + 1; jj < ncl; jj++)
                        if (adj[cl[ii]][cl[jj]]) return 0;''',
'''                for (int ii = 0; ii < ncl; ii++)
                    for (int jj = ii + 1; jj < ncl; jj++)
                        if ((adj[cl[ii]] >> cl[jj]) & 1u) return 0;''')

rep('static int clique_rec(unsigned *adj, unsigned cand, int need) {',
    'static int clique_rec(const unsigned *adj, unsigned cand, int need) {')

open('lensc_opt3.c', 'w').write(src)
print('wrote lensc_opt3.c')
