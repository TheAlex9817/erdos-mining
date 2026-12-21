#!/usr/bin/env python3
"""Erdos #132, n = 9: exact enumeration of metric colourings of K9.

A colouring assigns one of the 4 distance labels 0 < 1 < 2 < 3 to each of the
36 pairs of K9; the multiplicity profile fixes how many pairs carry each
label.  Label 3 is the DIAMETER class (the largest distance).

Triangle-inequality cone, exact and linear in the RATIO variables
r_t = d_{t+1} / d_1 (t = 0..3, r_0 = 1, 1 < r_1 < r_2 < r_3):
a triangle with side labels (a,b,c) needs each side <= sum of the others;
the non-trivial cases are
    [0,0,t]  : r_t <= 2          [0,s,t] (s<t) : r_t <= 1 + r_s
    [s,s,t]  : r_t <= 2 r_s      [s,t,t]       : trivial.
Feasibility of a set of linear constraints is decided exactly by
Fourier-Motzkin elimination over Q with strictness flags.

The search adds vertices one at a time (vertex v brings the v edges
(0,v),...,(v-1,v)) and checks each triangle as soon as its last edge is
placed.  Isomorphic partial colourings are removed by the exact
individualisation/refinement canonical form.
"""
from fractions import Fraction
from math import comb
import sys
import time

N = 9
EDGES = [(j, i) for i in range(1, N) for j in range(i)]
EIDX = {e: t for t, e in enumerate(EDGES)}


# ---------------------------------------------------------------- cone ----
def triangle_constraints(a, b, c):
    """Linear constraints (coeffs, strict) meaning sum_i coeffs[i] * r_i >= 0
    (r_0 = 1), for a triangle with side labels a, b, c."""
    s = sorted((a, b, c))
    if s[0] == s[2] or s[1] == s[2]:
        return []                      # [t,t,t] or [t,u,u]: trivial
    f = [0, 0, 0, 0]
    if s[0] == s[1]:                    # [t,t,u]: 2 r_t - r_u >= 0
        f[s[0]] += 2
        f[s[2]] -= 1
    else:                              # [a<b<c]: r_c <= r_a + r_b
        for v in (s[0], s[1]):
            f[v] += 1                  # v = 0 is the constant 1
        f[s[2]] -= 1
    return [(tuple(f), False)]


def _interval_feasible(lowers, uppers):
    """lowers/uppers: (value, strict): v >= b or v > b; v <= b or v < b."""
    if lowers:
        lo = max(b for b, _ in lowers)
        lo_strict = any(st for b, st in lowers if b == lo)
    else:
        lo, lo_strict = None, False
    if uppers:
        hi = min(b for b, _ in uppers)
        hi_strict = any(st for b, st in uppers if b == hi)
    else:
        hi, hi_strict = None, False
    if lo is None or hi is None:
        return True
    if lo < hi:
        return True
    if lo > hi:
        return False
    return not (lo_strict or hi_strict)


def fm_feasible(cons, nvars=3):
    """Exact feasibility of the linear system cons plus the strict order
    1 < r_1 < ... < r_nvars.  Fourier-Motzkin elimination over Q."""
    cons = list(cons)
    for t in range(1, nvars + 1):
        f = [0] * (nvars + 1)
        f[t] += 1
        f[t - 1] -= 1                   # r_t - r_{t-1} >= 0 (r_0 = 1)
        cons.append((tuple(f), True))
    for var in range(nvars, 0, -1):
        proj, lo, up = [], [], []
        for f, st in cons:
            cf = f[var]
            if cf == 0:
                proj.append((f, st))
            elif cf > 0:
                lo.append((f, st))
            else:
                up.append((f, st))
        for fl, sl in lo:
            cl = fl[var]
            for fu, su in up:
                cu = fu[var]
                g = tuple(cl * fu[i] - cu * fl[i] for i in range(nvars + 1))
                proj.append((g, sl or su))
        cons = proj
        for f, st in cons:
            if all(c == 0 for c in f[1:]):
                if f[0] < 0 or (f[0] == 0 and st):
                    return False
    return True


# ------------------------------------------------------- class pruning ----
def class_feasible(placed, remaining, n=N):
    """A class with placed + remaining <= n is certainly rare; at most one
    rare class may exist, and then every other class must still be able to
    reach n + 1."""
    stuck = [m for m in placed if m > 0 and m + remaining <= n]
    if len(stuck) > 1:
        return False
    if len(stuck) == 1:
        need = sum(max(0, n + 1 - m) for m in placed
                   if m > 0 and m + remaining > n)
        return need <= remaining
    return True


