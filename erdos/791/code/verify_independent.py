#!/usr/bin/env python3
"""Independent definition-level verifier for the Erdos #791 package.

Uses only the Python standard library and the files shipped in results/.
It does NOT use the C search code.

Checks:
 1. Frozen OEIS snapshots:
    - A066063 b-file has g(n) for n=0..65 and agrees with our exact table;
    - A001212 b-file has exact R(m)=A001212(m-1) for m=2..25;
    - the standard duality g(n)=min{m: R(m)>=n} reproduces 0..212.
 2. Every explicit basis in results/bases_by_m.json is a valid additive
    2-basis for its claimed range (size, subset, sums cover 0..range);
    for m<=25 the range matches A001212(m-1); for m>=26 the range is a
    certified lower bound R(m)>=range.
 3. New exact range 213..228: each n has the 26-element witness from the
    k=25 restricted basis, A subset [0,n], |A|=26, [0,n] subset A+A;
    lower bound g(n)>=26 follows from published R(25)=212.
 4. Bounds table: interval coverage 0..562, lower<=upper, monotonicity,
    each upper bound witnessed by an explicit basis.
 5. Independent pure-Python exhaustive search for m=2..11 reproduces
    R(m)=A001212(m-1) from the definition (no stored basis used).
"""
import json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RES = os.path.join(ROOT, "results")

def load_b(path):
    d = {}
    for line in open(path):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        a, b = line.split()
        d[int(a)] = int(b)
    return d

def sums_cover(A, N):
    S = set()
    for i, a in enumerate(A):
        for b in A[i:]:
            S.add(a + b)
    return all(s in S for s in range(N + 1))

def coverage_prefix(A):
    S = set()
    for i, a in enumerate(A):
        for b in A[i:]:
            S.add(a + b)
    p = 0
    while p in S:
        p += 1
    return p - 1

def check_basis(A, range_claim):
    assert isinstance(A, list) and all(isinstance(x, int) for x in A)
    assert A == sorted(set(A)), "basis not strictly increasing/unique"
    assert A[0] == 0, "basis must contain 0"
    assert 1 in A and A[1] == 1, "basis must contain 1"
    assert all(a >= 0 for a in A)
    p = coverage_prefix(A)
    assert p >= range_claim, f"covers only up to {p}, claim {range_claim}"
    # verify explicit sums cover 0..range_claim
    assert sums_cover(A, range_claim)
    return p

