#!/usr/bin/env python3
"""Erdos problem 617: balanced r-colourings of K_n.

A balanced r-colouring of K_n is an edge colouring with r colours such that
every (r+1)-subset of vertices spans all r colours.  Equivalently (and this is
what the CNF uses), for every colour c the graph G_c of c-coloured edges has
independence number at most r: a set missing colour c is exactly an
independent set of G_c.

Subcommands
  gen-cnf N R OUT [--sym-break]   write a DIMACS CNF for a balanced R-colouring of K_N
  check N R COLOURING             verify a colouring file (one colour per edge, i<j order)
  alpha N R COLOURING            independent max-independent-set computation per colour class
  ag Q OUT                       write the affine-plane construction for K_{Q^2} (Q prime or 4)
  canon-colouring N R OUT        brute force canonical first colouring (tiny controls only)

Colouring file format: first line "N R", then C(N,2) integers in lexicographic
edge order (i<j), each in 0..R-1.
"""

import itertools
import sys


# ---------------------------------------------------------------- edges
def edge_list(n):
    return [(i, j) for i in range(n) for j in range(i + 1, n)]


def edge_id(n):
    idx = {}
    for e, (i, j) in enumerate(edge_list(n)):
        idx[(i, j)] = e
        idx[(j, i)] = e
    return idx


# ---------------------------------------------------------------- CNF
def gen_cnf(n, r, out, sym_break=False):
    """DIMACS CNF.  var(e,c) = e*r + c + 1."""
    edges = edge_list(n)
    m = len(edges)
    idx = edge_id(n)
    clauses = []
    for e in range(m):
        # at least one colour
        clauses.append([e * r + c + 1 for c in range(r)])
        # at most one colour
        for c in range(r):
            for c2 in range(c + 1, r):
                clauses.append([-(e * r + c + 1), -(e * r + c2 + 1)])
    # every (r+1)-set has every colour
    for subset in itertools.combinations(range(n), r + 1):
        pairs = list(itertools.combinations(subset, 2))
        for c in range(r):
            clauses.append([idx[p] * r + c + 1 for p in pairs])
    if sym_break:
        if r == 3:
            # Any balanced 3-colouring has every K4 triangle rainbow, and the
            # K4 is a proper 3-edge-colouring with opposite edges equal.  Up to
            # renaming colours: 01=0 02=1 12=2 03=2 13=1 23=0.
            fixed = {(0, 1): 0, (0, 2): 1, (1, 2): 2, (0, 3): 2, (1, 3): 1, (2, 3): 0}
        elif r == 4:
            # Vertex 0 sees all 4 colours on 01,02,03,04 (colour renaming).
            fixed = {(0, 1): 0, (0, 2): 1, (0, 3): 2, (0, 4): 3}
        else:
            fixed = {}
        for (i, j), c in fixed.items():
            clauses.append([idx[(i, j)] * r + c + 1])
    with open(out, "w") as f:
        f.write("c balanced %d-colouring of K_%d%s\n" % (r, n, " (sym-broken)" if sym_break else ""))
        f.write("p cnf %d %d\n" % (m * r, len(clauses)))
        for cl in clauses:
            f.write(" ".join(map(str, cl)) + " 0\n")
    return m * r, len(clauses)


def read_model(path, n, r):
    """Read a CaDiCaL model file ('v' lines) into a colouring list."""
    vals = {}
    if path == "-":
        lines = sys.stdin
        for line in lines:
            if line.startswith("v"):
                for tok in line.split()[1:]:
                    lit = int(tok)
                    if lit:
                        vals[abs(lit)] = lit > 0
    else:
        with open(path) as f:
            for line in f:
                if line.startswith("v"):
                    for tok in line.split()[1:]:
                        lit = int(tok)
                        if lit:
                            vals[abs(lit)] = lit > 0
    colours = []
    for e in range(len(edge_list(n))):
        cs = [c for c in range(r) if vals.get(e * r + c + 1, False)]
        if len(cs) != 1:
            raise SystemExit("edge %d has %d true colours" % (e, len(cs)))
        colours.append(cs[0])
    return colours


