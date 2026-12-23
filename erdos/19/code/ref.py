#!/usr/bin/env python3
"""Reference enumerator of linear spaces on v unlabeled points (small v only).

A linear space on a point set V: a family of subsets ("lines", each of size >= 2)
such that every pair of distinct points lies in exactly one line.

Generation: a space H on {0..v-1} restricts to S = H - (v-1) (delete the point
from every line, drop empty lines).  The traces of the lines through v-1 form a
partition of {0..v-2} in which every block is either a singleton or exactly a
line of S.  Equivalently: choose a set of pairwise disjoint lines of S (a
matching); all remaining points become singletons.

We deduplicate at every level with an isomorphism test and report, per level,
the number of isomorphism classes, the number that are v-colourable, and the
number of extension instances.
"""
import sys
from itertools import permutations


def iso_key(space):
    return tuple(sorted(space))


def canon_bruteforce(space, v):
    best = None
    for perm in permutations(range(v)):
        lines = []
        for L in space:
            nl = 0
            mask = L
            while mask:
                b = mask & -mask
                nl |= 1 << perm[b.bit_length() - 1]
                mask ^= b
            lines.append(nl)
        key = iso_key(lines)
        if best is None or key < best:
            best = key
    return best


def is_colorable(space, colors):
    lines = list(space)
    m = len(lines)
    adj = [0] * m
    for i in range(m):
        for j in range(i + 1, m):
            if lines[i] & lines[j]:
                adj[i] |= 1 << j
                adj[j] |= 1 << i
    order = sorted(range(m), key=lambda i: -bin(adj[i]).count("1"))
    col = [-1] * m

    def bt(k):
        if k == m:
            return True
        x = order[k]
        used = 0
        nb = adj[x]
        while nb:
            b = nb & -nb
            y = b.bit_length() - 1
            if col[y] >= 0:
                used |= 1 << col[y]
            nb ^= b
        for c in range(colors):
            if not (used >> c) & 1:
                col[x] = c
                if bt(k + 1):
                    return True
                col[x] = -1
        return False

    return bt(0)


def matchings(v, lines):
    """All matchings (sets of pairwise disjoint lines) of the hypergraph."""
    out = []
    chosen = []

    def dfs(covered, covered_pts):
        p = None
        for q in range(v):
            if not (covered_pts >> q) & 1:
                p = q
                break
        if p is None:
            out.append(tuple(chosen))
            return
        # p is a singleton block
        dfs(covered, covered_pts | (1 << p))
        # or p is covered by one of the lines through it, disjoint from covered
        for idx, L in enumerate(lines):
            if (L >> p) & 1 and not (L & covered_pts):
                chosen.append(L)
                dfs(covered | (1 << idx), covered_pts | L)
                chosen.pop()

    dfs(0, 0)
    return out


def main(maxv):
    level = {(): True}
    for v in range(1, maxv + 1):
        nxt = {}
        inst = 0
        for space in level:
            lines = list(space)
            for match in matchings(v - 1, lines):
                covered = 0
                for L in match:
                    covered |= L
                rest = [L for L in lines if L not in match]
                newlines = [L | (1 << (v - 1)) for L in match] + [
                    (1 << (v - 1)) | (1 << q) for q in range(v - 1) if not (covered >> q) & 1
                ]
                child = tuple(rest) + tuple(newlines)
                inst += 1
                nxt[canon_bruteforce(child, v)] = True
        level = nxt
        ncol = sum(1 for s in level if not is_colorable(s, v))
        ms = [len(s) for s in level]
        print(f"v={v} classes={len(level)} instances={inst} noncolorable={ncol} "
              f"m={min(ms)}..{max(ms)}")
        if ncol:
            for s in level:
                if not is_colorable(s, v):
                    print("NONCOLORABLE:", s)
            sys.exit(1)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 6)
