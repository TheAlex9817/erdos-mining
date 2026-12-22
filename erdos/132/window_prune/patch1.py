# Build lensc4.c = lensc_base.c + NARROW (exact interval narrowing) + CIRC2
# (generalised two-circles counting) as compile-time options.
src = open("lensc_base.c").read()

HELPERS = r'''
/* ---------- exact interval narrowing (branch-and-prune propagation) ----------
   For a pair (t,s) whose squared-distance interval d2 meets exactly ONE class
   interval U[q], every solution in the box has d2 = u_q, hence u_q in d2:
   intersecting U[q] with d2 preserves all solutions.  Iterated to a fixpoint.
   The narrowed box is written back (it is a superset of every solution). */
static void compute_points(Ctx *cx, const Iv *U, Iv *px, Iv *py, int *ok) {
    *ok = 1;
    px[0] = iv(0, 0); py[0] = iv(0, 0);
    px[1] = iv(D, D); py[1] = iv(0, 0);
    for (int t = 0; t < cx->n; t++) {
        int i = cx->items[t].i, j = cx->items[t].j, s = cx->items[t].s;
        Iv x = ihalf(iadd(isub(U[i], U[j]), iv(D, D)));
        Iv h2 = isub(U[i], isq(x));
        if (h2.hi < 0) { *ok = 0; return; }
        if (h2.lo < 0) h2.lo = 0;
        Iv h = isq_rt(h2);
        px[2 + t] = x;
        py[2 + t] = (s > 0) ? h : iv(-h.hi, -h.lo);
    }
}
static int narrow_pass(Ctx *cx, Iv *box) {
    int nc = cx->nc;
    int V = 2 + cx->n;
    for (int round = 0; round < 64; round++) {
        Iv U[MAXNC];
        for (int t = 0; t < nc; t++) U[t] = box[t];
        Iv px[MAXV], py[MAXV];
        int ok;
        compute_points(cx, U, px, py, &ok);
        if (!ok) return 0;
        int changed = 0;
        for (int t = 0; t < V; t++)
            for (int s = t + 1; s < V; s++) {
                if (t == 0 && s == 1) continue;
                Iv d2 = dist2iv(px[t], py[t], px[s], py[s]);
                if (s >= 2) { if (d2.hi <= 0) return 0; if (d2.lo >= D) return 0; }
                int m = 0, last = -1;
                for (int q = 0; q < nc; q++)
                    if (d2.lo <= U[q].hi && U[q].lo <= d2.hi) { m++; last = q; }
                if (m == 0) return 0;
                if (m == 1) {
                    Iv nU = iv(U[last].lo > d2.lo ? U[last].lo : d2.lo,
                              U[last].hi < d2.hi ? U[last].hi : d2.hi);
                    if (U[last].lo != nU.lo || U[last].hi != nU.hi) {
                        box[last] = nU;
                        changed = 1;
                    }
                }
            }
        if (!changed) break;
    }
    return 1;
}

/* ---------- two circles meet at most twice (generalised) ----------
   For distinct points a,b and classes t1,t2, every point c with
   poss(a,c) <= {t1} and poss(b,c) <= {t2} satisfies |ca|^2 = u_t1,
   |cb|^2 = u_t2, i.e. lies on the intersection of two fixed circles: at
   most 2 distinct points.  Three such c's are a contradiction. */
static int two_circles(const Match *M, int V, int ncls, const int pidx[MAXV][MAXV]) {
    for (int a = 0; a < V; a++)
        for (int b = a + 1; b < V; b++) {
            int cnt[MAXNC + 1][MAXNC + 1];
            for (int x = 0; x <= ncls; x++)
                for (int y = 0; y <= ncls; y++) cnt[x][y] = 0;
            for (int c = 0; c < V; c++) {
                if (c == a || c == b) continue;
                int p1 = pidx[a][c], p2 = pidx[b][c];
                if (M->nposs[p1] != 1 || M->nposs[p2] != 1) continue;
                int t1 = M->poss[p1][0], t2 = M->poss[p2][0];
                if (++cnt[t1][t2] > 2) return 1;
            }
        }
    return 0;
}
'''

anchor1 = "/* returns 1 iff the box may contain a solution (all prunes are necessary) */"
assert src.count(anchor1) == 1
src = src.replace(anchor1, HELPERS + "\n" + anchor1)

# make prune take a mutable box and run the narrowing first
old = "static int prune(Ctx *cx, const Iv *box) {\n    int nc = cx->nc, n = cx->n;"
new = """static int prune(Ctx *cx, Iv *box) {
    int nc = cx->nc, n = cx->n;
#ifdef NARROW
    if (!narrow_pass(cx, box)) return 0;
#endif"""
assert src.count(old) == 1
src = src.replace(old, new)

anchor2 = "    if (two_class_clique(&M, V, ncls)) return 0;"
assert src.count(anchor2) == 1
src = src.replace(anchor2, anchor2 + "\n#ifdef CIRC2\n    if (two_circles(&M, V, ncls, pidx)) return 0;\n#endif")

open("lensc4.c", "w").write(src)
print("lensc4.c written")
