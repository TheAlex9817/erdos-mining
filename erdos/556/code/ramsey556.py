#!/usr/bin/env python3
"""Erdos #556 -- three-colour Ramsey numbers of cycles.

R_3(C_n) = least N such that every 3-colouring of the edges of K_N has a
monochromatic copy of the n-cycle C_n.

R_3(C_n) > N  iff  there is a 3-colouring of E(K_N) in which every colour
class is C_n-free.

This module provides:
  * a CNF encoding of "there is such a 3-colouring of K_N",
  * an independent verifier of a colouring (brute force over vertex sets),
  * an exhaustive brute-force reference checker for very small N,
  * a CNF-vs-brute-force self test.

Conventions
-----------
Vertices 0..N-1.  An edge {i,j} has a single variable per colour,
x[e,c] with e = edge id and c in {0,1,2}.  The CNF contains

  (x[e,0] or x[e,1] or x[e,2])                     for every edge e,
  (not x[e1,c] or ... or not x[en,c])               for every n-cycle
                                                   (e1,...,en) and colour c.

It deliberately does NOT contain "at most one colour per edge" clauses.
This is sound for both answers:
  * UNSAT for the relaxation implies UNSAT for the exact problem;
  * from a model of the relaxation, choosing for each edge any one of its
    satisfied colours cannot create a monochromatic cycle that was not
    already present in the relaxation (each chosen edge keeps one of its
    colours), so a model yields a genuine colouring.
This is the standard "at least one colour" encoding trick and it keeps the
CNF much smaller.
"""

import itertools
import json
import sys


def edge_list(N):
    """All edges {i,j} of K_N in lexicographic order, plus index map."""
    edges = []
    index = {}
    for i in range(N):
        for j in range(i + 1, N):
            index[(i, j)] = len(edges)
            edges.append((i, j))
    return edges, index


def n_cycles(n, N):
    """Yield every n-cycle of K_N exactly once as a tuple of vertex tuples.

    Canonical form: the smallest vertex of the cycle comes first, and among
    the two orientations the one with second vertex smaller than the last
    vertex is kept.  Each yielded cycle is a tuple ((v0,v1),(v1,v2),...).
    """
    if n > N:
        return
    for S in itertools.combinations(range(N), n):
        first = S[0]
        rest = S[1:]
        for perm in itertools.permutations(rest):
            seq = (first,) + perm
            if seq[1] > seq[-1]:
                continue  # keep one orientation only
            yield tuple((seq[i], seq[(i + 1) % n]) for i in range(n))


def written_cycles(n, N):
    """Number of canonical n-cycles in K_N (for sanity checks)."""
    if n > N:
        return 0
    from math import comb
    return comb(N, n) * (n - 1) // 2


def write_cnf(N, n, path, extra_clauses=(), header_comment=None):
    """Write the CNF for "3-colouring of K_N with no monochromatic C_n"."""
    edges, index = edge_list(N)
    E = len(edges)
    nv = 3 * E

    def var(e, c):
        return 3 * e + c + 1  # 1-based DIMACS

    clauses = []

    # at least one colour per edge
    for e in range(E):
        clauses.append((var(e, 0), var(e, 1), var(e, 2)))

    # no monochromatic n-cycle
    for cyc in n_cycles(n, N):
        ids = [index[(min(a, b), max(a, b))] for (a, b) in cyc]
        for c in range(3):
            clauses.append(tuple(-var(e, c) for e in ids))

    clauses.extend(tuple(cl) for cl in extra_clauses)

    with open(path, "w", encoding="ascii") as f:
        if header_comment:
            for line in header_comment.splitlines():
                f.write("c %s\n" % line)
        f.write("c R_3(C_%d) > %d : 3-colouring of K_%d, no monochromatic C_%d\n"
                % (n, N, N, n))
        f.write("p cnf %d %d\n" % (nv, len(clauses)))
        for cl in clauses:
            f.write(" ".join(map(str, cl)) + " 0\n")
    return nv, len(clauses)


