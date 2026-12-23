#!/usr/bin/env python3
"""Independent verifier for pathnum certificates.

Reads lines produced by code/pathnum:
    <graph6> <mu> nodes=<N> [<path>;<path>;...]
where a path is a dash-separated vertex sequence, e.g. 0-3-2-1.

For every line it checks, using only this file's own graph6 decoder:
  * the graph6 string decodes to a simple graph;
  * every certified path is a simple path of that graph (no repeated vertex,
    each consecutive pair an edge);
  * the paths are edge-disjoint and together cover every edge;
  * the number of paths equals the reported mu.

It also recomputes elementary lower bounds and reports whether
mu equals the bound or exceeds it (mu > bound means the exact value
needed a genuine search, not just the bound).

Usage:  code/verify.py [--quiet] [--require-bound] < certificate-file
Exit code 0 iff every line verifies (and, with --require-bound,
mu <= ceil(n/2) for every graph).
"""
import sys

CEIL = lambda n: (n + 1) // 2


def parse_graph6(s):
    s = s.strip()
    if not s:
        raise ValueError("empty graph6")
    if s[0] == '>':
        raise ValueError("header line")
    n = ord(s[0]) - 63
    if not (1 <= n <= 62):
        raise ValueError(f"bad n in graph6 {s!r}")
    bits = []
    for ch in s[1:]:
        v = ord(ch) - 63
        if not (0 <= v <= 63):
            raise ValueError(f"bad char in graph6 {s!r}")
        for b in range(5, -1, -1):
            bits.append((v >> b) & 1)
    edges = []
    idx = 0
    for j in range(1, n):
        for i in range(j):
            if bits[idx]:
                edges.append((i, j))
            idx += 1
    return n, edges


def all_paths(n, edges):
    """All simple paths of G as edge bitmasks, each exactly once."""
    adj = [[] for _ in range(n)]
    for i, (u, vv) in enumerate(edges):
        adj[u].append((vv, i))
        adj[vv].append((u, i))
    out = set()

    def dfs(cur, visited, emask):
        for (w, ei) in adj[cur]:
            if (visited >> w) & 1:
                continue
            em = emask | (1 << ei)
            out.add(em)
            dfs(w, visited | (1 << w), em)

    for s in range(n):
        dfs(s, 1 << s, 0)
    return sorted(out)


def simple_lower_bound(n, edges):
    """max over components of (1, odd/2, ceil(m/(v-1))), summed."""
    if not edges:
        return 0
    adj = [[] for _ in range(n)]
    for i, (u, v) in enumerate(edges):
        adj[u].append((v, i))
        adj[v].append((u, i))
    comp = [-1] * n
    ncomp = 0
    for s in range(n):
        if comp[s] >= 0 or not adj[s]:
            continue
        stack = [s]
        comp[s] = ncomp
        while stack:
            v = stack.pop()
            for w, _ in adj[v]:
                if comp[w] < 0:
                    comp[w] = ncomp
                    stack.append(w)
        ncomp += 1
    deg = [len(adj[v]) for v in range(n)]
    m_c = [0] * ncomp
    v_c = [0] * ncomp
    o_c = [0] * ncomp
    d_c = [0] * ncomp
    for v in range(n):
        c = comp[v]
        if c >= 0:
            v_c[c] += 1
            d_c[c] = max(d_c[c], deg[v])
            if deg[v] % 2:
                o_c[c] += 1
    for (u, v) in edges:
        m_c[comp[u]] += 1
    lb = 0
    for c in range(ncomp):
        # a path decomposition of this component needs at least:
        #   o/2     paths (each path has two endpoints, odd vertices need them)
        #   ceil(D/2) paths (one path uses <= 2 edges at a vertex)
        #   ceil(m/(v-1)) paths (one path has <= v-1 edges)
        #   2 paths if Eulerian (a single path would be the whole graph and
        #     has exactly two odd vertices)
        lb_c = max(1, o_c[c] // 2, -(-d_c[c] // 2), -(-m_c[c] // (v_c[c] - 1)))
        if o_c[c] == 0:
            lb_c = max(lb_c, 2)
        lb += lb_c
    return lb


def check_decomposition(n, edges, paths):
    """paths: list of vertex lists. Returns (ok, reason)."""
    E = set(edges)
    used = set()
    for p in paths:
        if len(p) < 2:
            return False, f"path too short: {p}"
        if len(set(p)) != len(p):
            return False, f"repeated vertex in {p}"
        for a, b in zip(p, p[1:]):
            e = (min(a, b), max(a, b))
            if e not in E:
                return False, f"non-edge {e} in {p}"
            if e in used:
                return False, f"edge {e} reused in {p}"
            used.add(e)
    if used != E:
        return False, f"edges not covered: {sorted(E - used)[:5]}"
    return True, "ok"


def main():
    require_bound = "--require-bound" in sys.argv
    require_cert = "--require-cert" in sys.argv
    if require_bound:
        require_cert = True
    quiet = "--quiet" in sys.argv
    nlines = nbad = 0
    per_n = {}
    max_mu = {}
    exceed = {}
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        g6, mu_s = parts[0], parts[1]
        if mu_s == "FAIL":
            nbad += 1
            print(f"BAD {g6}: solver reported FAIL", file=sys.stderr)
            continue
        cert = parts[3] if len(parts) > 3 else ""
        if len(parts) > 2 and not parts[2].startswith("nodes="):
            raise SystemExit(f"bad line: {line}")
        mu = int(mu_s)
        n, edges = parse_graph6(g6)
        paths = []
        if cert:
            for p in cert.split(';'):
                paths.append([int(x) for x in p.split('-')])
        if cert or require_cert:
            ok, why = check_decomposition(n, edges, paths)
            if ok and len(paths) != mu:
                ok, why = False, f"mu={mu} but {len(paths)} paths certified"
        else:
            ok, why = True, "no certificate (skipped)"
        if require_bound and mu > CEIL(n):
            ok, why = False, f"mu={mu} > ceil({n}/2)={CEIL(n)}"
        nlines += 1
        per_n[n] = per_n.get(n, 0) + 1
        max_mu[n] = max(max_mu.get(n, -1), mu)
        lb = simple_lower_bound(n, edges)
        if mu > lb:
            exceed[n] = exceed.get(n, 0) + 1
        if not ok:
            nbad += 1
            print(f"BAD {g6} n={n}: {why}", file=sys.stderr)
    if not quiet:
        print(f"lines checked: {nlines}, failures: {nbad}")
        for n in sorted(per_n):
            print(f"  n={n}: {per_n[n]} graphs, max mu = {max_mu[n]}, "
                  f"ceil(n/2) = {CEIL(n)}, mu > simple bound: {exceed.get(n, 0)}")
    sys.exit(1 if nbad else 0)


if __name__ == "__main__":
    main()