# ------------------------------- refinement-based canonical form --------
def canonical_form(colour, m):
    """Canonical edge-label tuple of a coloured complete graph on m vertices
    (individualisation + refinement; lexicographic minimum over orderings)."""
    if m == 0:
        return ()

    def refine(cells):
        while True:
            new = []
            changed = False
            for cell in cells:
                buckets = {}
                for v in cell:
                    sig = []
                    for c2 in cells:
                        cnt = {}
                        for u in c2:
                            if u != v:
                                lab = colour[(min(u, v), max(u, v))]
                                cnt[lab] = cnt.get(lab, 0) + 1
                        sig.append(tuple(sorted(cnt.items())))
                    buckets.setdefault(tuple(sig), []).append(v)
                if len(buckets) > 1:
                    changed = True
                    for s in sorted(buckets):
                        new.append(tuple(sorted(buckets[s])))
                else:
                    new.append(tuple(cell))
            cells = new
            if not changed:
                return cells

    best = [None]

    def search(cells):
        cells = refine(cells)
        if all(len(c) == 1 for c in cells):
            order = [c[0] for c in cells]
            key = tuple(colour[(min(order[i], order[j]), max(order[i], order[j]))]
                        for j in range(m) for i in range(j))
            if best[0] is None or key < best[0]:
                best[0] = key
            return
        idx = next(i for i, c in enumerate(cells) if len(c) > 1)
        cell = cells[idx]
        for v in cell:
            rest = tuple(u for u in cell if u != v)
            search(cells[:idx] + [(v,)] + ([rest] if rest else []) + cells[idx + 1:])

    search([tuple(range(m))])
    return best[0]


# ------------------------------------------------------------ search ------
def search_orbit(profile, extra_prune=None, collect=False, cap=None,
                 use_class=True, use_cone=True, verbose=False):
    """Enumerate colourings of K9 up to isomorphism with the given profile.

    Returns dict(nodes, leaves, stopped, survivors, levels, time).
    """
    k = len(profile)
    remaining = list(profile)
    placed = [0] * k
    colour = {}
    cons = []
    seen = [set() for _ in range(N + 1)]
    state = {"nodes": 0, "leaves": 0, "stopped": False, "survivors": [],
             "levels": [0] * (N + 1)}
    t0 = time.time()

    def rec(v):
        if state["stopped"]:
            return
        key = canonical_form(colour, v)
        if key in seen[v]:
            return
        seen[v].add(key)
        state["nodes"] += 1
        state["levels"][v] += 1
        if cap is not None and state["nodes"] > cap:
            state["stopped"] = True
            return
        if verbose and v >= 6 and state["levels"][v] % 1000 == 0:
            print(f"    v={v} nodes={state['nodes']} {time.time()-t0:.1f}s",
                  flush=True)
        if v == N:
            state["leaves"] += 1
            if collect:
                state["survivors"].append(key)
            return
        rem_after = comb(N, 2) - comb(v + 1, 2)

        def place(j):
            if state["stopped"]:
                return
            if j == v:
                if (not use_class) or class_feasible(placed, rem_after):
                    if extra_prune is None or not extra_prune(colour, v):
                        rec(v + 1)
                return
            e = (j, v)
            for lab in range(k):
                if remaining[lab] == 0:
                    continue
                remaining[lab] -= 1
                placed[lab] += 1
                colour[e] = lab
                added = []
                if use_cone:
                    for a in range(j):
                        e1, e2 = (a, j), (a, v)
                        if e1 in colour and e2 in colour:
                            added.extend(triangle_constraints(
                                colour[e1], colour[e2], lab))
                cons.extend(added)
                if fm_feasible(cons):
                    place(j + 1)
                if added:
                    del cons[-len(added):]
                del colour[e]
                placed[lab] -= 1
                remaining[lab] += 1

        place(0)

    rec(0)
    state["time"] = time.time() - t0
    return state


def fmt(profile, st):
    return (f"profile={profile!s:18s} nodes={st['nodes']:>9d} "
            f"leaves={st['leaves']:>9d} levels={st['levels']} "
            f"{'TRUNC' if st['stopped'] else ''} {st['time']:.1f}s")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    cap = None
    for a in sys.argv[1:]:
        if a.startswith("--cap="):
            cap = int(a.split("=")[1])
    verbose = "--verbose" in sys.argv
    for arg in args:
        p = tuple(int(t) for t in arg.split(","))
        st = search_orbit(p, cap=cap, verbose=verbose)
        print(fmt(p, st), flush=True)
