#!/usr/bin/env python3
"""Exact finite checks for R(C_k, K_n) -- Erdos problem 551.

R(C_k,K_n) is the least N such that every graph on N vertices contains a
C_k or has an independent set of size n (= a K_n in the complement).  So
R(C_k,K_n) > N iff some graph on N vertices has no C_k and alpha < n.

Pure Python (no third-party imports).  This file provides

  * a CNF encoding of "is there a graph on N vertices with no C_k and with
    independence number < n?",
  * an independent graph verifier (DFS for C_k, exhaustive subsets for the
    independent set),
  * an exhaustive self-test that compares the CNF semantics with the verifier
    on every graph on up to 6 vertices.

Commands:
  cnf N k n out.cnf           write the DIMACS CNF
  cycles N k                 count the C_k clauses (one per undirected k-cycle)
  verify N k n edges.json    verify a graph given as a JSON list of edges
  witness N k n edges.json out.json
                             verify and write a canonical witness record
  selftest [maxN]            exhaustive CNF-vs-verifier check, default maxN=6
"""

import argparse
import hashlib
import itertools
import json
import sys


# --------------------------------------------------------------------------
# CNF encoding
# --------------------------------------------------------------------------

def edge_var_map(N):
    """Variable 1..C(N,2) for each unordered pair i<j."""
    m = {}
    v = 1
    for i in range(N):
        for j in range(i + 1, N):
            m[(i, j)] = v
            v += 1
    return m


def cycle_reps(N, k):
    """One representative per undirected simple k-cycle on N vertices.

    A representative is a tuple (v0,...,v_{k-1}) with v0 = min(cycle) and
    v1 < v_{k-1}; the cycle edges are consecutive pairs including last-first.
    """
    if k < 3 or k > N:
        return
    for comb in itertools.combinations(range(N), k):
        v0 = comb[0]
        for perm in itertools.permutations(comb[1:]):
            if perm[0] < perm[-1]:
                yield (v0,) + perm


def cnf_clauses(N, k, n):
    """Clauses of the formula: no C_k and no independent n-set (alpha < n).

    Variable (i,j), i<j, is true iff {i,j} is an edge.
    A C_k clause is (not e) for each edge of the cycle; an independent-set
    clause is (e) over all pairs of the n-subset (at least one edge).
    """
    ev = edge_var_map(N)
    clauses = []
    for cyc in cycle_reps(N, k):
        lits = []
        for a, b in zip(cyc, cyc[1:] + cyc[:1]):
            lits.append(-ev[(a, b) if a < b else (b, a)])
        clauses.append(lits)
    for sub in itertools.combinations(range(N), n):
        clauses.append([ev[(a, b)] for a, b in itertools.combinations(sub, 2)])
    return ev, clauses


def write_dimacs(path, N, k, n):
    ev, clauses = cnf_clauses(N, k, n)
    with open(path, "w", encoding="ascii") as f:
        f.write(f"c exists graph on {N} vertices with no C{k} and alpha < {n}\n")
        f.write(f"p cnf {len(ev)} {len(clauses)}\n")
        for c in clauses:
            f.write(" ".join(map(str, c)) + " 0\n")
    return len(ev), len(clauses)


# --------------------------------------------------------------------------
# Independent graph verification
# --------------------------------------------------------------------------

def adj_from_edges(N, edges):
    adj = [[False] * N for _ in range(N)]
    seen = set()
    for e in edges:
        a, b = int(e[0]), int(e[1])
        if not (0 <= a < b < N):
            raise SystemExit(f"bad edge {e} for N={N}")
        if (a, b) in seen:
            raise SystemExit(f"repeated edge {e}")
        seen.add((a, b))
        adj[a][b] = adj[b][a] = True
    return adj


def find_cycle(adj, k):
    """Return one simple k-cycle as a vertex list, or None.

    DFS that starts every cycle at its minimum vertex, so each cycle is
    considered exactly from that start (no rotation duplicates).
    """
    N = len(adj)
    found = [None]

    def dfs(s, path, visited):
        if found[0] is not None:
            return
        if len(path) == k:
            if adj[path[-1]][s]:
                found[0] = list(path)
            return
        for w in range(s + 1, N):
            if w not in visited and adj[path[-1]][w]:
                visited.add(w)
                path.append(w)
                dfs(s, path, visited)
                path.pop()
                visited.remove(w)

    for s in range(N):
        dfs(s, [s], {s})
        if found[0] is not None:
            return found[0]
    return None


def find_independent_set(adj, n):
    """Return one independent n-set as a vertex list, or None."""
    N = len(adj)
    for sub in itertools.combinations(range(N), n):
        if all(not adj[a][b] for a, b in itertools.combinations(sub, 2)):
            return list(sub)
    return None


def verify(N, k, n, edges):
    adj = adj_from_edges(N, edges)
    cyc = find_cycle(adj, k)
    ind = find_independent_set(adj, n)
    return {
        "N": N,
        "k": k,
        "n": n,
        "edges": len(edges),
        "degrees": [sum(row) for row in adj],
        f"has_C{k}": cyc,
        f"has_indep_{n}": ind,
        "ok": cyc is None and ind is None,
    }


# --------------------------------------------------------------------------
# Exhaustive self-test of the CNF semantics
# --------------------------------------------------------------------------

