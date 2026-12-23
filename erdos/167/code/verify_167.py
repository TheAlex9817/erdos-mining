#!/usr/bin/env python3
"""Independent verifier for the Erdos #167 (Tuza) census.

Written deliberately differently from code/tuza_sweep.cpp:
  * graph6 is parsed through a bit string built with format(), not with
    16-bit adjacency words and an edge-index formula;
  * triangles are found by scanning all vertex triples (itertools.combinations)
    instead of common-neighbour bitmasks;
  * exact nu and tau are memoized definition-level recursions over tuples of
    triangles (a packing recursion that partitions on the first triangle, and
    a cover recursion that branches on the three edges of an uncovered
    triangle), not branch-and-bound with greedy bounds.

Modes
  exact --max-n N        read graph6 on stdin, print per-order aggregates in
                         the same format as the C++ `exact` mode so the two
                         outputs can be diffed.
  certs --file F         verify every certificate record
                         `<graph6> P=<u v w;...> C=<u v;...>` in F:
                         P is a set of edge-disjoint triangles, C is a set of
                         edges meeting every triangle, |C| <= 2|P|.
  exact-list --file F    compute exact (nu, tau) for every graph6 in F and
                         check tau <= 2 nu; prints each graph that attains
                         tau = 2 nu.

The FNV-1a-64 stream fingerprint uses the same constants as the C++ program
(offset basis 1469598103934665603, prime 1099511628211) over the graph6 bytes
without the trailing newline.
"""

import argparse
import itertools
import re
import sys
from functools import lru_cache

FNV_OFFSET = 1469598103934665603
FNV_PRIME = 1099511628211
MASK64 = (1 << 64) - 1


def parse_graph6(s):
    """Return (n, edge set) for one graph6 string."""
    n = ord(s[0]) - 63
    assert 0 <= n <= 62, "multi-byte n not supported"
    nbits = n * (n - 1) // 2
    nbytes = (nbits + 5) // 6
    assert len(s) >= 1 + nbytes, "truncated graph6"
    bits = "".join(format(ord(ch) - 63, "06b") for ch in s[1:1 + nbytes])
    edges = set()
    k = 0
    # graph6 bit order: upper triangle, column by column (j outer, i inner)
    for j in range(1, n):
        for i in range(j):
            if bits[k] == "1":
                edges.add((i, j))
            k += 1
    return n, edges


def encode_graph6(n, edges):
    """Inverse of parse_graph6 (same bit order), for building controls."""
    edges = set(edges)
    bits = "".join(
        "1" if (i, j) in edges else "0" for j in range(1, n) for i in range(j)
    )
    bits += "0" * (-len(bits) % 6)
    return chr(n + 63) + "".join(
        chr(int(bits[k:k + 6], 2) + 63) for k in range(0, len(bits), 6)
    )


def triangles(n, edges):
    """All triangles as triples of sorted vertex pairs, by triple scan."""
    tris = []
    for a, b, c in itertools.combinations(range(n), 3):
        E = ((a, b), (a, c), (b, c))
        if all(e in edges for e in E):
            tris.append(E)
    return tris


def nu_exact(tris):
    """Exact maximum edge-disjoint triangle packing (definition-level)."""
    tris = tuple(tris)

    @lru_cache(maxsize=None)
    def rec(rem):
        if not rem:
            return 0
        t = tris[rem[0]]
        rest = rem[1:]
        best = rec(rest)
        disj = tuple(i for i in rest if set(tris[i]).isdisjoint(t))
        best = max(best, 1 + rec(disj))
        return best

    return rec(tuple(range(len(tris))))


def tau_exact(tris):
    """Exact minimum edge set meeting every triangle (definition-level)."""
    tris = tuple(tris)

    @lru_cache(maxsize=None)
    def rec(rem):
        if not rem:
            return 0
        t = tris[rem[0]]
        return 1 + min(
            rec(tuple(i for i in rem if e not in tris[i])) for e in t
        )

    return rec(tuple(range(len(tris))))


def fnv_update(h, s):
    for byte in s.encode():
        h ^= byte
        h = (h * FNV_PRIME) & MASK64
    return h