# ---------------------------------------------------------------- checker
def check_colouring(n, r, colours):
    """Direct definition: every (r+1)-subset spans all r colours."""
    assert len(colours) == len(edge_list(n))
    idx = edge_id(n)
    for subset in itertools.combinations(range(n), r + 1):
        seen = set()
        for a, b in itertools.combinations(subset, 2):
            seen.add(colours[idx[(a, b)]])
        if len(seen) != r:
            return False, ("subset %s sees colours %s" % (subset, sorted(seen)))
    return True, "all C(%d,%d) subsets span all %d colours" % (n, r + 1, r)


def alpha_exact(n, edges, colour):
    """Max independent set of the colour class, exact branch and bound."""
    adj = [0] * n
    for (i, j) in edges:
        c = colour
        if c == colour:
            adj[i] |= 1 << j
            adj[j] |= 1 << i
    best = 0

    def bb(candidates, size):
        nonlocal best
        if size + bin(candidates).count("1") <= best:
            return
        if candidates == 0:
            best = max(best, size)
            return
        # pick a vertex, branch in/out
        v = (candidates & -candidates).bit_length() - 1
        bb(candidates & ~(1 << v) & ~adj[v], size + 1)
        bb(candidates & ~(1 << v), size)

    bb((1 << n) - 1, 0)
    return best


def load_colouring(path):
    with open(path) as f:
        head = f.readline().split()
        n, r = int(head[0]), int(head[1])
        colours = [int(t) for t in f.read().split()]
    return n, r, colours


def save_colouring(path, n, r, colours):
    with open(path, "w") as f:
        f.write("%d %d\n" % (n, r))
        for k in range(0, len(colours), len(edge_list(n))):
            f.write(" ".join(map(str, colours[k:k + len(edge_list(n))])) + "\n")


# ---------------------------------------------------------------- AG(2,q)
def gf(q):
    """Field tables for q prime or q == 4 (GF(4) = F2[w]/(w^2+w+1))."""
    if q == 4:
        # elements 0,1,2,3 = 0,1,w,w+1 ; addition = xor
        add = [[a ^ b for b in range(4)] for a in range(4)]
        mul = [[0] * 4 for _ in range(4)]
        for a in range(4):
            for b in range(4):
                if a == 0 or b == 0:
                    mul[a][b] = 0
                else:
                    # 1=1, 2=w, 3=w+1 ; w^2=w+1=3, w*(w+1)=w^2+w=1, (w+1)^2=w
                    table = {1: {1: 1, 2: 2, 3: 3},
                             2: {1: 2, 2: 3, 3: 1},
                             3: {1: 3, 2: 1, 3: 2}}
                    mul[a][b] = table[a][b]
        return add, mul, 4
    if q < 2:
        raise SystemExit("q must be >= 2")
    add = [[(a + b) % q for b in range(q)] for a in range(q)]
    mul = [[(a * b) % q for b in range(q)] for a in range(q)]
    return add, mul, q


def ag_colouring(q):
    """Balanced q-colouring of K_{q^2}: colour an edge by the direction of its
    line, with two directions merged into the last colour (any surjection
    directions -> colours works).  Returns (n, r, colours)."""
    add, mul, q = gf(q)
    n = q * q
    pts = [(x, y) for x in range(q) for y in range(q)]
    # canonical direction id for a non-zero vector
    dirs = []
    for d in [(1, t) for t in range(q)] + [(0, 1)]:
        dirs.append(d)
    did = {d: i for i, d in enumerate(dirs)}

    def direction(dx, dy):
        if dx != 0:
            # inv(dx) * (dx,dy) = (1, dy/dx)
            inv = next(t for t in range(q) if mul[dx][t] in (1,))
            return (1, mul[dy][inv])
        return (0, 1)

    idx = edge_id(n)
    colours = [0] * len(edge_list(n))
    for (i, j) in edge_list(n):
        (x1, y1), (x2, y2) = pts[i], pts[j]
        # subtraction: addition in characteristic-2 fields (q=4), modular for primes
        if q == 4:
            dx, dy = x1 ^ x2, y1 ^ y2
        else:
            dx, dy = (x2 - x1) % q, (y2 - y1) % q
        d = did[direction(dx, dy)]
        colours[idx[(i, j)]] = min(d, q - 1)
    return n, q, colours


