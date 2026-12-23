#!/usr/bin/env python3
"""Independent verifier for solver certificates (Erdos #743 tree packing).

Reads the unlabeled tree files itself, decodes the sequence index itself,
and checks a certificate emitted by code/solver (mode `cert`) against it:

  * every tree has k vertices and k-1 edges and is connected (a tree);
  * the map is injective into [n];
  * the mapped edge set of each tree equals the listed `edges` field
    (as a set) and is a valid copy of the tree (edge count, distinctness);
  * mapped edges are pairwise edge-disjoint across trees;
  * total mapped edges == n(n-1)/2, i.e. they cover K_n exactly.

Usage:
  verify_cert.py --n N --seq IDX --json file_or_-   (reads solver output)
Also: --mutate K to corrupt the K-th map entry (mutation control; must FAIL).
"""
import argparse
import json
import sys


def load_trees(datadir, n):
    trees = {}
    for k in range(2, n + 1):
        with open(f"{datadir}/trees_{k}.txt") as f:
            trees[k] = [tuple(map(int, line.split())) for line in f if line.strip()]
    return trees


def decode(digits_counts, seq):
    """Return dict k -> index, mixed radix k=2 fastest (same spec as solver)."""
    out = {}
    x = seq
    for k in range(2, len(digits_counts) + 2):
        c = digits_counts[k]
        out[k] = x % c
        x //= c
    assert x == 0
    return out


def edges_of(flat):
    return [(flat[i], flat[i + 1]) for i in range(0, len(flat), 2)]


def is_tree(k, edges):
    if len(edges) != k - 1:
        return False
    adj = [[] for _ in range(k)]
    for u, v in edges:
        if not (0 <= u < k and 0 <= v < k) or u == v:
            return False
        adj[u].append(v)
        adj[v].append(u)
    seen = {0}
    stack = [0]
    while stack:
        v = stack.pop()
        for w in adj[v]:
            if w not in seen:
                seen.add(w)
                stack.append(w)
    return len(seen) == k


def verify(n, seq, cert, datadir):
    trees = load_trees(datadir, n)
    idx = decode({k: len(trees[k]) for k in trees}, seq)
    if cert.get("n") != n:
        return False, "n mismatch"
    entries = cert["trees"]
    if len(entries) != n - 1:
        return False, "tree count"
    all_edges = set()
    total = 0
    for i, k in enumerate(range(n, 1, -1)):
        e = entries[i]
        if e["k"] != k:
            return False, f"size mismatch at position {i}"
        expected = edges_of(trees[k][idx[k]])
        if not is_tree(k, expected):
            return False, "source shape is not a tree"
        mp = e["map"]
        if len(mp) != k or len(set(mp)) != k or any(not (0 <= v < n) for v in mp):
            return False, f"bad map for k={k}"
        mapped = {(min(mp[u], mp[v]), max(mp[u], mp[v])) for (u, v) in expected}
        if len(mapped) != k - 1:
            return False, f"mapped edges not distinct for k={k}"
        listed = {(min(a, b), max(a, b)) for (a, b) in e["edges"]}
        if listed != mapped:
            return False, f"edges field inconsistent with map for k={k}"
        if all_edges & mapped:
            return False, f"edge overlap for k={k}"
        all_edges |= mapped
        total += len(mapped)
    if total != n * (n - 1) // 2 or len(all_edges) != total:
        return False, "does not cover K_n exactly"
    return True, "OK"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--seq", type=int, required=True)
    ap.add_argument("--json", default="-")
    ap.add_argument("--datadir", default="data")
    ap.add_argument("--mutate", type=int, default=-1)
    args = ap.parse_args()

    text = sys.stdin.read() if args.json == "-" else open(args.json).read()
    cert = json.loads(text.splitlines()[0])
    if cert.get("cert", {}).get("sat") is not True:
        print("NOT SAT"); sys.exit(1)
    if args.mutate >= 0:
        # mutation control: corrupt one map entry
        entries = cert["cert"]["trees"]
        i = 0
        while args.mutate >= len(entries[i]["map"]):
            args.mutate -= len(entries[i]["map"])
            i += 1
        entries[i]["map"][args.mutate] = (entries[i]["map"][args.mutate] + 1) % args.n
        print("mutated", file=sys.stderr)
    ok, why = verify(args.n, args.seq, cert["cert"], args.datadir)
    print(("PASS " if ok else "FAIL ") + why)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