def cmd_exact(args):
    hist = {}
    stats = {}
    cur_n = None
    graphs = 0
    tri_free = 0
    max_d = None
    min_d = None
    max_nu = 0
    max_tau = 0
    extremal = 0
    h = FNV_OFFSET

    def flush(n):
        if n is None or graphs == 0:
            return
        print(
            '{"mode":"exact","n":%d,"graphs":%d,"triangle_free":%d'
            ',"max_tau_minus_2nu":%d,"min_tau_minus_2nu":%d'
            ',"max_nu":%d,"max_tau":%d,"extremal_tau_eq_2nu":%d'
            ',"fnv64":"0x%016x"}'
            % (n, graphs, tri_free, max_d, min_d, max_nu, max_tau, extremal, h),
            flush=True,
        )
        for (nu, tau), cnt in sorted(hist.items()):
            print("  hist n=%d nu=%d tau=%d count=%d" % (n, nu, tau, cnt), flush=True)

    for line in sys.stdin:
        s = line.strip()
        if not s:
            continue
        n, edges = parse_graph6(s)
        if n > args.max_n:
            continue
        if cur_n is not None and n != cur_n:
            flush(cur_n)
            hist.clear()
            graphs = tri_free = extremal = 0
            max_d = min_d = None
            max_nu = max_tau = 0
            h = FNV_OFFSET
        cur_n = n
        h = fnv_update(h, s)
        graphs += 1
        tris = triangles(n, edges)
        if not tris:
            tri_free += 1
            d = 0
            nu = tau = 0
        else:
            nu = nu_exact(tris)
            tau = tau_exact(tris)
            d = tau - 2 * nu
        max_d = d if max_d is None else max(max_d, d)
        min_d = d if min_d is None else min(min_d, d)
        max_nu = max(max_nu, nu)
        max_tau = max(max_tau, tau)
        if nu > 0 and tau == 2 * nu:
            extremal += 1
        hist[(nu, tau)] = hist.get((nu, tau), 0) + 1
    flush(cur_n)


CERT_RE = re.compile(r"^(\S+) P=(.*) C=(.*)$")


def read_cert_file(path):
    for line in open(path):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        m = CERT_RE.match(line)
        assert m, line
        yield m.group(1), m.group(2), m.group(3)


def parse_tri_field(field):
    out = []
    if not field:
        return out
    for item in field.split(";"):
        vs = tuple(sorted(int(x) for x in item.split()))
        assert len(vs) == 3, item
        out.append(vs)
    return out


def parse_edge_field(field):
    out = []
    if not field:
        return out
    for item in field.split(";"):
        e = tuple(sorted(int(x) for x in item.split()))
        assert len(e) == 2, item
        out.append(e)
    return out


def check_cert(g6, p_field, c_field):
    n, edges = parse_graph6(g6)
    tris = set(frozenset(t) for t in triangles(n, edges))
    P = parse_tri_field(p_field)
    C = parse_edge_field(c_field)
    used = set()
    for tri in P:
        es = list(itertools.combinations(tri, 2))
        assert all(e in edges for e in es), ("not a triangle", g6, tri)
        assert used.isdisjoint(es), ("P not edge-disjoint", g6, tri)
        used |= set(es)
    cset = set()
    for e in C:
        assert e in edges, ("C has non-edge", g6, e)
        assert e not in cset, ("C repeats an edge", g6, e)
        cset.add(e)
    for t in tris:
        assert cset.intersection(t), ("C misses a triangle", g6, sorted(t))
    assert len(cset) <= 2 * len(P), ("|C| > 2|P|", g6, len(cset), len(P))
    return len(P), len(cset)


def cmd_certs(args):
    count = 0
    for g6, p_field, c_field in read_cert_file(args.file):
        check_cert(g6, p_field, c_field)
        count += 1
    print("certs verified: %d" % count)


def cmd_exact_list(args):
    count = 0
    extremal = 0
    for line in open(args.file):
        s = line.split()[0]
        if not s or s.startswith("#"):
            continue
        n, edges = parse_graph6(s)
        tris = triangles(n, edges)
        if not tris:
            nu = tau = 0
        else:
            nu = nu_exact(tris)
            tau = tau_exact(tris)
        assert tau <= 2 * nu, ("counterexample", s, nu, tau)
        count += 1
        if nu > 0 and tau == 2 * nu:
            extremal += 1
            print("%s nu=%d tau=%d" % (s, nu, tau))
    print("graphs exact-checked: %d, extremal: %d" % (count, extremal))


def brute_nu(tris):
    """Maximum edge-disjoint packing by exhaustive subset search."""
    best = 0
    n = len(tris)
    for r in range(n, 0, -1):
        if r <= best:
            break
        for comb in itertools.combinations(range(n), r):
            used = set()
            ok = True
            for i in comb:
                t = set(tris[i])
                if used & t:
                    ok = False
                    break
                used |= t
            if ok:
                best = r
                break
    return best


def brute_tau(n, edges, tris):
    """Minimum triangle edge cover by exhaustive edge-subset search."""
    elist = sorted(edges)
    for r in range(len(elist) + 1):
        for comb in itertools.combinations(elist, r):
            c = set(comb)
            if all(c.intersection(t) for t in tris):
                return r
    return 0