def symmetry_clauses(N, mode):
    """Sound symmetry-breaking clauses for the CNF of write_cnf.

    The problem is invariant under every permutation of the N vertices and
    every permutation of the 3 colours.  Each mode below picks a
    representative of each orbit, so the constrained CNF is satisfiable iff
    the original one is:

      sort   fix edge (0,1) to colour 0, and require the colour sequence
             of (0,1),(0,2),...,(0,N-1) to be non-decreasing (0...0 1...1
             2...2).  Sound: relabel colours so colour 0 is used, then
             permute vertices 1..N-1 to sort them by colour from vertex 0.
      fixed:r1,r2,r3
             fix the colours of the edges from vertex 0 to r1 reds, then
             r2 blues, then r3 greens (r1+r2+r3 = N-1).  Only sound as a
             complete case split over all partitions r1 >= r2 >= r3:
             every colouring is equivalent to one in exactly such a case,
             because colour and vertex permutations can sort the three
             neighbourhood sizes.  One run alone proves nothing global.

    Returns clauses as tuples of 1-based DIMACS literals.
    """
    def var(e, c):
        return 3 * e + c + 1

    out = []
    if mode == "none":
        return out
    if mode.startswith("fixed:"):
        r1, r2, r3 = (int(t) for t in mode.split(":")[1].split(","))
        assert r1 + r2 + r3 == N - 1 and r1 >= r2 >= r3 >= 0
        for i in range(1, N):
            if i <= r1:
                c = 0
            elif i <= r1 + r2:
                c = 1
            else:
                c = 2
            out.append((var(i - 1, c),))
        return out
    if mode == "sort":
        out.append((var(0, 0),))  # edge (0,1) is red
        for i in range(1, N):      # vertex i, edge (0,i) has id i-1
            for j in range(i + 1, N):
                ei, ej = i - 1, j - 1
                # not(colour(i)=1 and colour(j)=0), etc.
                out.append((-var(ei, 1), -var(ej, 0)))
                out.append((-var(ei, 2), -var(ej, 0)))
                out.append((-var(ei, 2), -var(ej, 1)))
        return out
    raise ValueError("unknown symmetry mode %r" % (mode,))


def read_cnf(path):
    nv = None
    clauses = []
    with open(path, "r", encoding="ascii") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("c"):
                continue
            if line.startswith("p"):
                _, _, a, b = line.split()
                nv, nc = int(a), int(b)
                continue
            lits = [int(x) for x in line.split()]
            assert lits and lits[-1] == 0
            clauses.append(tuple(lits[:-1]))
    return nv, clauses


def read_model(path):
    """Read a DIMACS model file (SAT solver output style: v ... 0)."""
    lits = []
    with open(path, "r", encoding="ascii") as f:
        for line in f:
            line = line.strip()
            if line.startswith("v"):
                for tok in line[1:].split():
                    v = int(tok)
                    if v != 0:
                        lits.append(v)
    return lits


def colouring_from_model(N, model_lits):
    """Decode a model into an N x N colour matrix (-1 = no edge)."""
    edges, _ = edge_list(N)
    true = set(l for l in model_lits if l > 0)
    mat = [[-1] * N for _ in range(N)]
    for e, (i, j) in enumerate(edges):
        cs = [c for c in range(3) if (3 * e + c + 1) in true]
        assert cs, "edge %s uncoloured in model" % ((i, j),)
        mat[i][j] = mat[j][i] = cs[0]
    return mat


def matrix_from_colour_classes(N, classes):
    """Build a colour matrix from three lists of edges."""
    mat = [[-1] * N for _ in range(N)]
    for c, cls in enumerate(classes):
        for (i, j) in cls:
            assert mat[i][j] == -1, "edge %s coloured twice" % ((i, j),)
            mat[i][j] = mat[j][i] = c
    return mat


def colour_classes(N, mat):
    """Inverse of matrix_from_colour_classes; checks every edge coloured."""
    cls = [[], [], []]
    for i in range(N):
        for j in range(i + 1, N):
            c = mat[i][j]
            assert c in (0, 1, 2), "edge %s not coloured" % ((i, j),)
            cls[c].append((i, j))
    # symmetry check
    for i in range(N):
        for j in range(N):
            if i != j:
                assert mat[i][j] == mat[j][i]
    return cls


