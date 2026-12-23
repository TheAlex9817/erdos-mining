#!/usr/bin/env python3
"""
harness64.py -- exact design machinery for Erdos-Gyarfas #64.

A "design" is a base graph B (cubic: every vertex has exactly 3 incident
edges) whose vertices are replaced by pieces: connected graphs with three
port occurrences (ports may coincide on one vertex).  Each incident base edge
is matched to one port.

Exactness argument (proved in 64/README.md):
  Let L be the lifted graph and C a simple cycle of L.  For a piece P, C meets
  P in disjoint paths.  A path end is a vertex where C uses an edge outside P;
  outside P every such edge is a port edge, and each port edge is a single
  edge.  Hence the number of used port edges at P equals the number of path
  ends, which is even; with three ports it is 0 or 2.  So C meets each visited
  piece in exactly one path and the projection of C to B is connected with all
  degrees 0 or 2, i.e. a simple cycle T.  Conversely each choice of one
  port-to-port path per vertex of a simple base cycle T gives a simple cycle
  of L.  Therefore the crossing-cycle lengths over T are exactly
        |T| + SUM_{v in T} S_v(a_v, b_v)
  and we compute that exact sumset as a bitmask (no interval assumption).
  Cycles inside one piece are the piece's own cycles.

Port-index convention: for each base vertex v, `inc[v]` lists its neighbours
in sorted order; a port assignment is a tuple `ports` with `ports[e]` the port
used by base edge e (index into inc[v]).  S[a][b] is the set of simple path
lengths between port vertices a and b in the piece (a==b: 0 and cycles).
"""
import subprocess, itertools, json, sys

# ----------------------------------------------------------------------------
# graph helpers
# ----------------------------------------------------------------------------

class Graph:
    __slots__ = ("n", "rows", "deg")
    def __init__(self, n, edges):
        rows = [set() for _ in range(n)]
        for u, v in edges:
            if u == v:
                raise ValueError("loop")
            rows[u].add(v); rows[v].add(u)
        self.n = n
        self.rows = [frozenset(r) for r in rows]
        self.deg = [len(r) for r in self.rows]

def read_g6(line):
    s = line.strip()
    b = [ord(c) - 63 for c in s]
    if b[0] >= 63:
        raise ValueError("only n<=62 supported")
    n = b[0]
    bits = []
    for x in b[1:]:
        for k in range(5, -1, -1):
            bits.append((x >> k) & 1)
    edges = []
    idx = 0
    for j in range(1, n):
        for i in range(j):
            if bits[idx]:
                edges.append((i, j))
            idx += 1
    return Graph(n, edges)

def geng(args):
    out = subprocess.run(["geng", "-q"] + args, capture_output=True, text=True)
    if out.returncode not in (0, 1):
        raise RuntimeError(out.stderr)
    return [read_g6(l) for l in out.stdout.splitlines() if l.strip()]

# ----------------------------------------------------------------------------
# canonical form of a colored graph (individualization-refinement)
# ----------------------------------------------------------------------------

def _refine(n, rows, colors):
    colors = list(colors)
    ncls = len(set(colors))
    while True:
        sigs = [(colors[v], tuple(sorted(colors[w] for w in rows[v]))) for v in range(n)]
        order = {s: i for i, s in enumerate(sorted(set(sigs)))}
        new = [order[sigs[v]] for v in range(n)]
        if len(set(new)) == ncls:
            return new
        colors = new
        ncls = len(set(colors))

def _cert(n, rows, colors):
    colors = _refine(n, rows, colors)
    classes = {}
    for v, c in enumerate(colors):
        classes.setdefault(c, []).append(v)
    non_single = [c for c in sorted(classes) if len(classes[c]) > 1]
    if not non_single:
        order = sorted(range(n), key=lambda v: colors[v])
        pos = [0] * n
        for i, v in enumerate(order):
            pos[v] = i
        mat = tuple(tuple(1 if pos[w] in rows[v] else 0 for w in order) for v in order)
        return (tuple(colors[v] for v in order), mat)
    c = non_single[0]
    best = None
    for v in classes[c]:
        newc = list(colors)
        newc[v] = max(colors) + 1
        r = _cert(n, rows, newc)
        if best is None or r < best:
            best = r
    return best

