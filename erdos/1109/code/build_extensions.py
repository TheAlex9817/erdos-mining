#!/usr/bin/env python3
"""Build common-neighbor extensions of the public rolottr witnesses.

This script is deterministic and was used to produce the extension-based
improvements (k=116..132, 170..186) and the new k=256..261 entries before
merging with the local-search witnesses. It uses exact bitset maximum clique
on the small common-neighbor graphs.
"""
import json, math, os, sys

DEFAULT_PRIOR = os.path.join(os.path.dirname(__file__), "prior_rolottr_witnesses.json")

def build_bad(limit):
    bad = bytearray(limit + 1)
    for p in range(2, math.isqrt(limit) + 1):
        p2 = p * p
        bad[p2::p2] = b"\1" * (((limit - p2) // p2) + 1)
    return bad

def max_clique(verts, bad):
    n = len(verts)
    adj = [0] * n
    for i in range(n):
        ai = verts[i]
        for j in range(i + 1, n):
            if not bad[ai + verts[j]]:
                adj[i] |= 1 << j
                adj[j] |= 1 << i
    best = []
    def color_sort(cands):
        order, bounds = [], []
        color = 0
        rem = cands
        while rem:
            color += 1
            avail = rem
            while avail:
                lsb = avail & -avail
                v = lsb.bit_length() - 1
                rem ^= lsb
                avail &= ~(lsb | adj[v])
                order.append(v)
                bounds.append(color)
        return order, bounds
    def expand(cands, cur):
        nonlocal best
        order, bounds = color_sort(cands)
        for idx in range(len(order) - 1, -1, -1):
            if len(cur) + bounds[idx] <= len(best):
                return
            v = order[idx]
            cur.append(v)
            newc = cands & adj[v]
            if newc:
                expand(newc, cur)
            elif len(cur) > len(best):
                best = cur.copy()
            cur.pop()
            cands &= ~(1 << v)
    expand((1 << n) - 1, [])
    return [verts[i] for i in best]

def extensions_for(w, cap):
    A = w["elements"]
    Aset = set(A)
    maxa = max(A)
    cls = w["mod4"]
    bad = build_bad(2 * cap + 10)
    extra = []
    for x in range(maxa + 1, cap + 1):
        if x % 4 != cls or bad[x]:
            continue
        if all(not bad[x + a] for a in A):
            extra.append(x)
    res = {0: (maxa, sorted(A), [])}
    for j in range(len(extra)):
        mc = max_clique(extra[: j + 1], bad)
        r = len(mc)
        if r > 0 and r not in res:
            res[r] = (extra[j], sorted(A + mc), sorted(mc))
    return res

def main():
    prior_path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_PRIOR
    data = json.load(open(prior_path))
    W = {w["id"]: w for w in data["witnesses"]}
    prior = {r["k"]: r["upper_bound"] for r in data["table"]}
    caps = {"W1": 22000, "W2": 22000, "W3": 22000, "W4": 22000, "W5": 22000,
            "W6": 60000, "W7": 60000, "W8": 60000, "W9": 60000, "W10": 60000,
            "W11": 160000}
    best = {}
    for wid, w in W.items():
        res = extensions_for(w, caps[wid])
        for r, (thr, full, mc) in res.items():
            if r == 0:
                continue
            k = len(w["elements"]) + r
            if k not in best or thr < best[k][0]:
                best[k] = (thr, wid, full)
    changed = []
    for k in sorted(best):
        old = prior.get(k)
        if old is None or best[k][0] < old:
            changed.append((k, best[k][0], old, best[k][1]))
    print(f"Extension / new bounds: {len(changed)}")
    for k, m, old, wid in changed:
        print(f"k={k:3d} M={m:6d} prior={str(old):>6} source={wid}")

if __name__ == "__main__":
    main()
