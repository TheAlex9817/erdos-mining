#!/usr/bin/env python3
"""Independent Python reference for the quantities used in erdos/151.

Everything here is deliberately brute force and shares no code with the C
programs:

  tau(G)   minimum vertex set hitting every maximal clique of size >= 2
           (by enumerating vertex subsets in increasing size)
  alpha(G) largest independent set (by enumerating vertex subsets)
  H(n)     least alpha over triangle-free n-vertex graphs

Modes
-----
  --check FILE        verify "g6 tau alpha omega" lines produced by code/inv.c
  --deep H FILE       read graph6 graphs (one per line) and count those with
                      tau(G) >= n - H + 1; must match code/deepsearch level n
  --hcheck FILE       read triangle-free graph6 graphs, print min alpha
"""
import sys


def parse_g6(s):
    s = s.strip()
    vals = [ord(c) - 63 for c in s]
    if vals[0] == 63:
        n = (vals[1] << 12) | (vals[2] << 6) | vals[3]
        data = vals[4:]
    else:
        n = vals[0]
        data = vals[1:]
    bits = []
    for x in data:
        for i in range(5, -1, -1):
            bits.append((x >> i) & 1)
    adj = [0] * n
    k = 0
    for j in range(1, n):
        for i in range(j):
            if bits[k]:
                adj[i] |= 1 << j
                adj[j] |= 1 << i
            k += 1
    return n, adj


def maximal_cliques(n, adj):
    out = []
    for S in range(1, 1 << n):
        if bin(S).count("1") < 2:
            continue
        vs = [v for v in range(n) if (S >> v) & 1]
        if not all(adj[u] >> v & 1 for i, u in enumerate(vs) for v in vs[i + 1:]):
            continue
        if any(all(adj[w] >> v & 1 for v in vs) for w in range(n) if not (S >> w) & 1):
            continue
        out.append(S)
    return out


def tau(n, adj):
    cl = maximal_cliques(n, adj)
    for k in range(n + 1):
        for T in range(1 << n):
            if bin(T).count("1") != k:
                continue
            if all(T & C for C in cl):
                return k
    return 0


def alpha(n, adj):
    best = 0
    for S in range(1 << n):
        c = bin(S).count("1")
        if c <= best:
            continue
        vs = [v for v in range(n) if (S >> v) & 1]
        if all(not (adj[u] >> v & 1) for i, u in enumerate(vs) for v in vs[i + 1:]):
            best = c
    return best


def omega(n, adj):
    comp = [((1 << n) - 1) & ~adj[v] & ~(1 << v) for v in range(n)]
    return alpha(n, comp)


def main():
    mode = sys.argv[1]
    if mode == "--check":
        bad = 0
        tot = 0
        for line in open(sys.argv[2]):
            f = line.split()
            if not f or f[0].startswith(">"):
                continue
            n, adj = parse_g6(f[0])
            t, a, o = tau(n, adj), alpha(n, adj), omega(n, adj)
            tot += 1
            if (t, a, o) != (int(f[1]), int(f[2]), int(f[3])):
                bad += 1
                print("MISMATCH", f, "python", t, a, o)
        print("checked %d graphs, %d mismatches" % (tot, bad))
        return 1 if bad else 0
    if mode == "--deep":
        H = int(sys.argv[2])
        cnt = surv = 0
        for line in open(sys.argv[3]):
            if line.startswith(">") or not line.strip():
                continue
            n, adj = parse_g6(line)
            cnt += 1
            if tau(n, adj) >= n - H + 1:
                surv += 1
        print("H=%d total=%d survivors=%d" % (H, cnt, surv))
        return 0
    if mode == "--cert":
        # extremal certificate lines: "g6 tau=T omega=W triangle_free=F"
        tot = bad = 0
        tri = 0
        for line in open(sys.argv[2]):
            f = line.split()
            if not f:
                continue
            n, adj = parse_g6(f[0])
            t = tau(n, adj)
            o = omega(n, adj)
            a = alpha(n, adj)
            want_t = int(f[1].split("=")[1])
            want_o = int(f[2].split("=")[1])
            want_tf = int(f[3].split("=")[1])
            tot += 1
            if want_tf:
                tri += 1
            ok = t == want_t and o == want_o and (o >= 3) == (want_tf == 0)
            if want_tf:
                ok = ok and t == n - a
            if not ok:
                bad += 1
                print("MISMATCH", line.strip(), "python", t, a, o)
        print("certificates: %d graphs, %d triangle-free, %d mismatches" % (tot, tri, bad))
        return 1 if bad else 0
    if mode == "--witness":
        # "n= 3 H=2 witness=BO  (...)" lines
        tot = bad = 0
        for line in open(sys.argv[2]):
            if "witness=" not in line:
                continue
            hh = int(line.split("H=")[1].split()[0])
            w = line.split("witness=")[1].split()[0]
            n, adj = parse_g6(w)
            tot += 1
            if omega(n, adj) != 2 or alpha(n, adj) != hh:
                bad += 1
                print("MISMATCH", line.strip())
        print("witnesses: %d graphs, %d mismatches" % (tot, bad))
        return 1 if bad else 0
    if mode == "--hcheck":
        mn = None
        cnt = 0
        for line in open(sys.argv[2]):
            if line.startswith(">") or not line.strip():
                continue
            n, adj = parse_g6(line)
            cnt += 1
            a = alpha(n, adj)
            mn = a if mn is None else min(mn, a)
        print("triangle-free graphs=%d min_alpha=%d" % (cnt, mn))
        return 0
    print("unknown mode", mode)
    return 2


if __name__ == "__main__":
    sys.exit(main())
