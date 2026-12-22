"""Exact small-graph verification helpers (standard library only).

Graphs are simple undirected graphs on vertices 0..n-1. Adjacency is stored
as a list of integer bitmasks, so every set operation is an exact integer
operation and no floating point is used anywhere.

The module intentionally stays small: it validates edge lists, recomputes
basic invariants by exhaustive methods for small n, and generates
adversarial mutations of a certificate so verifiers can be tested against
corrupted input.
"""

from itertools import combinations

__all__ = [
    "VerifyError",
    "parse_edge_list",
    "build_adjacency",
    "edge_count",
    "degrees",
    "has_edge",
    "complement",
    "has_triangle_in",
    "triangle_count",
    "has_clique",
    "clique_number",
    "has_independent_set",
    "independence_number",
    "has_triangle_free_set",
    "every_k_set_has_triangle",
    "is_K_free",
    "invariants",
    "witness_report",
    "adversarial_mutations",
]


class VerifyError(ValueError):
    """Malformed edge list or certificate."""


def _parse_vertex(token):
    body = token[1:] if token.startswith("-") else token
    if not (body.isascii() and body.isdigit()):
        raise ValueError(token)
    return int(token)


def parse_edge_list(text, n=None):
    """Parse whitespace/comma/semicolon separated 'u-v' tokens.

    '#' starts a comment until the end of the line. Returns (n, edges) with
    edges sorted and each edge normalized to (u, v), u < v. If n is None it
    is inferred as max vertex + 1. Raises VerifyError on self-loops,
    duplicates, negative vertices or vertices outside [0, n).
    """
    edges = set()
    max_vertex = -1
    for lineno, line in enumerate(text.splitlines(), 1):
        line = line.split("#", 1)[0]
        for token in line.replace(",", " ").replace(";", " ").split():
            parts = token.split("-")
            if len(parts) != 2 or not parts[0] or not parts[1]:
                raise VerifyError(f"line {lineno}: bad edge token {token!r}")
            try:
                u, v = _parse_vertex(parts[0]), _parse_vertex(parts[1])
            except ValueError:
                raise VerifyError(f"line {lineno}: bad edge token {token!r}") from None
            if u < 0 or v < 0:
                raise VerifyError(f"line {lineno}: negative vertex in {token!r}")
            if u == v:
                raise VerifyError(f"line {lineno}: self-loop {token!r}")
            edge = (u, v) if u < v else (v, u)
            if edge in edges:
                raise VerifyError(f"line {lineno}: duplicate edge {token!r}")
            edges.add(edge)
            max_vertex = max(max_vertex, u, v)
    if n is None:
        n = max_vertex + 1
    else:
        if n < 0:
            raise VerifyError("negative n")
        for u, v in edges:
            if v >= n:
                raise VerifyError(f"edge {(u, v)} outside n={n}")
    return n, tuple(sorted(edges))


def build_adjacency(n, edges):
    """Build integer bitmask adjacency rows, validating the edge list."""
    if n < 0:
        raise VerifyError("negative n")
    adj = [0] * n
    seen = set()
    for u, v in edges:
        a, b = (u, v) if u < v else (v, u)
        if a == b:
            raise VerifyError(f"self-loop {(u, v)}")
        if a < 0 or b >= n:
            raise VerifyError(f"edge {(u, v)} outside n={n}")
        if (a, b) in seen:
            raise VerifyError(f"duplicate edge {(a, b)}")
        seen.add((a, b))
        adj[a] |= 1 << b
        adj[b] |= 1 << a
    return adj


def edge_count(adj):
    return sum(row.bit_count() for row in adj) // 2


def degrees(adj):
    return [row.bit_count() for row in adj]


def has_edge(adj, u, v):
    return bool((adj[u] >> v) & 1)


def complement(adj):
    n = len(adj)
    full = (1 << n) - 1
    return [full & ~adj[v] & ~(1 << v) for v in range(n)]


def has_triangle_in(adj, mask):
    """True iff the vertex subset `mask` spans a triangle."""
    t = mask
    while t:
        a = t & -t
        t ^= a
        ai = a.bit_length() - 1
        x = adj[ai] & t
        while x:
            b = x & -x
            x ^= b
            bi = b.bit_length() - 1
            if adj[bi] & x:
                return True
    return False


def triangle_count(adj):
    """Number of triangles, each counted exactly once."""
    total = 0
    for u in range(len(adj)):
        t = adj[u] & ~((1 << (u + 1)) - 1)
        while t:
            bit = t & -t
            t ^= bit
            v = bit.bit_length() - 1
            total += (adj[v] & t).bit_count()
    return total


