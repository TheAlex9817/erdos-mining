#!/usr/bin/env python3
"""Cross-check a sample of sequence indices with the independent naive solver.

For each index: decode the tree shapes from data/trees_k.txt, run
naive_pack.solve, and if SAT verify the found packing; compare with the C++
solver's answer.

Usage: xcheck_sample.py --n 8 --seqs 0,132,8316 --datadir data
"""
import argparse
import subprocess
import sys

from naive_pack import solve as naive_solve
import naive_pack


def load_trees(datadir, n):
    trees = {}
    for k in range(2, n + 1):
        with open(f"{datadir}/trees_{k}.txt") as f:
            trees[k] = [tuple(map(int, line.split())) for line in f if line.strip()]
    return trees


def edges_of(flat):
    return [(flat[i], flat[i + 1]) for i in range(0, len(flat), 2)]


def decode(counts, seq):
    out = {}
    x = seq
    for k in range(2, len(counts) + 2):
        out[k] = x % counts[k]
        x //= counts[k]
    return out


def verify_mapping(n, inst_edges, mapping):
    used = set()
    for k, mp, edges in zip(range(n, 1, -1), mapping, inst_edges):
        assert len(mp) == k and len(set(mp)) == k and all(0 <= v < n for v in mp)
        for (u, v) in edges:
            e = (min(mp[u], mp[v]), max(mp[u], mp[v]))
            assert e not in used, "edge overlap"
            used.add(e)
    assert len(used) == n * (n - 1) // 2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--seqs", required=True)
    ap.add_argument("--datadir", default="data")
    ap.add_argument("--solver", default="code/solver")
    args = ap.parse_args()
    trees = load_trees(args.datadir, args.n)
    counts = {k: len(v) for k, v in trees.items()}
    seqs = [int(s) for s in args.seqs.split(",") if s]
    bad = 0
    for seq in seqs:
        idx = decode(counts, seq)
        inst = []
        for k in range(args.n, 1, -1):
            edges = edges_of(trees[k][idx[k]])
            adj = [set() for _ in range(k)]
            for u, v in edges:
                adj[u].add(v)
                adj[v].add(u)
            inst.append((k, edges, adj))
        # naive independent solve
        rem = [set(range(args.n)) - {v} for v in range(args.n)]
        mapping = []
        ok = naive_pack.solve(args.n, inst, rem, 0, mapping)
        # rebuild adj inside solve: naive_pack.solve expects (k, edges, adj)
        bad_this = False
        if ok:
            try:
                verify_mapping(args.n, [e for (k, e, a) in inst], list(reversed(mapping)))
            except AssertionError as exc:
                print(f"seq {seq}: PY-SAT but invalid mapping: {exc}")
                bad_this = True
        # C++ answer
        out = subprocess.run([args.solver, "cert", "--n", str(args.n), "--treedir", args.datadir,
                              "--seq", str(seq)], capture_output=True, text=True)
        csat = '"sat": true' in out.stdout
        if ok != csat:
            print(f"seq {seq}: MISMATCH py={ok} cpp={csat}")
            bad_this = True
        if bad_this:
            bad += 1
        else:
            print(f"seq {seq}: both={'SAT' if ok else 'UNSAT'} (verified)" if ok else f"seq {seq}: both UNSAT")
    print(f"checked {len(seqs)} sequences, {bad} problems")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
