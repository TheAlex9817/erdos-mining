#!/usr/bin/env python3
"""Erdos #132, n = 7: exact enumeration of metric colourings of K7.

A colouring assigns one of k distance labels to each of the 21 pairs of K7;
the multiplicity profile (m_1,...,m_k) fixes how many pairs carry each label.
The labels stand for unknown distances 0 < d_1 < ... < d_k.

Triangle-inequality cone (exact, rational):  with x = d_2/d_1 (and
y = d_3/d_1 when k = 3) a triangle with side labels (a,b,c) is metrically
admissible only if each side is <= the sum of the other two; for labels in
{d_1<d_2<d_3} the non-trivial conditions are

    (d1,d1,d2): x <= 2        (d1,d1,d3): y <= 2
    (d1,d2,d3): y <= 1 + x    (d2,d2,d3): y <= 2 x

(all other 6 label multisets satisfy the inequality identically).
The open cone  x > 1  (and y > x for k = 3) is kept strict: any realisable
set has strictly ordered distinct distances.

Cone feasibility is decided exactly by Fourier-Motzkin elimination over Q
with strictness flags.  The search adds vertices one at a time (vertex v
brings the v edges (0,v),...,(v-1,v)) and checks each triangle as soon as
its last edge is placed.
"""
from fractions import Fraction
from itertools import permutations
from math import factorial, comb
import sys

N = 7
EDGES = [(j, i) for i in range(1, N) for j in range(i)]
EIDX = {e: t for t, e in enumerate(EDGES)}
TRIANGLES = [(a, b, c) for c in range(2, N) for b in range(1, c) for a in range(b)]


# ---------------------------------------------------------------- cone ----
def triangle_constraints(l1, l2, l3, k):
    """Linear constraints (A,B,C,strict) meaning A + B x + C y >= 0 (> 0)."""
    s = sorted((l1, l2, l3))
    if k == 2:
        return [(2, -1, 0, False)] if s == [0, 0, 1] else []
    if s == [0, 0, 1]:
        return [(2, -1, 0, False)]
    if s == [0, 0, 2]:
        return [(2, 0, -1, False)]
    if s == [0, 1, 2]:
        return [(1, 1, -1, False)]
    if s == [1, 1, 2]:
        return [(0, 2, -1, False)]
    return []


def _interval_feasible(lowers, uppers):
    """lowers/uppers: (value, strict) meaning x >= b / x > b and x <= b / x < b."""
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


def fm_feasible(cons, k, strict_order=True):
    """Exact feasibility of {A + Bx + Cy >= 0 (>0 if strict)} together with
    x >= 1 (> if strict_order) and, for k = 3, y >= x (> if strict_order).
    Fourier-Motzkin elimination over Q."""
    if k == 2:
        lowers = [(Fraction(1), strict_order)]
        uppers = []
        for A, B, C, st in cons:
            if B == 0:
                if A < 0 or (A == 0 and st):
                    return False
            elif B > 0:
                lowers.append((Fraction(-A, B), st))
            else:
                uppers.append((Fraction(-A, B), st))
        return _interval_feasible(lowers, uppers)
    cons = list(cons) + [(-1, 1, 0, strict_order), (0, -1, 1, strict_order)]
    proj = []
    lowers, uppers = [], []
    for A, B, C, st in cons:
        if C == 0:
            proj.append((A, B, st))
        elif C > 0:
            lowers.append((A, B, C, st))
        else:
            uppers.append((A, B, C, st))
    for A1, B1, C1, s1 in lowers:
        for A2, B2, C2, s2 in uppers:
            proj.append((C1 * A2 - C2 * A1, C1 * B2 - C2 * B1, s1 or s2))
    lo, hi = [], []
    for A, B, st in proj:
        if B == 0:
            if A < 0 or (A == 0 and st):
                return False
        elif B > 0:
            lo.append((Fraction(-A, B), st))
        else:
            hi.append((Fraction(-A, B), st))
    return _interval_feasible(lo, hi)


# ------------------------------------------------------- class pruning ----
def class_feasible(placed, remaining, n=N):
    """Sound prune on the placed class sizes: a class with
    placed + remaining <= n is certainly rare; at most one rare class may
    exist, and when one is certain every other class must still be able to
    reach n+1."""
    stuck = [m for m in placed if m > 0 and m + remaining <= n]
    if len(stuck) > 1:
        return False
    if len(stuck) == 1:
        need = sum(max(0, n + 1 - m) for m in placed if m > 0 and m + remaining > n)
        return need <= remaining
    return True


