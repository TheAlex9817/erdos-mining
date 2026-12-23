#!/usr/bin/env python3
"""Controls for the erdos/583 computation.

Checks, all from data regenerated in this directory:

A. Enumeration counts:
   * connected graphs up to isomorphism (nauty geng -c) against OEIS A001349;
   * labeled connected graphs, computed as sum over classes of n!/|Aut(G)|
     (automorphism sizes from nauty countg --a), against OEIS A001187.
B. Analytic identities spot-checked against the exact solver:
   * every tree T on n<=9 vertices has mu(T) = (#odd-degree vertices)/2
     (a trail in a tree is a simple path, so the parity bound is exact);
   * mu(K_n) = ceil(n/2);
   * mu(star K_{1,k}) = ceil(k/2);
   * mu(cycle C_n) = 2 for n >= 3.
C. Negative controls: the certificate verifier must REJECT tampered
   certificates (an edge removed, a path duplicated, a path replaced by a
   non-edge), and must ACCEPT the untampered one.

Run: code/control.py
"""
import math
import os
import subprocess
import sys

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import verify

A001349 = {1: 1, 2: 1, 3: 2, 4: 6, 5: 21, 6: 112, 7: 853, 8: 11117, 9: 261080}
A001187 = {1: 1, 2: 1, 3: 4, 4: 38, 5: 728, 6: 26704, 7: 1866256,
           8: 251548592, 9: 66296291072}
A000055 = {1: 1, 2: 1, 3: 1, 4: 2, 5: 3, 6: 6, 7: 11, 8: 23, 9: 47}

failures = []


def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        failures.append(msg)


def run(cmd, inp=None):
    return subprocess.run(cmd, input=inp, capture_output=True, text=True, check=True).stdout


def connected_counts():
    for n in range(1, 10):
        lines = open(f"data/connected_n{n}.g6").read().split()
        check(len(lines) == A001349[n], f"geng -c {n}: {len(lines)} classes == A001349({n})")


def labeled_counts():
    for n in range(1, 10):
        out = run(["countg", "-q", "--a", f"data/connected_n{n}.g6"])
        fact = math.factorial(n)
        total = 0
        for line in out.splitlines():
            if "graphs : groupsize=" not in line:
                continue
            cnt = int(line.split()[0])
            gs = int(line.split("groupsize=")[1])
            total += cnt * fact // gs
        check(total == A001187[n], f"labeled connected n={n}: sum n!/|Aut| = {total} == A001187({n})")


def solver_values(graphs, expect_fn, label):
    inp = "".join(graphs)
    out = run(["code/pathnum", "--nocert"], inp)
    vals = []
    for line in out.splitlines():
        mu = int(line.split()[1])
        vals.append(mu)
    got = [expect_fn(g) for g in graphs]
    check(vals == got, f"{label}: {len(graphs)} graphs, mu == analytic value for all")


def odd_half(n, edges):
    deg = [0] * n
    for u, v in edges:
        deg[u] += 1
        deg[v] += 1
    return sum(d % 2 for d in deg) // 2


def trees():
    # gentreeg writes sparse6 (leading ':'), so take trees from the validated
    # connected-graph lists instead: connected and m = n-1.
    for n in range(1, 10):
        g6 = []
        for g in open(f"data/connected_n{n}.g6").read().split():
            nn, edges = verify.parse_graph6(g)
            if len(edges) == nn - 1:
                g6.append(g)
        check(len(g6) == A000055[n], f"trees n={n}: {len(g6)} == A000055({n})")
        inp = "".join(g + "\n" for g in g6)
        out = run(["code/pathnum", "--nocert"], inp)
        ok = True
        for g, line in zip(g6, out.splitlines()):
            nn, edges = verify.parse_graph6(g)
            mu = int(line.split()[1])
            if mu != odd_half(nn, edges):
                ok = False
                print(f"  tree {g}: mu={mu} != odd/2={odd_half(nn, edges)}")
        check(ok, f"trees n={n}: mu(T) == #odd/2 for every tree")


def complete_graph(n):
    edges = [(i, j) for j in range(1, n) for i in range(j)]
    g6 = encode_graph6(n, edges)
    out = run(["code/pathnum"], g6 + "\n")
    mu = int(out.split()[1])
    want = 0 if n == 1 else (n + 1) // 2
    check(mu == want, f"K_{n}: mu={mu} == ceil(n/2)={want}")


