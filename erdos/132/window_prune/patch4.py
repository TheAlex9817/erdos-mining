# Fix narrow_pass: handle the optional extra class [D,D] and forbid_unit=0.
src = open("lensc4.c").read()
i0 = src.index("static int narrow_pass(Ctx *cx, Iv *box) {")
i1 = src.index("/* ---------- two circles")
new = r'''static int narrow_pass(Ctx *cx, Iv *box) {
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
        for (int t = 0; t < V; t++)
            for (int s = t + 1; s < V; s++) {
                if (t == 0 && s == 1) continue;
                Iv d2 = dist2iv(px[t], py[t], px[s], py[s]);
                if (s >= 2) {
                    if (d2.hi <= 0) return 0;
                    if (cx->forbid_unit && d2.lo >= D) return 0;
                }
                int m = 0, last = -1;
                for (int q = 0; q < ncls; q++)
                    if (d2.lo <= Uall[q].hi && Uall[q].lo <= d2.hi) { m++; last = q; }
                if (m == 0) return 0;
                if (m == 1 && last < nc) {
                    Iv nU = iv(Uall[last].lo > d2.lo ? Uall[last].lo : d2.lo,
                              Uall[last].hi < d2.hi ? Uall[last].hi : d2.hi);
                    if (Uall[last].lo != nU.lo || Uall[last].hi != nU.hi) {
                        box[last] = nU;
                        Uall[last] = nU;
                        changed = 1;
                    }
                }
            }
        if (!changed) break;
    }
    return 1;
}

'''
src = src[:i0] + new + src[i1:]
open("lensc4.c", "w").write(src)
print("narrow_pass fixed")