# ------------------------------------------------------------ search ------
def search(profile, use_cone=True, use_class=True, cap=None, collect=False,
           extra_prune=None):
    """Enumerate labelled colourings of K7 with multiplicity profile.
    Returns dict(leaves, nodes, truncated, survivors)."""
    k = len(profile)
    remaining = list(profile)   # pairs still to assign to each class
    placed = [0] * k
    colour = {}
    cons = []
    state = {"leaves": 0, "nodes": 0, "truncated": False, "survivors": []}

    def rec(v):
        if state["truncated"]:
            return
        state["nodes"] += 1
        if cap is not None and state["nodes"] > cap:
            state["truncated"] = True
            return
        if v == N:
            state["leaves"] += 1
            if collect:
                state["survivors"].append(tuple(colour[e] for e in EDGES))
            return
        rem_after_vertex = comb(N, 2) - comb(v + 1, 2)

        def place(j):
            if state["truncated"]:
                return
            if j == v:
                if use_class and not class_feasible(placed, rem_after_vertex):
                    return
                if extra_prune is not None and extra_prune(colour, v):
                    return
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
                            added.extend(
                                triangle_constraints(colour[e1], colour[e2], lab, k))
                    cons.extend(added)
                    if not fm_feasible(cons, k):
                        ok = False
                    else:
                        ok = True
                else:
                    ok = True
                if ok:
                    place(j + 1)
                if added:
                    del cons[-len(added):]
                del colour[e]
                placed[lab] -= 1
                remaining[lab] += 1
                if state["truncated"]:
                    return

        place(0)

    rec(0)
    return state


# ------------------------------------------------- isomorphism dedupe -----
def vertex_invariant(colour_tuple):
    colour = dict(zip(EDGES, colour_tuple))
    return tuple(sorted(tuple(sorted(colour[(min(a, b), max(a, b))]
                                       for b in range(N) if b != a))
                        for a in range(N)))


def canonical(colour_tuple):
    """Brute-force canonical form under S7 (only used on survivors)."""
    colour = dict(zip(EDGES, colour_tuple))
    best = None
    for perm in permutations(range(N)):
        img = {}
        for (a, b), lab in colour.items():
            x, y = perm[a], perm[b]
            img[(min(x, y), max(x, y))] = lab
        key = tuple(img[e] for e in EDGES)
        if best is None or key < best:
            best = key
    return best


def dedupe(colourings):
    groups = {}
    for c in colourings:
        groups.setdefault(vertex_invariant(c), []).append(c)
    out = set()
    for g in groups.values():
        for c in g:
            out.add(canonical(c))
    return out


# ------------------------------------------------------- Burnside --------
def count_assignments(cyc, profile):
    k = len(profile)
    target = tuple(profile)
    from functools import lru_cache

    @lru_cache(maxsize=None)
    def go(i, done):
        if i == len(cyc):
            return 1 if tuple(done) == target else 0
        tot = 0
        for c in range(k):
            if done[c] + cyc[i] <= target[c]:
                nd = list(done)
                nd[c] += cyc[i]
                tot += go(i + 1, tuple(nd))
        return tot
    return go(0, tuple([0] * k))


def edge_cycles(perm):
    seen = set()
    cyc = []
    for e in EDGES:
        if e in seen:
            continue
        cur = e
        length = 0
        while cur not in seen:
            seen.add(cur)
            length += 1
            a, b = cur
            x, y = perm[a], perm[b]
            cur = (min(x, y), max(x, y))
        cyc.append(length)
    return cyc


def burnside_labelled_orbits(profile):
    """S7-orbits of LABELLED colourings with class sizes profile."""
    total = 0
    for perm in permutations(range(N)):
        total += count_assignments(edge_cycles(perm), profile)
    assert total % factorial(N) == 0
    return total // factorial(N)


def multiset_orbits(profile):
    """S7-orbits of colourings seen as multisets of edge sets."""
    prod = 1
    for s in set(profile):
        prod *= factorial(profile.count(s))
    return Fraction(burnside_labelled_orbits(profile), prod)


def profile_of(colour_tuple):
    return tuple(sorted(
        (sum(1 for l in colour_tuple if l == lab) for lab in set(colour_tuple)),
        reverse=True))


if __name__ == "__main__":
    pass