def has_cycle_exact(n, N, edges):
    """Does the graph (V=range(N), edges) contain C_n as a subgraph?

    Brute force over vertex sets: for every n-subset S, check whether the
    induced graph has a Hamiltonian cycle on S (all cyclic orders).
    Independent of the DFS used by the C verifier.
    """
    adj = [[False] * N for _ in range(N)]
    for (i, j) in edges:
        adj[i][j] = adj[j][i] = True
    for S in itertools.combinations(range(N), n):
        first = S[0]
        rest = S[1:]
        for perm in itertools.permutations(rest):
            seq = (first,) + perm
            ok = True
            for k in range(n):
                if not adj[seq[k]][seq[(k + 1) % n]]:
                    ok = False
                    break
            if ok:
                return tuple(seq)
    return None


def verify_colouring(N, n, classes, verbose=True):
    """Check a 3-colouring: no colour class contains C_n.  Returns witness."""
    assert len(classes) == 3
    seen = set()
    for c in range(3):
        for (i, j) in classes[c]:
            e = (min(i, j), max(i, j))
            assert e not in seen, "edge %s coloured twice" % (e,)
            seen.add(e)
        assert len(set(map(lambda e: (min(e), max(e)), classes[c]))) == len(classes[c])
    assert len(seen) == N * (N - 1) // 2, "not all edges coloured"
    for c in range(3):
        cyc = has_cycle_exact(n, N, classes[c])
        if cyc is not None:
            if verbose:
                print("colour %d contains C_%d: %s" % (c, n, cyc))
            return ("monochromatic", c, cyc)
    return None


def brute_force_sat(N, n):
    """Exhaustive reference: exists 3-colouring of K_N with no mono C_n?"""
    edges, _ = edge_list(N)
    E = len(edges)
    for colours in itertools.product(range(3), repeat=E):
        classes = [[], [], []]
        for e, c in zip(edges, colours):
            classes[c].append(e)
        if verify_colouring(N, n, classes, verbose=False) is None:
            return colours
    return None


def _lits_to_classes(N, lits):
    """Turn a 'colours' tuple (one per edge) into classes."""
    edges, _ = edge_list(N)
    classes = [[], [], []]
    for e, c in zip(edges, lits):
        classes[c].append(e)
    return classes


def selftest(Nmax=5):
    """CNF vs exhaustive brute force for every n <= N <= Nmax."""
    from subprocess import run, PIPE
    import tempfile, os
    ok = True
    for N in range(3, Nmax + 1):
        for n in range(3, N + 1):
            ref = brute_force_sat(N, n)
            with tempfile.TemporaryDirectory() as td:
                cnf = os.path.join(td, "t.cnf")
                write_cnf(N, n, cnf)
                r = run(["cadical", "-q", cnf], stdout=PIPE, stderr=PIPE, text=True)
                sat = (r.returncode == 10)
                assert r.returncode in (10, 20), r
            agree = (bool(ref) == sat)
            ok = ok and agree
            print("N=%2d n=%2d brute=%-5s cnf=%-5s %s"
                  % (N, n, "SAT" if ref else "UNSAT",
                     "SAT" if sat else "UNSAT", "OK" if agree else "MISMATCH"))
    return ok


def load_colouring(path):
    """Read a colouring record written by write_colouring."""
    with open(path, "r", encoding="ascii") as f:
        rec = json.load(f)
    classes = [[tuple(e) for e in cls] for cls in rec["classes"]]
    return rec["N"], rec["n"], classes


def write_colouring(path, N, n, classes, note=""):
    rec = {
        "N": N,
        "n": n,
        "note": note,
        "classes": [[list(e) for e in cls] for cls in classes],
    }
    with open(path, "w", encoding="ascii") as f:
        json.dump(rec, f, indent=1)
        f.write("\n")


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "help"
    if cmd == "selftest":
        Nmax = int(argv[2]) if len(argv) > 2 else 5
        sys.exit(0 if selftest(Nmax) else 1)
    elif cmd == "cnf":
        N, n, path = int(argv[2]), int(argv[3]), argv[4]
        nv, nc = write_cnf(N, n, path)
        print("wrote %s: %d vars, %d clauses" % (path, nv, nc))
    elif cmd == "verify":
        N, n, classes = load_colouring(argv[2])
        w = verify_colouring(N, n, classes)
        if w:
            print("INVALID:", w)
            sys.exit(1)
        print("OK: no monochromatic C_%d in the 3-colouring of K_%d"
              % (n, N))
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv)