def has_clique(adj, k):
    """True iff the graph contains a clique of size k (exact search)."""
    if k <= 0:
        return True
    n = len(adj)

    def rec(cand, need):
        if need == 0:
            return True
        if cand.bit_count() < need:
            return False
        while cand:
            v = cand & -cand
            cand ^= v
            vi = v.bit_length() - 1
            if rec(cand & adj[vi], need - 1):
                return True
        return False

    return rec((1 << n) - 1, k)


def clique_number(adj):
    """Exact maximum clique size (exponential worst case)."""
    n = len(adj)
    best = 0

    def rec(size, cand):
        nonlocal best
        if size + cand.bit_count() <= best:
            return
        if not cand:
            best = max(best, size)
            return
        while cand:
            if size + cand.bit_count() <= best:
                return
            v = cand & -cand
            cand ^= v
            vi = v.bit_length() - 1
            rec(size + 1, cand & adj[vi])

    rec(0, (1 << n) - 1)
    return best


def has_independent_set(adj, k):
    return has_clique(complement(adj), k)


def independence_number(adj):
    return clique_number(complement(adj))


def has_triangle_free_set(adj, k):
    """True iff some k-subset spans no triangle (exponential worst case)."""
    n = len(adj)
    if k <= 0:
        return True
    if k > n:
        return False

    def has_edge_in(mask):
        t = mask
        while t:
            v = t & -t
            t ^= v
            vi = v.bit_length() - 1
            if adj[vi] & t:
                return True
        return False

    def rec(chosen, cand, need):
        if need == 0:
            return True
        if cand.bit_count() < need:
            return False
        while cand:
            v = cand & -cand
            cand ^= v
            vi = v.bit_length() - 1
            if not has_edge_in(chosen & adj[vi]):
                if rec(chosen | v, cand, need - 1):
                    return True
        return False

    return rec(0, (1 << n) - 1, k)


def every_k_set_has_triangle(adj, k):
    """True iff every k-subset spans a triangle (vacuously true for k > n)."""
    return not has_triangle_free_set(adj, k)


def is_K_free(adj, t):
    return not has_clique(adj, t)


def invariants(adj):
    """Recomputed invariants, stable under vertex relabelling."""
    return {
        "n": len(adj),
        "edges": edge_count(adj),
        "degrees": sorted(degrees(adj), reverse=True),
        "triangles": triangle_count(adj),
        "omega": clique_number(adj),
        "alpha": independence_number(adj),
    }


def witness_report(text, n=None, every=None, k_free=None, clique_at_least=None,
                   alpha=None):
    """Rebuild a witness and check optional claims.

    Returns a dict with the recomputed invariants plus 'failures' (a list of
    human-readable failed claims; empty means every requested claim holds).
    """
    n, edges = parse_edge_list(text, n)
    adj = build_adjacency(n, edges)
    report = invariants(adj)
    failures = []
    if every is not None and not every_k_set_has_triangle(adj, every):
        failures.append(f"every {every}-set must contain a triangle")
    if k_free is not None and not is_K_free(adj, k_free):
        failures.append(f"graph must be K_{k_free}-free")
    if clique_at_least is not None and report["omega"] < clique_at_least:
        failures.append(f"omega {report['omega']} < {clique_at_least}")
    if alpha is not None and report["alpha"] != alpha:
        failures.append(f"alpha {report['alpha']} != {alpha}")
    report["failures"] = failures
    return report


def adversarial_mutations(text, n=None):
    """Yield (name, mutated_text, well_formed) variants of an edge list.

    well_formed is False when the parser must reject the text. It is True for
    the original, for edge additions/removals (valid but different graphs) and
    for the relabelling (the same graph under a vertex permutation, so every
    isomorphism-invariant quantity must be unchanged).
    """
    n, edges = parse_edge_list(text, n)
    edges = list(edges)
    body = " ".join(f"{u}-{v}" for u, v in edges)
    yield ("original", body, True)
    if not edges:
        return
    present = set(edges)
    yield ("drop-edge", " ".join(f"{u}-{v}" for u, v in edges[1:]), True)
    absent = next(((u, v) for u in range(n) for v in range(u + 1, n)
                   if (u, v) not in present), None)
    if absent is not None:
        yield ("add-edge", body + f" {absent[0]}-{absent[1]}", True)
    u, v = edges[0]
    yield ("duplicate-edge", body + f" {u}-{v}", False)
    yield ("self-loop", body + f" {u}-{u}", False)
    yield ("out-of-range", body + f" {u}-{n}", False)
    yield ("negative-vertex", body + " -1-0", False)
    yield ("bad-token", body + " 0-x", False)
    perm = list(range(n))[::-1]
    relabelled = []
    for a, b in edges:
        x, y = perm[a], perm[b]
        relabelled.append((x, y) if x < y else (y, x))
    yield ("relabel-reverse", " ".join(f"{a}-{b}" for a, b in relabelled), True)