def cmd_nauty_check(args):
    """Cross-check the graph6 parser against nauty's own showg decoder."""
    import subprocess

    n = args.n
    graphs = subprocess.run(["geng", "-q", str(n)], capture_output=True, text=True)
    assert graphs.returncode == 0
    count = 0
    for g6 in graphs.stdout.split():
        out = subprocess.run(["showg", "-q"], input=g6 + "\n", capture_output=True,
                             text=True)
        assert out.returncode == 0, (g6, out.stderr)
        ref_edges = set()
        for line in out.stdout.splitlines():
            if ":" not in line:
                continue
            left, right = line.split(":", 1)
            u = int(left.strip())
            for tok in right.replace(";", " ").split():
                v = int(tok)
                if u < v:
                    ref_edges.add((u, v))
        nn, edges = parse_graph6(g6)
        assert nn == n and edges == ref_edges, (g6, sorted(edges), sorted(ref_edges))
        count += 1
    print("graph6 parser agrees with nauty showg on all %d graphs of order %d"
          % (count, n))


def cmd_selftest(args):
    """Brute-force controls plus certificate-corruption controls."""
    import subprocess

    checked = 0
    for n in range(1, 6):
        out = subprocess.run(["geng", "-q", str(n)], capture_output=True, text=True)
        assert out.returncode == 0
        for g6 in out.stdout.split():
            nn, edges = parse_graph6(g6)
            tris = triangles(nn, edges)
            if not tris:
                assert nu_exact(tris) == 0 and tau_exact(tris) == 0
            else:
                bn = brute_nu(tris)
                bt = brute_tau(nn, edges, tris)
                assert nu_exact(tris) == bn, (g6, nu_exact(tris), bn)
                assert tau_exact(tris) == bt, (g6, tau_exact(tris), bt)
                assert bt <= 2 * bn, ("Tuza fails", g6)
            checked += 1
    print("brute-force agreement on %d graphs (n <= 5)" % checked)

    # controls: K4 and K5 are the known tight examples (tau = 2 nu)
    for g6, want in [("C~", (1, 2)), ("D~{", (2, 4))]:
        nn, edges = parse_graph6(g6)
        tris = triangles(nn, edges)
        got = (nu_exact(tris), tau_exact(tris))
        assert got == want, (g6, got, want)
    print("known tight examples K4, K5 reproduce tau = 2 nu")

    # classical control: tau(K_n) = C(n,2) - floor(n^2/4) (Mantel)
    import math
    for n in range(3, 10):
        edges = set(itertools.combinations(range(n), 2))
        tris = triangles(n, edges)
        m = n * (n - 1) // 2
        assert tau_exact(tris) == m - (n * n) // 4, n
        assert nu_exact(tris) <= tau_exact(tris)
    print("tau(K_n) = C(n,2) - floor(n^2/4) for n = 3..9 (Mantel control)")

    # negative controls: corrupted certificates must be rejected
    # two triangles sharing vertex 0: {0,1,2} and {0,3,4}
    ctrl_g6 = encode_graph6(
        5, {(0, 1), (0, 2), (1, 2), (0, 3), (0, 4), (3, 4)}
    )
    good = ctrl_g6 + " P=0 1 2;0 3 4 C=0 1;0 3"
    check_cert(*next(iter(read_cert_file_lines([good]))))
    bad_cases = [
        ctrl_g6 + " P=0 1 2;0 3 4 C=0 1",          # misses triangle 0 3 4
        ctrl_g6 + " P=0 1 2;0 1 3 C=0 1;0 3",      # P shares edge 0 1
        ctrl_g6 + " P=0 1 2;0 3 4 C=0 1;0 3;0 3",  # repeated cover edge
        ctrl_g6 + " P=0 1 2;0 9 4 C=0 1;0 3",      # not a triangle
        ctrl_g6 + " P=0 1 2 C=0 1;0 3;1 3;2 3",    # |C| = 4 > 2|P|
    ]
    for line in bad_cases:
        g6, p_field, c_field = next(iter(read_cert_file_lines([line])))
        try:
            check_cert(g6, p_field, c_field)
        except AssertionError:
            continue
        raise SystemExit("corrupt certificate accepted: " + line)
    print("%d corrupted certificates rejected, valid control accepted"
          % len(bad_cases))


def read_cert_file_lines(lines):
    for line in lines:
        m = CERT_RE.match(line.strip())
        assert m, line
        yield m.group(1), m.group(2), m.group(3)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("exact")
    p.add_argument("--max-n", type=int, default=9)
    p.set_defaults(func=cmd_exact)
    p = sub.add_parser("certs")
    p.add_argument("--file", required=True)
    p.set_defaults(func=cmd_certs)
    p = sub.add_parser("exact-list")
    p.add_argument("--file", required=True)
    p.set_defaults(func=cmd_exact_list)
    p = sub.add_parser("nauty-check")
    p.add_argument("--n", type=int, default=6)
    p.set_defaults(func=cmd_nauty_check)
    p = sub.add_parser("selftest")
    p.set_defaults(func=cmd_selftest)
    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