def canonical_piece(g, port_vertices):
    """Canonical key for (graph, ordered port triple); ports may repeat.
    Ports are encoded as pendant leaves with distinct colors."""
    n = g.n
    rows = [set(r) for r in g.rows]
    for i, pv in enumerate(port_vertices):
        leaf = n + i
        rows[pv].add(leaf); rows.append({pv})
    rows = [frozenset(r) for r in rows]
    colors = [3] * (n + 3)
    for i in range(3):
        colors[n + i] = i
    return _cert(n + 3, rows, colors)

# ----------------------------------------------------------------------------
# exact cycle enumeration (tiny graphs)
# ----------------------------------------------------------------------------

def all_cycle_lengths(g):
    n, rows = g.n, g.rows
    counts = {}
    inpath = [False] * n
    def dfs(s, v, d):
        if d >= 2 and s in rows[v]:
            L = d + 1
            counts[L] = counts.get(L, 0) + 1
        for w in rows[v]:
            if w > s and not inpath[w]:
                inpath[w] = True
                dfs(s, w, d + 1)
                inpath[w] = False
    for s in range(n):
        inpath[s] = True
        dfs(s, s, 0)
        inpath[s] = False
    return {L: c // 2 for L, c in counts.items()}

def is_power2(x):
    return x >= 1 and (x & (x - 1)) == 0

def path_length_set(g, src, dst):
    n, rows = g.n, g.rows
    out = set()
    if src == dst:
        out.add(0)
    inpath = [False] * n
    inpath[src] = True
    def dfs(v, d):
        if v == dst and d > 0:
            out.add(d)
        for w in rows[v]:
            if not inpath[w]:
                inpath[w] = True
                dfs(w, d + 1)
                inpath[w] = False
    dfs(src, 0)
    return frozenset(out)

# ----------------------------------------------------------------------------
# pieces
# ----------------------------------------------------------------------------

class Piece:
    __slots__ = ("g", "ports", "S", "size", "key", "cycles", "portmaps")
    def __init__(self, g, ports):
        self.g = g
        self.ports = ports
        self.size = g.n
        self.S = [[path_length_set(g, ports[i], ports[j]) for j in range(3)] for i in range(3)]
        self.cycles = all_cycle_lengths(g)
        self.key = canonical_piece(g, ports)
        # distinct port maps (edge->port) up to S-preserving relabeling:
        # since edge labels are arbitrary, keep all 6 permutations but dedupe
        # by the full S-matrix signature under that permutation.
        opts = {}
        for perm in itertools.permutations((0, 1, 2)):
            sig = tuple(self.S[perm[i]][perm[j]] for i in range(3) for j in range(3))
            opts.setdefault(sig, perm)
        self.portmaps = list(opts.values())

    def smask(self, a, b):
        m = 0
        for L in self.S[a][b]:
            m |= 1 << L
        return m

def piece_valid(g, ports):
    # lifted degree of v = internal degree + number of port edges attached
    for v in range(g.n):
        if g.deg[v] + ports.count(v) < 3:
            return False
    return True

def piece_has_forbidden_cycle(g, maxpower):
    for L in all_cycle_lengths(g):
        if L <= maxpower and is_power2(L) and L >= 4:
            return True
    return False

def enumerate_pieces(maxp, verbose=False):
    seen = {}
    for nv in range(1, maxp + 1):
        gs = [Graph(1, [])] if nv == 1 else geng(["-c", "-d2", str(nv)])
        cnt = 0
        for g in gs:
            if piece_has_forbidden_cycle(g, nv):
                continue
            low = [v for v in range(g.n) if g.deg[v] < 3]
            if len(low) > 3:
                continue
            for a in range(g.n):
                for b in range(a, g.n):
                    for c in range(b, g.n):
                        ports = (a, b, c)
                        if not piece_valid(g, ports):
                            continue
                        p = Piece(g, ports)
                        if p.key in seen:
                            continue
                        seen[p.key] = p
                        cnt += 1
        if verbose:
            print(f"  pieces with {nv} vertices: {cnt} new (total {len(seen)})", file=sys.stderr)
    return list(seen.values())

# ----------------------------------------------------------------------------
# base graphs
# ----------------------------------------------------------------------------

def simple_cycles(g):
    n, rows = g.n, g.rows
    out = []
    inpath = [False] * n
    path = []
    def dfs(s, v):
        for w in rows[v]:
            if w == s and len(path) >= 3:
                out.append(tuple(path))
            elif w > s and not inpath[w]:
                inpath[w] = True
                path.append(w)
                dfs(s, w)
                path.pop()
                inpath[w] = False
    for s in range(n):
        inpath[s] = True
        path.append(s)
        dfs(s, s)
        path.pop()
        inpath[s] = False
    uniq = set()
    for c in out:
        rots = [c[i:] + c[:i] for i in range(len(c))]
        rc = [tuple(reversed(r)) for r in rots]
        uniq.add(min(rots + rc))
    return sorted(uniq, key=lambda c: (len(c), c))

class Base:
    __slots__ = ("g", "inc", "cycles", "cycles_last", "edges")
    def __init__(self, g):
        for v in range(g.n):
            assert g.deg[v] == 3, "base must be cubic"
        self.g = g
        self.inc = [sorted(g.rows[v]) for v in range(g.n)]
        self.edges = [(u, v) for u in range(g.n) for v in self.inc[u] if u < v]
        self.cycles = simple_cycles(g)

def cycle_sumset(base, assign, T):
    """Exact bitmask of crossing-cycle lengths over base cycle T.
    assign[v] = (Piece, ports tuple)."""
    mask = 1
    k = len(T)
    for i in range(k):
        v = T[i]
        prev = T[i - 1]
        nxt = T[(i + 1) % k]
        piece, ports = assign[v]
        ei = base.inc[v].index(prev)
        ej = base.inc[v].index(nxt)
        sm = piece.smask(ports[ei], ports[ej])
        out = 0
        m = mask
        while m:
            low = m & -m
            L0 = low.bit_length() - 1
            out |= sm << L0
            m ^= low
        mask = out
        if mask == 0:
            return 0
    return mask << k

def path_length_counts(g, src, dst):
    """dict length -> number of simple paths from src to dst (src==dst: 0 plus cycles)."""
    n, rows = g.n, g.rows
    out = {}
    if src == dst:
        out[0] = 1
    inpath = [False] * n
    inpath[src] = True
    def dfs(v, d):
        if v == dst and d > 0:
            out[d] = out.get(d, 0) + 1
        for w in rows[v]:
            if not inpath[w]:
                inpath[w] = True
                dfs(w, d + 1)
                inpath[w] = False
    dfs(src, 0)
    return out

def cycle_len_counts(base, assign, T):
    """Exact multiset of crossing-cycle lengths over T (dict length->count)."""
    counts = {0: 1}
    for i in range(len(T)):
        v = T[i]
        prev = T[i - 1]
        nxt = T[(i + 1) % len(T)]
        piece, ports = assign[v]
        ei = base.inc[v].index(prev)
        ej = base.inc[v].index(nxt)
        # ports[ei] is a port label; the path is between the port vertices
        paths = path_length_counts(piece.g, piece.ports[ports[ei]], piece.ports[ports[ej]])
        new = {}
        for L0, c0 in counts.items():
            for L1, c1 in paths.items():
                new[L0 + L1] = new.get(L0 + L1, 0) + c0 * c1
        counts = new
    return {k + len(T): c for k, c in counts.items()}

def design_counts(base, assign):
    """Exact multiset of ALL cycle lengths of the lifted graph (dict->count).
    Cross-checked against direct enumeration in tests/."""
    total = {}
    for v, (p, _) in enumerate(assign):
        for L, c in p.cycles.items():
            total[L] = total.get(L, 0) + c
    for T in base.cycles:
        for L, c in cycle_len_counts(base, assign, T).items():
            total[L] = total.get(L, 0) + c
    return total

def powers_up_to(maxlen):
    s = set()
    L = 4
    while L <= maxlen:
        s.add(L)
        L *= 2
    return s

def design_max_len(base, assign):
    """Upper bound on any cycle length in the lifted graph (crossing or inside)."""
    mx = 0
    for p, _ in assign:
        if p.cycles:
            mx = max(mx, max(p.cycles))
    for T in base.cycles:
        tot = len(T)
        for v in T:
            piece, ports = assign[v]
            for i in range(3):
                for j in range(3):
                    if piece.S[ports[i]][ports[j]]:
                        tot += max(piece.S[ports[i]][ports[j]])
        mx = max(mx, tot)
    return mx

def design_check(base, assign, powers=None, exact_report=False):
    """Return (ok, bad_list, maxlen).  ok means: no cycle whose length is in
    `powers` (default: every power of two).  Exact: no interval assumption."""
    maxlen = design_max_len(base, assign)
    if powers is None:
        powers = powers_up_to(maxlen)
    bad = []
    for v, (p, _) in enumerate(assign):
        for L in p.cycles:
            if L in powers:
                bad.append(("in-piece", v, L))
    for T in base.cycles:
        mask = cycle_sumset(base, assign, T)
        m = mask
        while m:
            low = m & -m
            L = low.bit_length() - 1
            if L in powers:
                bad.append(("crossing", T, L))
            m ^= low
    return (len(bad) == 0, bad, maxlen)

# ----------------------------------------------------------------------------
# library cache
# ----------------------------------------------------------------------------

def save_library(lib, path):
    import json
    data = []
    for p in lib:
        edges = [(u, v) for u in range(p.g.n) for v in p.g.rows[u] if u < v]
        data.append({
            "n": p.g.n, "edges": edges, "ports": list(p.ports),
            "S": [[sorted(s) for s in row] for row in p.S],
            "cycles": {str(k): v for k, v in p.cycles.items()},
        })
    with open(path, "w") as f:
        json.dump(data, f, indent=0)

def load_library(path):
    import json
    with open(path) as f:
        data = json.load(f)
    lib = []
    for d in data:
        g = Graph(d["n"], [tuple(e) for e in d["edges"]])
        p = Piece.__new__(Piece)
        p.g = g
        p.ports = tuple(d["ports"])
        p.size = g.n
        p.S = [[frozenset(s) for s in row] for row in d["S"]]
        p.cycles = {int(k): v for k, v in d["cycles"].items()}
        p.key = canonical_piece(g, p.ports)
        opts = {}
        for perm in itertools.permutations((0, 1, 2)):
            sig = tuple(p.S[perm[i]][perm[j]] for i in range(3) for j in range(3))
            opts.setdefault(sig, perm)
        p.portmaps = list(opts.values())
        lib.append(p)
    return lib

# ----------------------------------------------------------------------------
# search
# ----------------------------------------------------------------------------

def search_designs(base, library, powers=None, order=None, minimize=False,
                   max_solutions=1, size_cap=None, callback=None, verbose=False):
    """Backtracking over (piece, portmap) per base vertex.
    minimize: branch and bound on total piece size; size_cap: prune >= cap.
    Returns list of (total_size, assign)."""
    nb = base.g.n
    if powers is None:
        # a-priori bound: no cycle is longer than |T| + sum of the largest
        # port-to-port path in each piece, or the largest in-piece cycle
        maxS = 0
        maxcyc = 0
        for p in library:
            if p.cycles:
                maxcyc = max(maxcyc, max(p.cycles))
            for i in range(3):
                for j in range(3):
                    if p.S[i][j]:
                        maxS = max(maxS, max(p.S[i][j]))
        bound = max(maxcyc, nb + nb * maxS)
        powers = powers_up_to(bound)
        if verbose:
            print(f"powers to avoid (a-priori bound {bound}): {sorted(powers)}", file=sys.stderr)
    if order is None:
        order = list(range(nb))
    pos = {v: i for i, v in enumerate(order)}
    # cycles grouped by their last vertex in the order
    trig = [[] for _ in range(nb)]
    for T in base.cycles:
        last = max(T, key=lambda v: pos[v])
        trig[last].append(T)
    assign = [None] * nb
    solutions = []
    best = [size_cap if size_cap is not None else 10**9]
    # option lists, with simple symmetry break at the first vertex:
    # keep all options (correctness first)
    options = []
    for v in order:
        opts = []
        for p in library:
            for pm in p.portmaps:
                opts.append((p, pm))
        options.append(opts)
    minsize = min(p.size for p in library)

    def rec(i, total):
        if len(solutions) >= max_solutions and not minimize:
            return
        if i == nb:
            ok, bad, maxlen = design_check(base, assign, powers)
            if ok:
                solutions.append((total, list(assign)))
                if total < best[0]:
                    best[0] = total
            return
        v = order[i]
        # bound for minimization
        if minimize and total + minsize * (nb - i) >= best[0]:
            return
        for (p, pm) in options[i]:
            if minimize and total + p.size + minsize * (nb - i - 1) >= best[0]:
                continue
            assign[v] = (p, pm)
            good = True
            for T in trig[v]:
                mask = cycle_sumset(base, assign, T)
                m = mask
                while m:
                    low = m & -m
                    L = low.bit_length() - 1
                    if L in powers:
                        good = False
                        break
                    m ^= low
                if not good:
                    break
            if good:
                rec(i + 1, total + p.size)
            assign[v] = None

    rec(0, 0)
    return solutions
