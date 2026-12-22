# Build lensc_opt.c from lensc_ref.c (= ../window_prune/lensc5.c).
# Every transformation preserves the exact arithmetic and the prune
# conditions; the only changes are how the same values are obtained.
src = open('lensc_ref.c').read()

def rep(old, new):
    global src
    assert src.count(old) == 1, (src.count(old), old[:60])
    src = src.replace(old, new)

def find_func(sig):
    i = src.index(sig)
    j = src.index('{', i)
    depth = 0
    k = j
    while True:
        c = src[k]
        if c == '{': depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0: return i, k + 1
        k += 1

def replace_func(sig, new):
    global src
    a, b = find_func(sig)
    src = src[:a] + new + src[b:]

rep('#include <omp.h>', '#include <omp.h>\n#include <math.h>')

rep('''static u128 isqrt128(u128 v) {
    if (v == 0) return 0;
    u128 x = ((u128)1) << ((bitlen128(v) + 1) / 2);
    while (1) {
        u128 y = (x + v / x) >> 1;
        if (y >= x) break;
        x = y;
    }
    return x;
}''', '''static u128 isqrt128(u128 v) {
    if (v == 0) return 0;
    /* The x87 sqrt has a 64-bit mantissa, so for v < 2^122 this estimate is
       within a couple of units of floor(sqrt(v)).  The two correction loops
       make the result exact for ANY starting estimate. */
    long double vd = (long double)(uint64_t)(v >> 64) * 18446744073709551616.0L
                   + (long double)(uint64_t)v;
    u128 x = (u128)(uint64_t)sqrtl(vd);
    while (x > 0 && x * x > v) x--;
    while ((x + 1) * (x + 1) <= v) x++;
    return x;
}''')

replace_func('static int narrow_pass(', '''static int narrow_pass(Ctx *cx, Iv *box, Iv *pxo, Iv *pyo, Iv *d2o, unsigned *pmo) {
    int nc = cx->nc;
    int V = 2 + cx->n;
    int nextra = (cx->extra_count >= 0) ? 1 : 0;
    for (int round = 0; round < 64; round++) {
        Iv Uall[MAXNC + 1];
        for (int t = 0; t < nc; t++) Uall[t] = box[t];
        if (nextra) Uall[nc] = iv(D, D);
        int ncls = nc + nextra;
        Iv px[MAXV], py[MAXV];
        int ok;
        compute_points(cx, box, px, py, &ok);
        if (!ok) return 0;
        int changed = 0;
        int p = 0;
        for (int t = 0; t < V; t++)
            for (int s = t + 1; s < V; s++) {
                if (t == 0 && s == 1) continue;
                Iv d2 = dist2iv(px[t], py[t], px[s], py[s]);
                if (s >= 2) {
                    if (d2.hi <= 0) return 0;
                    if (cx->forbid_unit && d2.lo >= D) return 0;
                }
                unsigned mask = 0;
                for (int q = 0; q < ncls; q++)
                    if (d2.lo <= Uall[q].hi && Uall[q].lo <= d2.hi) mask |= 1u << q;
                if (mask == 0) return 0;
                if ((mask & (mask - 1)) == 0) {
                    int last = __builtin_ctz(mask);
                    if (last < nc) {
                        Iv nU = iv(Uall[last].lo > d2.lo ? Uall[last].lo : d2.lo,
                                  Uall[last].hi < d2.hi ? Uall[last].hi : d2.hi);
                        if (Uall[last].lo != nU.lo || Uall[last].hi != nU.hi) {
                            box[last] = nU;
                            Uall[last] = nU;
                            changed = 1;
                        }
                    }
                }
                d2o[p] = d2;
                pmo[p] = mask;
                p++;
            }
        for (int t = 0; t < V; t++) { pxo[t] = px[t]; pyo[t] = py[t]; }
        if (!changed) return 1;
    }
    return 2;
}''')

rep('    int assign[MAXPAIRS];', '    int assign[MAXPAIRS];\n    u128 matchR[MAXNC + 1];')

replace_func('static int aug(', '''static inline int lowbit128(u128 x) {
    uint64_t lo = (uint64_t)x;
    return lo ? __builtin_ctzll(lo) : 64 + __builtin_ctzll((uint64_t)(x >> 64));
}
static int aug(Match *M, int sp, int *seen) {
    int p = M->six[sp];
    for (int a = 0; a < M->nposs[p]; a++) {
        int q = M->poss[p][a];
        if (seen[q]) continue;
        seen[q] = 1;
        if (M->cap_left[q] > 0) {
            M->cap_left[q]--;
            M->assign[sp] = q;
            M->matchR[q] |= ((u128)1 << sp);
            return 1;
        }
        u128 mm = M->matchR[q];
        while (mm) {
            int r = lowbit128(mm);
            mm &= mm - 1;
            if (aug(M, r, seen)) {
                M->matchR[q] &= ~((u128)1 << r);
                M->assign[sp] = q;
                M->matchR[q] |= ((u128)1 << sp);
                return 1;
            }
        }
    }
    return 0;
}''')