# ------------------------------------------------ orbit search (S7) ------
def search_orbits(profile, extra_prune=None, collect=False, stats=None,
                  use_class=True):
    """Enumerate colourings up to isomorphism by canonical augmentation.

    The partial colourings kept are minimal in their orbit under the
    automorphism group of the parent (a subgroup of the true stabiliser), so
    no orbit is ever lost; possible duplicates are removed afterwards.
    extra_prune(colour, v) is called with v+1 vertices placed and returns
    True to discard the branch.
    """
    k = len(profile)
    remaining = list(profile)
    placed = [0] * k
    colour = {}
    cons = []
    survivors = []
    levels = [0] * (N + 1)

    def rec(v, aut):
        levels[v] += 1
        if v == N:
            if collect:
                survivors.append(tuple(colour[e] for e in EDGES))
            return
        ext = []

        def gen(t, cur):
            if t == v:
                ext.append(tuple(cur))
                return
            for lab in range(k):
                if remaining[lab] > 0:
                    remaining[lab] -= 1
                    cur.append(lab)
                    gen(t + 1, cur)
                    cur.pop()
                    remaining[lab] += 1

        gen(0, [])
        seen = set()
        inv_cache = {}
        for e in ext:
            orbit_min = None
            for pi in aut:
                inv = inv_cache.get(pi)
                if inv is None:
                    inv = [0] * v
                    for idx, p in enumerate(pi):
                        inv[p] = idx
                    inv_cache[pi] = inv
                img = tuple(e[inv[j]] for j in range(v))
                if orbit_min is None or img < orbit_min:
                    orbit_min = img
            if e != orbit_min or e in seen:
                continue
            seen.add(e)
            for j, lab in enumerate(e):
                colour[(j, v)] = lab
                remaining[lab] -= 1
                placed[lab] += 1
            added = []
            for j in range(v):
                for a in range(j):
                    e1, e2 = (a, j), (a, v)
                    if e1 in colour and e2 in colour:
                        added.extend(triangle_constraints(
                            colour[e1], colour[e2], colour[(j, v)], k))
            cons.extend(added)
            rem = comb(N, 2) - comb(v + 1, 2)
            ok = fm_feasible(cons, k) and (not use_class or class_feasible(placed, rem))
            if ok and extra_prune is not None and extra_prune(colour, v):
                ok = False
            if ok:
                newaut = []
                for pi in aut:
                    inv = inv_cache[pi]
                    if tuple(e[inv[j]] for j in range(v)) == e:
                        newaut.append(tuple(list(pi) + [v]))
                rec(v + 1, newaut)
            if added:
                del cons[-len(added):]
            for j, lab in enumerate(e):
                del colour[(j, v)]
                remaining[lab] += 1
                placed[lab] -= 1

    rec(0, [()])
    if stats is not None:
        stats.update(levels=levels)
    return {"levels": levels, "survivors": survivors}


# ------------------------------- refinement-based canonical form --------
# --------------------------------------- generic canonical form ---------
def canonical_form(colour, m):
    """Canonical edge-label tuple of a coloured complete graph on m vertices.

    colour: dict (i, j) -> label with i < j.  Individualisation +
    refinement; the result is the lexicographic minimum over all m! vertex
    orders (cells are kept sorted by their invariant signatures)."""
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


def canonical(colour_tuple):
    return canonical_form(dict(zip(EDGES, colour_tuple)), N)


# --------------------------- orbit search via canonical dedupe ----------
def search_orbit(profile, extra_prune=None, collect=False, cap=None):
    """Enumerate colourings of K7 up to isomorphism.

    At every level the canonical form (individualisation/refinement) of the
    partial colouring is compared with a set of forms already seen; because
    the canonical form is exact, isomorphic partial colourings are visited
    exactly once, so the traversal is a complete orbit enumeration.
    """
    k = len(profile)
    remaining = list(profile)
    placed = [0] * k
    colour = {}
    cons = []
    seen = [set() for _ in range(N + 1)]
    state = {"nodes": 0, "leaves": 0, "stopped": False, "survivors": [],
             "levels": [0] * (N + 1)}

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
                if class_feasible(placed, rem_after):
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
                for a in range(j):
                    e1, e2 = (a, j), (a, v)
                    if e1 in colour and e2 in colour:
                        added.extend(triangle_constraints(
                            colour[e1], colour[e2], lab, k))
                cons.extend(added)
                if fm_feasible(cons, k):
                    place(j + 1)
                if added:
                    del cons[-len(added):]
                del colour[e]
                placed[lab] -= 1
                remaining[lab] += 1

        place(0)

    rec(0)
    return state
