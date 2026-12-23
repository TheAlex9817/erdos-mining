#!/usr/bin/env python3
"""Generate all unlabeled (free) trees on k vertices for k = 1..K.

Method: generate all rooted trees as canonical balanced-parenthesis strings,
then canonicalise each as a free tree by re-rooting at its centre and dedupe.
Counts are checked against OEIS A000055.

Output per k: data/trees_k.txt, one tree per line:
    <num_edges> <u1> <v1> <u2> <v2> ...
vertices are 0..k-1 in BFS order from the centre, edges sorted by (min,max).
"""
import sys
from functools import lru_cache

A000055 = [1, 1, 1, 2, 3, 6, 11, 23, 47, 106, 235, 551, 1301, 3159, 7741, 19320]

# ---------- rooted trees as canonical strings ----------

@lru_cache(maxsize=None)
def rooted_trees(size):
    """Set of canonical strings '(' + sorted children ')' of rooted trees with `size` vertices."""
    if size == 1:
        return frozenset(["()"])
    # multiset of rooted subtrees with total size == size-1
    by_size = {s: sorted(rooted_trees(s)) for s in range(1, size)}
    out = set()

    def rec(remaining, min_size, acc):
        if remaining == 0:
            out.add("(" + "".join(acc) + ")")
            return
        for s in range(min_size, remaining + 1):
            if s not in by_size:
                continue
            for child in by_size[s]:
                rec(remaining - s, s, acc + [child])

    rec(size - 1, 1, [])
    return frozenset(out)


def parse_rooted(s):
    """Parse a rooted-tree string into children lists. Returns (children, next_index)."""
    children = []
    i = 1  # skip '('
    while s[i] != ')':
        child, j = parse_rooted(s[i:])
        children.append(child)
        i += j
    return children, i + 1


def to_adj(children):
    adj = {}
    nxt = [0]

    def build(node_children):
        v = nxt[0]
        nxt[0] += 1
        adj[v] = []
        for ch in node_children:
            w = build(ch)
            adj[v].append(w)
            adj[w].append(v)
        return v

    build(children)
    return adj


def centre(adj):
    """Return the centre(s) of a tree as a list of one or two vertices."""
    alive = set(adj)
    deg = {v: len(adj[v]) for v in adj}
    leaves = [v for v in adj if deg[v] <= 1]
    while len(alive) > 2:
        for v in leaves:
            alive.discard(v)
        new_leaves = []
        for v in leaves:
            for w in adj[v]:
                if w not in alive:
                    continue
                deg[w] -= 1
                if deg[w] == 1:
                    new_leaves.append(w)
        leaves = new_leaves
    return sorted(alive)


def canonical_rooted(adj, root):
    """Canonical string of the tree rooted at `root`."""
    def rec(v, parent):
        kids = sorted(rec(w, v) for w in adj[v] if w != parent)
        return "(" + "".join(kids) + ")"
    return rec(root, -1)


def free_canonical(adj):
    cs = centre(adj)
    if len(cs) == 1:
        return canonical_rooted(adj, cs[0])
    return "|".join(sorted(canonical_rooted(adj, c) for c in cs))


def bfs_edges(adj):
    """Canonical edge list: BFS from centre, vertices numbered in BFS order."""
    cs = centre(adj)
    root = cs[0]
    order = {root: 0}
    queue = [root]
    edges = []
    while queue:
        v = queue.pop(0)
        for w in adj[v]:
            if w not in order:
                order[w] = len(order)
                queue.append(w)
                edges.append((order[v], order[w]))
            elif order[w] < order[v]:
                pass
    # add edges to already-visited neighbours (non-tree BFS edges don't exist in a tree)
    for v in adj:
        for w in adj[v]:
            if v < w:
                e = tuple(sorted((order[v], order[w])))
                if e not in edges:
                    edges.append(e)
    edges.sort()
    return edges


def free_trees(k):
    seen = {}
    for s in rooted_trees(k):
        children, _ = parse_rooted(s)
        adj = to_adj(children)
        fc = free_canonical(adj)
        if fc not in seen:
            seen[fc] = bfs_edges(adj)
    return [seen[c] for c in sorted(seen)]


def main():
    K = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    outdir = sys.argv[2] if len(sys.argv) > 2 else "data"
    for k in range(1, K + 1):
        trees = free_trees(k)
        assert len(trees) == A000055[k - 1], (k, len(trees), A000055[k - 1])
        with open(f"{outdir}/trees_{k}.txt", "w") as f:
            for edges in trees:
                f.write(" ".join(str(x) for e in edges for x in e) + "\n")
        print(f"k={k}: {len(trees)} unlabeled trees")


if __name__ == "__main__":
    main()