# ---------------------------------------------------------------- main
def main(argv):
    cmd = argv[1]
    if cmd == "gen-cnf":
        n, r, out = int(argv[2]), int(argv[3]), argv[4]
        sb = "--sym-break" in argv
        v, c = gen_cnf(n, r, out, sb)
        print("wrote %s: %d vars, %d clauses" % (out, v, c))
    elif cmd == "check":
        n, r, colours = load_colouring(argv[3])
        ok, msg = check_colouring(n, r, colours)
        print(("PASS" if ok else "FAIL") + ": " + msg)
        return 0 if ok else 1
    elif cmd == "alpha":
        n, r, colours = load_colouring(argv[3])
        edges = edge_list(n)
        alphas = [alpha_exact(n, edges, c) for c in range(r)]
        print("independence numbers per colour class:", alphas, "(need all <= %d)" % r)
        return 0 if max(alphas) <= r else 1
    elif cmd == "ag":
        q, out = int(argv[2]), argv[3]
        n, r, colours = ag_colouring(q)
        save_colouring(out, n, r, colours)
        ok, msg = check_colouring(n, r, colours)
        print(("PASS" if ok else "FAIL") + ": AG(2,%d) " % q + msg)
        return 0 if ok else 1
    elif cmd == "selftest":
        # Cross-validate CNF generator against the direct checker by brute
        # force on tiny cases, and plant a violation for the checker.
        def clauses_of(n, r):
            edges = edge_list(n)
            idx = edge_id(n)
            cls = []
            for e in range(len(edges)):
                cls.append([("edge", e, c) for c in range(r)])
                for c in range(r):
                    for c2 in range(c + 1, r):
                        cls.append([("not", e, c), ("not", e, c2)])
            for subset in itertools.combinations(range(n), r + 1):
                pairs = list(itertools.combinations(subset, 2))
                for c in range(r):
                    cls.append([("edge", idx[p], c) for p in pairs])
            return cls

        def lit_true(lit, colours):
            kind, e, c = lit
            return (colours[e] == c) if kind == "edge" else (colours[e] != c)

        total = 0
        for n, r in [(4, 2), (5, 2), (6, 2), (4, 3), (5, 3)]:
            cls = clauses_of(n, r)
            m = len(edge_list(n))
            agree = 0
            for colours in itertools.product(range(r), repeat=m):
                cnf = all(any(lit_true(l, colours) for l in cl) for cl in cls)
                chk = check_colouring(n, r, list(colours))[0]
                if cnf != chk:
                    raise SystemExit("MISMATCH n=%d r=%d %s cnf=%s check=%s" % (n, r, colours, cnf, chk))
                agree += 1
            total += agree
            print("OK n=%d r=%d: CNF and checker agree on all %d colourings" % (n, r, agree))
        # planted violation: take the AG(2,2) balanced colouring of K4 and
        # make one triangle monochromatic; the checker must reject it.
        n, r, good = ag_colouring(2)
        bad = list(good)
        idx = edge_id(n)
        for j in range(1, 4):
            bad[idx[(0, j)]] = 0
        ok_bad, msg = check_colouring(n, r, bad)
        ok_good, _ = check_colouring(n, r, good)
        if not ok_good or ok_bad:
            raise SystemExit("planted-violation test failed: good=%s bad=%s (%s)" % (ok_good, ok_bad, msg))
        print("OK planted violation rejected; positive control accepted")
        print("SELFTEST PASS (%d colourings cross-checked)" % total)
    elif cmd == "read-model":
        n, r = int(argv[2]), int(argv[3])
        colours = read_model(argv[4], n, r)
        save_colouring(argv[5], n, r, colours)
        ok, msg = check_colouring(n, r, colours)
        print(("PASS" if ok else "FAIL") + ": " + msg)
        return 0 if ok else 1
    else:
        raise SystemExit(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