def selftest(maxN=6):
    checked = 0
    for N in range(1, maxN + 1):
        pairs = list(itertools.combinations(range(N), 2))
        pos = {p: i for i, p in enumerate(pairs)}
        for k in range(3, N + 1):
            for n in range(3, N + 1):
                # negative clauses (cycle): violated iff all cycle edges set
                neg_masks = set()
                for cyc in cycle_reps(N, k):
                    m = 0
                    for a, b in zip(cyc, cyc[1:] + cyc[:1]):
                        m |= 1 << pos[(a, b) if a < b else (b, a)]
                    neg_masks.add(m)
                # positive clauses (independent set): violated iff no pair set
                pos_masks = set()
                for sub in itertools.combinations(range(N), n):
                    m = 0
                    for a, b in itertools.combinations(sub, 2):
                        m |= 1 << pos[(a, b)]
                    pos_masks.add(m)
                neg_masks = sorted(neg_masks)
                pos_masks = sorted(pos_masks)
                for g in range(1 << len(pairs)):
                    edges = [p for i, p in enumerate(pairs) if (g >> i) & 1]
                    expected = verify(N, k, n, edges)["ok"]
                    cnf_ok = (not any((g & m) == m for m in neg_masks)
                              and all(g & m for m in pos_masks))
                    if expected != cnf_ok:
                        raise SystemExit(
                            f"MISMATCH N={N} k={k} n={n} graph={edges}")
                    checked += 1
    print(f"SELFTEST OK: {checked} (graph,k,n) combinations for N <= {maxN}")


# --------------------------------------------------------------------------
# Witness records
# --------------------------------------------------------------------------

def canonical_graph_text(N, k, n, edges):
    e = sorted(tuple(sorted((int(a), int(b)))) for a, b in edges)
    return f"N={N} k={k} n={n} edges=" + json.dumps(e, separators=(",", ":"))


def standard_construction(N, k, n):
    """(n-1) disjoint copies of K_{k-1}: the classical lower-bound witness.

    Requires N = (k-1)(n-1).  It has no C_k (a K_{k-1} has no k-cycle) and
    independence number n-1 (one vertex from each component).
    """
    if N != (k - 1) * (n - 1):
        raise SystemExit(f"standard construction needs N={(k-1)*(n-1)}, got {N}")
    edges = []
    for c in range(n - 1):
        base = c * (k - 1)
        for a in range(k - 1):
            for b in range(a + 1, k - 1):
                edges.append((base + a, base + b))
    return edges


def witness_record(N, k, n, edges):
    res = verify(N, k, n, edges)
    text = canonical_graph_text(N, k, n, edges)
    rec = {
        "N": N,
        "k": k,
        "n": n,
        "edges": [list(e) for e in sorted(tuple(sorted((int(a), int(b))))
                                         for a, b in edges)],
        "degrees": res["degrees"],
        f"has_C{k}": res[f"has_C{k}"],
        f"has_indep_{n}": res[f"has_indep_{n}"],
        "ok": res["ok"],
        "canonical": text,
        "sha256": hashlib.sha256(text.encode("ascii")).hexdigest(),
    }
    return rec


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("cnf")
    p.add_argument("N", type=int)
    p.add_argument("k", type=int)
    p.add_argument("n", type=int)
    p.add_argument("out")

    p = sub.add_parser("cycles")
    p.add_argument("N", type=int)
    p.add_argument("k", type=int)

    p = sub.add_parser("verify")
    p.add_argument("N", type=int)
    p.add_argument("k", type=int)
    p.add_argument("n", type=int)
    p.add_argument("edges_json")

    p = sub.add_parser("witness")
    p.add_argument("N", type=int)
    p.add_argument("k", type=int)
    p.add_argument("n", type=int)
    p.add_argument("edges_json")
    p.add_argument("out")

    p = sub.add_parser("lower")
    p.add_argument("k", type=int)
    p.add_argument("n", type=int)
    p.add_argument("out")

    p = sub.add_parser("selftest")
    p.add_argument("maxN", type=int, nargs="?", default=6)

    args = ap.parse_args(argv)

    if args.cmd == "cnf":
        nv, nc = write_dimacs(args.out, args.N, args.k, args.n)
        print(f"wrote {args.out}: {nv} variables, {nc} clauses")
    elif args.cmd == "cycles":
        print(sum(1 for _ in cycle_reps(args.N, args.k)))
    elif args.cmd == "verify":
        edges = json.load(open(args.edges_json))
        print(json.dumps(verify(args.N, args.k, args.n, edges), indent=2))
    elif args.cmd == "witness":
        edges = json.load(open(args.edges_json))
        rec = witness_record(args.N, args.k, args.n, edges)
        with open(args.out, "w", encoding="ascii") as f:
            f.write(json.dumps(rec, indent=2, sort_keys=True) + "\n")
        print(json.dumps({key: rec[key] for key in
                          ("N", "k", "n", "ok", "sha256")}, sort_keys=True))
        if not rec["ok"]:
            raise SystemExit("NOT A VALID WITNESS")
    elif args.cmd == "lower":
        N = (args.k - 1) * (args.n - 1)
        edges = standard_construction(N, args.k, args.n)
        rec = witness_record(N, args.k, args.n, edges)
        with open(args.out, "w", encoding="ascii") as f:
            f.write(json.dumps(rec, indent=2, sort_keys=True) + "\n")
        print(json.dumps({key: rec[key] for key in
                          ("N", "k", "n", "ok", "sha256")}, sort_keys=True))
        if not rec["ok"]:
            raise SystemExit("STANDARD CONSTRUCTION FAILED")
    elif args.cmd == "selftest":
        selftest(args.maxN)
    return 0


if __name__ == "__main__":
    sys.exit(main())
