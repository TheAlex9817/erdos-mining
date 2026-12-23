#!/usr/bin/env python3
"""Collect H(n) witnesses for n = 3..13 from logs/hcheck_n*.txt, verify each
with the brute-force reference (triangle-free, alpha == H), build the Clebsch
graph as a 16-vertex witness and try to extend it to a 17-vertex (3,6)-Ramsey
witness, then write certificates/h_witnesses.txt."""
import itertools
import sys

sys.path.insert(0, "code")
from ref_tau import alpha, omega, parse_g6  # noqa: E402


def g6(n, adj):
    v = [63 + n]
    cur, cnt = 0, 0
    for j in range(1, n):
        for i in range(j):
            cur = (cur << 1) | ((adj[i] >> j) & 1)
            cnt += 1
            if cnt == 6:
                v.append(63 + cur)
                cur, cnt = 0, 0
    if cnt:
        v.append(63 + (cur << (6 - cnt)))
    return "".join(chr(c) for c in v)


def h_of(n):
    from ref_tau import parse_g6  # noqa
    R = [1, 3, 6, 9, 14, 18, 23, 28, 36]
    h = 0
    for k in range(1, 10):
        if k <= len(R) and R[k - 1] <= n:
            h = k
    return h


def main():
    lines = []
    for n in range(3, 14):
        txt = open("logs/hcheck_n%d.txt" % n).read()
        w = txt.split("witness=")[1].split()[0]
        nn, adj = parse_g6(w)
        assert nn == n and omega(nn, adj) == 2 and alpha(nn, adj) == h_of(n), (n, w)
        lines.append("n=%2d H=%d witness=%s  (triangle-free, alpha=%d, verified in Python)"
                     % (n, h_of(n), w, alpha(nn, adj)))
    # Clebsch graph: 16 vertices, x ~ y iff Hamming distance in {1,4}
    n = 16
    reps = [x for x in range(32) if not (x & 1)]
    idx = {x: i for i, x in enumerate(reps)}
    adj16 = [0] * n
    for x in reps:
        for y in reps:
            d = bin(x ^ y).count("1")
            if d in (1, 4):
                adj16[idx[x]] |= 1 << idx[y]
    a16 = alpha(n, adj16)
    assert omega(n, adj16) == 2 and a16 == 5, a16
    lines.append("n=16 H=5 witness=%s  (Clebsch, triangle-free, alpha=%d verified in Python)"
                 % (g6(n, adj16), a16))
    # try to extend Clebsch by one vertex adjacent to an independent set N,
    # keeping alpha = 5 (then it is a 17-vertex (3,6)-Ramsey witness)
    found = None
    maxis = [S for S in range(1 << n) if bin(S).count("1") == 5
             and all(not (adj16[u] >> v & 1) for u in range(n) for v in range(u) if (S >> u) & 1 and (S >> v) & 1)]
    for N in maxis:
        adj17 = adj16 + [N]
        for v in range(n):
            if (N >> v) & 1:
                adj17[v] |= 1 << n
        if omega(n + 1, adj17) == 2 and alpha(n + 1, adj17) == 5:
            found = adj17
            break
    if found:
        lines.append("n=17 H=5 witness=%s  (Clebsch + one vertex, triangle-free, alpha=5 verified in Python)"
                     % g6(17, found))
        # induced subgraphs give n = 14, 15 witnesses too (alpha stays 5: R(3,5)=14)
        for m in (14, 15):
            sub = found[:m]
            for i in range(m):
                sub[i] &= (1 << m) - 1
            assert omega(m, sub) == 2 and alpha(m, sub) == 5
            lines.append("n=%2d H=5 witness=%s  (induced subgraph of the n=17 witness, alpha=5 verified)"
                         % (m, g6(m, sub)))
    with open("certificates/h_witnesses.txt", "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