def star(k):
    n = k + 1
    edges = [(0, j) for j in range(1, n)]
    g6 = encode_graph6(n, edges)
    out = run(["code/pathnum"], g6 + "\n")
    mu = int(out.split()[1])
    check(mu == (k + 1) // 2, f"star K_1,{k}: mu={mu} == ceil(k/2)={(k+1)//2}")


def cycle(n):
    edges = [(i, (i + 1) % n) for i in range(n)]
    g6 = encode_graph6(n, edges)
    out = run(["code/pathnum"], g6 + "\n")
    mu = int(out.split()[1])
    check(mu == 2, f"C_{n}: mu={mu} == 2")


def encode_graph6(n, edges):
    E = set((min(u, v), max(u, v)) for u, v in edges)
    bits = []
    for j in range(1, n):
        for i in range(j):
            bits.append(1 if (i, j) in E else 0)
    s = chr(63 + n)
    for i in range(0, len(bits), 6):
        chunk = bits[i:i + 6]
        val = 0
        for b in chunk:
            val = (val << 1) | b
        val <<= (6 - len(chunk))
        s += chr(63 + val)
    return s


def _is_path_block(n, edges, block):
    """block: list of edge indices; is it a simple path?"""
    if not block:
        return False
    deg = [0] * n
    for ei in block:
        u, v = edges[ei]
        deg[u] += 1
        deg[v] += 1
    starts = sum(1 for d in deg if d == 1)
    if any(d > 2 for d in deg) or starts != 2:
        return False
    # connected?
    adj = {}
    for ei in block:
        u, v = edges[ei]
        adj.setdefault(u, []).append(v)
        adj.setdefault(v, []).append(u)
    start = next(v for v in adj if len(adj[v]) == 1)
    seen = {start}
    stack = [start]
    while stack:
        v = stack.pop()
        for w in adj[v]:
            if w not in seen:
                seen.add(w)
                stack.append(w)
    return len(seen) == len(adj)


def _min_partition(n, edges):
    best = len(edges)
    m = len(edges)
    blocks = []

    def rec(i):
        nonlocal best
        if len(blocks) >= best:
            return
        if i == m:
            best = len(blocks)
            return
        for b in blocks:
            b.append(i)
            if _is_path_block(n, edges, b):
                rec(i + 1)
            b.pop()
        blocks.append([i])
        rec(i + 1)
        blocks.pop()

    rec(0)
    return best


def brute_force():
    """Third exact method: enumerate set partitions of E(G) into paths.
    Feasible only for tiny graphs; compares with code/pathnum."""
    graphs = []
    for n in range(2, 5):
        for g in open(f"data/connected_n{n}.g6").read().split():
            graphs.append(g)
    graphs.append("D~}")  # K5, 10 edges
    out = run(["code/pathnum", "--nocert"], "".join(g + "\n" for g in graphs))
    mu_c = [int(l.split()[1]) for l in out.splitlines()]
    ok = True
    for g, mc in zip(graphs, mu_c):
        n, edges = verify.parse_graph6(g)
        mb = _min_partition(n, edges)
        if mb != mc:
            ok = False
            print(f"  brute force {g}: {mb} != solver {mc}")
        else:
            print(f"  {g}: mu={mc} agrees (n={n}, m={len(edges)})")
    check(ok, f"brute-force set partitions agrees on {len(graphs)} graphs (n<=4, K5)")


def negative_controls():
    g6 = "D~}"  # K5
    n, edges = verify.parse_graph6(g6)
    good = [[0, 1, 2], [0, 2, 3, 4, 1], [1, 3, 0, 4, 2]]
    ok, why = verify.check_decomposition(n, edges, good)
    check(ok, "positive control: K5 3-path certificate accepted")
    bad1 = [[0, 1, 2], [0, 2, 3, 4, 1], [1, 3, 0, 4]]  # last edge missing
    ok, _ = verify.check_decomposition(n, edges, bad1)
    check(not ok, "negative control: certificate with missing edge rejected")
    bad2 = [[0, 1, 2], [0, 1, 2], [0, 2, 3, 4, 1], [1, 3, 0, 4, 2]]  # duplicated path
    ok, _ = verify.check_decomposition(n, edges, bad2)
    check(not ok, "negative control: duplicated path rejected")
    bad3 = [[0, 1, 2], [0, 2, 3, 4, 1], [1, 3, 0, 4, 3]]  # 4-3 is an edge, but 3 repeated
    ok, _ = verify.check_decomposition(n, edges, bad3)
    check(not ok, "negative control: path with repeated vertex rejected")
    bad4 = [[0, 1, 2], [0, 2, 3, 4, 1], [1, 3, 0, 2, 2]]  # 2-2 non-edge
    ok, _ = verify.check_decomposition(n, edges, bad4)
    check(not ok, "negative control: non-edge in path rejected")


def main():
    print("== A. enumeration counts ==")
    connected_counts()
    labeled_counts()
    print("== B. analytic identities ==")
    trees()
    for n in range(1, 10):
        complete_graph(n)
    for k in range(1, 8):
        star(k)
    for n in range(3, 9):
        cycle(n)
    print("== C. brute-force cross-check (set partitions) ==")
    brute_force()
    print("== D. negative controls ==")
    negative_controls()
    print()
    if failures:
        print(f"RESULT: {len(failures)} FAILURES")
        for f in failures:
            print("  " + f)
        sys.exit(1)
    print("RESULT: all controls PASS")


if __name__ == "__main__":
    main()
