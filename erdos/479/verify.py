#!/usr/bin/env python3
"""Independent stdlib-only verifier for the Erdős #479 new-witness package.

Checks:
  * every row of results/new_witnesses.tsv is a strict negative-k solution
    with k in the published 215-row unsolved list (up to 8e10), n > 8e10 and
    n > |k|, verified by TWO independent Python computations:
      path 1: CPython built-in pow(2, n, n)
      path 2: our own binary square-and-multiply loop (no built-in pow)
    plus, when p,q are supplied, a factor/CRT path (p*q == n and the residue
    computed separately modulo p and modulo q);
  * no claimed k already appears in the frontier solved table
    results/frontier_least_n_8e10.tsv.gz or in the 23 published Lean list;
  * no duplicate k, all n > 8e10, and negative controls fail;
  * every row of results/direct_scan_hits.tsv, if present, passes the same
    checks (those rows are separate C exhaustive odd-n scan hits).
Solver/search code is not imported.
"""
import csv
import gzip
import os

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")


def manual_modpow2(exp, mod):
    """Plain binary square-and-multiply for 2^exp mod mod (no built-in pow)."""
    if mod == 1:
        return 0
    res = 1
    base = 2 % mod
    e = exp
    while e:
        if e & 1:
            res = (res * base) % mod
        base = (base * base) % mod
        e >>= 1
    return res


def strict_ok(n, k):
    if k >= 0 or n <= abs(k):
        return False
    m = -k
    return pow(2, n, n) == n - m


def read_tsv(path):
    rows = []
    with open(path, newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        for row in reader:
            rows.append(row)
    return rows


def check_row(row, source):
    k = int(row["k"])
    n = int(row["n"])
    assert k < 0, (source, "k must be negative", row)
    m = -k
    assert n > 8 * 10**10, (source, "n must exceed 8e10", row)
    assert n > m, (source, "strict bound n > |k| failed", row)
    r1 = pow(2, n, n)
    r2 = manual_modpow2(n, n)
    assert r1 == n - m, (source, "pow path failed", row, r1)
    assert r2 == n - m, (source, "manual modpow path failed", row, r2)
    p = row.get("p") or ""
    q = row.get("q") or ""
    if p and q:
        p, q = int(p), int(q)
        assert p * q == n, (source, "p*q != n", row)
        assert pow(2, n, p) == (-m) % p, (source, "mod p failed", row)
        assert pow(2, n, q) == (-m) % q, (source, "mod q failed", row)
    # Negative controls: a changed k fails at the same n.
    assert pow(2, n, n) != n - (m + 1), (source, "negative control m+1 passed", row)
    assert pow(2, n, n) != n - (m - 1), (source, "negative control m-1 passed", row)
    return k, n


def main():
    unsolved = set()
    for line in open(os.path.join(RES, "frontier_unsolved_k_8e10.txt")):
        line = line.strip()
        if line and not line.startswith("#"):
            unsolved.add(int(line))
    assert len(unsolved) == 215, f"expected 215 frontier-unsolved k, got {len(unsolved)}"

    frontier_solved = {}
    with gzip.open(os.path.join(RES, "frontier_least_n_8e10.tsv.gz"), "rt") as f:
        header = f.readline()
        for line in f:
            a = line.rstrip("\n").split("\t")
            if len(a) >= 2:
                k = int(a[0])
                if k < 0:
                    frontier_solved[k] = int(a[1])
    assert len(frontier_solved) > 19000

    lean23 = set()
    for row in read_tsv(os.path.join(RES, "frontier_23_lean_witnesses.tsv")):
        lean23.add(int(row["k"]))
    assert len(lean23) == 23

    new_rows = read_tsv(os.path.join(RES, "new_witnesses.tsv"))
    assert new_rows, "no new witnesses found"
    seen_k = set()
    witnesses = []
    for row in new_rows:
        k, n = check_row(row, "new_witnesses")
        assert k in unsolved, f"k={k} was not in the 215 unsolved frontier list"
        assert k not in frontier_solved, f"k={k} already had a published witness <=8e10"
        assert k not in lean23, f"k={k} already in published 23 Lean witnesses"
        assert k not in seen_k, f"duplicate k={k} in new_witnesses.tsv"
        seen_k.add(k)
        witnesses.append((k, n))
    # One explicit perturbed-n negative control per table.
    k0, n0 = witnesses[0]
    assert pow(2, n0 - 2, n0 - 2) != (n0 - 2) - (-k0), "perturbed-n control passed"
    print(f"new_witnesses_ok={len(witnesses)} unique_k={len(seen_k)} "
          f"min_n={min(n for k, n in witnesses)} max_n={max(n for k, n in witnesses)}")

    direct_path = os.path.join(RES, "direct_scan_hits.tsv")
    if os.path.exists(direct_path):
        drows = read_tsv(direct_path)
        new_map = dict(witnesses)
        for row in drows:
            k, n = check_row(row, "direct_scan_hits")
            assert k in unsolved and k not in lean23
            if k in new_map:
                assert new_map[k] <= n, "smallest witness not chosen"
        print(f"direct_scan_hits_ok={len(drows)}")

    # Sanity check on the stated search frontier and one published witness.
    assert -219 in unsolved and -19985 in unsolved
    assert frontier_solved[-93] == 33554525
    assert pow(2, 33554525, 33554525) == 33554525 - 93
    print("frontier_reference_ok")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