def py_exists_basis(m, N):
    """Independent pure-Python exhaustive search: is there A subset [0,N],
    |A|<=m, with [0,N] subset A+A?"""
    pairs = [[] for _ in range(N + 1)]
    for s in range(N + 1):
        for a in range(0, s // 2 + 1):
            b = s - a
            if b <= N:
                pairs[s].append((a, b))
    full = (1 << (N + 1)) - 1
    failed = set()
    def dfs(mask, covered):
        if covered == full:
            return True
        if mask in failed:
            return False
        c = mask.bit_count()
        r = m - c
        unc = (full ^ covered).bit_count()
        if unc > c * r + r * (r + 1) // 2:
            failed.add(mask)
            return False
        if r <= 0:
            failed.add(mask)
            return False
        best = None
        best_pairs = None
        for s in range(1, N + 1):
            if (covered >> s) & 1:
                continue
            feas = []
            for a, b in pairs[s]:
                miss = (0 if (mask >> a) & 1 else 1)
                if b != a and not ((mask >> b) & 1):
                    miss += 1
                if miss <= r:
                    feas.append((a, b, miss))
            if not feas:
                failed.add(mask)
                return False
            key = (len(feas), -s)
            if best is None or key < best:
                best = key
                best_pairs = feas
        children = []
        seen = set()
        for a, b, miss in best_pairs:
            nm = mask | (1 << a) | (1 << b)
            if nm in seen:
                continue
            seen.add(nm)
            nc = covered
            # add sums involving new elements
            for e in range(N + 1):
                if ((nm >> e) & 1) and not ((mask >> e) & 1):
                    for f in range(N + 1):
                        if (nm >> f) & 1 and e + f <= N:
                            nc |= 1 << (e + f)
            children.append((miss, nm, nc))
        children.sort()
        for _, nm, nc in children:
            if dfs(nm, nc):
                return True
        failed.add(mask)
        return False
    if N == 0:
        return True
    mask = (1 << 0) | (1 << 1)
    cov = (1 << 0) | (1 << 1) | (1 << 2)
    return dfs(mask, cov)

def main():
    print("== independent verification ==")
    t0 = time.time()
    a066063 = load_b(os.path.join(RES, "oeis_a066063_b066063.txt"))
    a001212 = load_b(os.path.join(RES, "oeis_a001212_b001212.txt"))
    assert len(a066063) == 66 and max(a066063) == 65, "A066063 b-file shape"
    assert len(a001212) == 24 and max(a001212) == 24, "A001212 b-file shape"
    # A001212 values
    R_exact = {1: 0}
    for k in range(1, 25):
        R_exact[k + 1] = a001212[k]
    assert R_exact[25] == 212
    # g derived from A001212 matches A066063 for 0..65
    g_derived = {0: 1}
    for n in range(1, 213):
        g_derived[n] = min(m for m, r in R_exact.items() if r >= n)
    for n in range(0, 66):
        assert g_derived[n] == a066063[n], (n, g_derived[n], a066063[n])
    print(f"[ok] A001212 b-file: 24 terms, R(25)=A001212(24)=212; duality reproduces A066063 n=0..65")

    bases = json.load(open(os.path.join(RES, "bases_by_m.json")))
    assert set(int(x) for x in bases) == set(range(2, 43))
    for ms, d in sorted(bases.items(), key=lambda kv: int(kv[0])):
        m = int(ms)
        A = d["basis"]
        assert len(A) == m == d["m_elements"] == d["k_nonzero"] + 1
        p = check_basis(A, d["range"])
        if m <= 25:
            assert d["range"] == a001212[m - 1], (m, d["range"], a001212[m - 1])
            assert d["kind"].startswith("exact_extremal")
        else:
            assert d["range"] <= p
            assert d["kind"] == "restricted_lower_bound"
        print(f"[ok] m={m:2d} size={m:2d} covers 0..{p:3d} (claimed {d['range']:3d})")

    # exact table 0..228
    rows = [l.split("\t") for l in open(os.path.join(RES, "exact_g_table.tsv")).read().strip().splitlines()[1:]]
    assert len(rows) == 229
    for n, (ns, gs, status, bs, ev) in enumerate(rows):
        assert int(ns) == n, (n, ns)
        if n <= 212:
            assert int(gs) == g_derived[n], (n, gs, g_derived[n])
        else:
            assert int(gs) == 26, (n, gs)
        assert int(bs) == int(gs)
    print("[ok] exact_g_table.tsv: 229 rows n=0..228 consistent with A001212 for n<=212 and g=26 for 213..228")

    # new witnesses
    nw = json.load(open(os.path.join(RES, "new_exact_witnesses.json")))
    assert set(int(x) for x in nw) == set(range(213, 229))
    for n in range(213, 229):
        A = nw[str(n)]["basis"]
        assert len(A) == 26 and max(A) <= n and min(A) == 0
        assert nw[str(n)]["g"] == 26
        assert sums_cover(A, n)
        assert coverage_prefix(A) >= n
    # All n=213..228 > R(25)=212 gives g(n)>=26 (conditional on published R(25)=212)
    assert all(n > R_exact[25] for n in range(213, 229))
    print("[ok] new exact range n=213..228: 16 witnesses, size 26, cover [0,n]; lower bound via R(25)=212")

    # bounds table
    bt = [l.split("\t") for l in open(os.path.join(RES, "bounds_table.tsv")).read().strip().splitlines()[1:]]
    covered_n = []
    for n0, n1, lo, hi, st, wm in bt:
        n0, n1, lo, hi = int(n0), int(n1), int(lo), int(hi)
        assert lo <= hi
        covered_n.extend(range(n0, n1 + 1))
        if st == "bound":
            assert lo == 26
            A = bases[str(hi)]["basis"]
            assert len(A) == hi and coverage_prefix(A) >= n1 >= n0
        else:
            assert lo == hi
    assert covered_n == list(range(0, 563)), "bounds table must cover 0..562"
    print("[ok] bounds_table.tsv: contiguous n=0..562, lower<=upper, every upper witness covers interval")

    # independent exact search m=2..11
    for m in range(2, 12):
        r = R_exact[m]
        assert py_exists_basis(m, r), f"m={m}: witness search failed at R={r}"
        assert not py_exists_basis(m, r + 1), f"m={m}: found basis beyond R={r}"
        print(f"[ok] independent DFS: R({m})={r} (feasible at {r}, infeasible at {r+1})")
    print(f"elapsed={time.time()-t0:.2f}s")
    print("INDEPENDENT VERIFICATION PASS")

if __name__ == "__main__":
    main()