replace_func('static int matching(', '''static int matching(Match *M) {
    for (int q = 0; q <= M->ncls; q++) M->matchR[q] = 0;
    for (int sp = 0; sp < M->nsix; sp++) {
        int seen[MAXNC + 1] = {0};
        M->assign[sp] = -1;
        if (!aug(M, sp, seen)) return 0;
    }
    return 1;
}''')

replace_func('static int two_class_clique(', '''static int two_class_clique(const unsigned *pm, int V, int ncls) {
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
}''')

replace_func('static int pentagon(', '''static int pentagon(const Match *M, const unsigned *pm, int V, int ncls,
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
        if (!clique_rec(adj, cand, 5)) continue;
        g_pent_found++;
        if (cnt[t1] < 5 || cnt[t2] < 5) { g_pent_kill++; return 1; }
        if (!ratio_ok(U[t1], U[t2]) && !ratio_ok(U[t2], U[t1])) { g_pent_kill++; return 1; }
    }
    return 0;
}''')

replace_func('static int three_class_clique(', '''static int three_class_clique(const unsigned *pm, int V, int ncls) {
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
}''')

replace_func('static int prune(', '''/* returns 1 iff the box may contain a solution (all prunes are necessary) */
static int prune(Ctx *cx, Iv *box) {
    int nc = cx->nc, n = cx->n;
    int V = 2 + n;
    Iv px[MAXV], py[MAXV];
    Iv d2v[MAXPAIRS];
    unsigned pm[MAXPAIRS];
    int reuse = 0;
#ifdef NARROW
    {
        int nr = narrow_pass(cx, box, px, py, d2v, pm);
        if (!nr) return 0;
        reuse = (nr == 1);
    }
#endif
    Iv U[MAXNC];
    for (int t = 0; t < nc; t++) U[t] = box[t];
    Iv Uall[MAXNC + 1];
    int ncls = nc;
    for (int t = 0; t < nc; t++) Uall[t] = U[t];
    if (cx->extra_count >= 0) Uall[ncls++] = iv(D, D);

    if (!reuse) {
        px[0] = iv(0, 0); py[0] = iv(0, 0);
        px[1] = iv(D, D); py[1] = iv(0, 0);
        for (int t = 0; t < n; t++) {
            int i = cx->items[t].i, j = cx->items[t].j, s = cx->items[t].s;
            Iv x = ihalf(iadd(isub(U[i], U[j]), iv(D, D)));
            Iv h2 = isub(U[i], isq(x));
            if (h2.hi < 0) return 0;
            if (h2.lo < 0) h2.lo = 0;
            Iv h = isq_rt(h2);
            px[2 + t] = x;
            py[2 + t] = (s > 0) ? h : iv(-h.hi, -h.lo);
        }
    }
#ifdef CHECK_REUSE
    else {
        Iv qx[MAXV], qy[MAXV];
        qx[0] = iv(0, 0); qy[0] = iv(0, 0);
        qx[1] = iv(D, D); qy[1] = iv(0, 0);
        for (int t = 0; t < n; t++) {
            int i = cx->items[t].i, j = cx->items[t].j, s = cx->items[t].s;
            Iv x = ihalf(iadd(isub(U[i], U[j]), iv(D, D)));
            Iv h2 = isub(U[i], isq(x));
            if (h2.hi < 0) { fprintf(stderr, "REUSE POS H2\\n"); exit(3); }
            if (h2.lo < 0) h2.lo = 0;
            Iv h = isq_rt(h2);
            qx[2 + t] = x;
            qy[2 + t] = (s > 0) ? h : iv(-h.hi, -h.lo);
        }
        for (int t = 0; t < V; t++)
            if (qx[t].lo != px[t].lo || qx[t].hi != px[t].hi ||
                qy[t].lo != py[t].lo || qy[t].hi != py[t].hi) {
                fprintf(stderr, "REUSE POS MISMATCH t=%d\\n", t); exit(3);
            }
    }
#endif

    int nA[MAXNC] = {0}, nB[MAXNC] = {0};
    for (int t = 0; t < n; t++) { nA[cx->items[t].i]++; nB[cx->items[t].j]++; }
    int cnt[MAXNC + 1];
    for (int t = 0; t < nc; t++) {
        cnt[t] = cx->target[t] - nA[t] - nB[t];
        if (cnt[t] < 0) return 0;
    }
    if (cx->extra_count >= 0) cnt[ncls - 1] = cx->extra_count;
    int csum = 0;
    for (int t = 0; t < ncls; t++) csum += cnt[t];
    if (csum != n * (n - 1) / 2) return 0;
    for (int t = 0; t < nc; t++) {
        if (U[t].hi <= 0 || U[t].lo >= D) return 0;
        if (cx->forbid_unit && U[t].lo >= D) return 0;
    }

    /* Hopf-Pannwitz consequences for the largest class t* (valid in the unique
       diameter setting): a_t* >= 2, b_t* >= 2, c_t* <= L, a_t* + b_t* >= 3,
       where L = n = number of lens points.  A class t can be the largest only
       if U[t].hi >= U[s].lo for every s. */
    if (cx->forbid_unit && HP) {
        int any_ok = 0;
        for (int t = 0; t < nc && !any_ok; t++) {
            int could = 1;
            for (int s = 0; s < nc; s++)
                if (s != t && U[t].hi < U[s].lo) { could = 0; break; }
            if (!could) continue;
            if (nA[t] >= 2 && nB[t] >= 2 && cnt[t] <= n && nA[t] + nB[t] >= 3) any_ok = 1;
        }
        if (!any_ok) return 0;
    }

    static _Thread_local Match M;
    static _Thread_local i128 sqlo[MAXPAIRS + 1], sqhi[MAXPAIRS + 1];
    static _Thread_local int pidx[MAXV][MAXV];
    M.ncls = ncls; M.nsix = 0;
    pidx[0][1] = pidx[1][0] = MAXPAIRS;   /* AB: distance exactly 1 */
    sqlo[MAXPAIRS] = sqhi[MAXPAIRS] = isqrt_lo(iv(D, D));
    int np = 0;
    for (int t = 0; t < V; t++) {
        for (int s2 = t + 1; s2 < V; s2++) {
            if (t == 0 && s2 == 1) continue;
            Iv d2;
            unsigned msk;
            if (reuse) { d2 = d2v[np]; msk = pm[np]; }
            else {
                d2 = dist2iv(px[t], py[t], px[s2], py[s2]);
                msk = 0;
                for (int q = 0; q < ncls; q++)
                    if (d2.lo <= Uall[q].hi && Uall[q].lo <= d2.hi) msk |= 1u << q;
            }
#ifdef CHECK_REUSE
            if (reuse) {
                Iv d2b = dist2iv(px[t], py[t], px[s2], py[s2]);
                unsigned mb = 0;
                for (int q = 0; q < ncls; q++)
                    if (d2b.lo <= Uall[q].hi && Uall[q].lo <= d2b.hi) mb |= 1u << q;
                if (d2b.lo != d2.lo || d2b.hi != d2.hi || mb != msk) {
                    fprintf(stderr, "REUSE D2 MISMATCH np=%d\\n", np); exit(3);
                }
            }
#endif
            if (s2 >= 2) {
                if (d2.hi <= 0) return 0;
                if (cx->forbid_unit && d2.lo >= D) return 0;
            }
            if (msk == 0) return 0;
            int m = 0;
            for (unsigned z = msk; z; z &= z - 1) M.poss[np][m++] = __builtin_ctz(z);
            M.nposs[np] = m;
            pm[np] = msk;
            pidx[t][s2] = pidx[s2][t] = np;
            sqlo[np] = isqrt_lo(d2);
            sqhi[np] = isqrt_hi(d2);
            if (t >= 2) M.six[M.nsix++] = np;
            np++;
        }
    }
    for (int t = 0; t < ncls; t++) M.cap_left[t] = cnt[t];
    if (!matching(&M)) return 0;

    if (two_class_clique(pm, V, ncls)) return 0;
#ifdef PENT
    if (pentagon(&M, pm, V, ncls, pidx, cnt, U)) return 0;
#endif
#ifdef CLQ3
    if (three_class_clique(pm, V, ncls)) return 0;
#endif
#ifdef CIRC2
    if (two_circles(&M, V, ncls, pidx)) return 0;
#endif

    for (int q = 0; q < ncls; q++) {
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
                for (int c = 0; c < V; c++) if (adj[a][c] && adj[b][c]) common[ncom++] = c;
                if (ncom > 2) return 0;
                int cl[MAXV], ncl = 0;
                for (int c = 0; c < ncom; c++) if (common[c] > b) cl[ncl++] = common[c];
                for (int ii = 0; ii < ncl; ii++)
                    for (int jj = ii + 1; jj < ncl; jj++)
                        if (adj[cl[ii]][cl[jj]]) return 0;
            }
    }

    for (int a = 0; a < V; a++)
        for (int b = a + 1; b < V; b++)
            for (int c = b + 1; c < V; c++) {
                int iab = pidx[a][b], iac = pidx[a][c], ibc = pidx[b][c];
                if (sqlo[iab] > sqhi[iac] + sqhi[ibc] ||
                    sqlo[iac] > sqhi[iab] + sqhi[ibc] ||
                    sqlo[ibc] > sqhi[iab] + sqhi[iac]) return 0;
            }
    return 1;
}''')

src = src.replace('fdiv(', 'ifloordiv(').replace('cdiv(', 'iceildiv(')
open('lensc_opt.c', 'w').write(src)
print('wrote lensc_opt.c')
