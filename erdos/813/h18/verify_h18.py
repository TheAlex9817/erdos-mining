#!/usr/bin/env python3
"""Exact verifier for the Erdos #813 h(18) witnesses.
Checks with exact integer arithmetic (no hashes, no floats):
  E17   : every 7-subset contains a triangle, and there is no K5.
  E18K6 : every 7-subset contains a triangle, there is a K5, and no K6.
Adversarial controls: corrupted witnesses must be rejected.
Exit code 0 iff everything holds.
"""
import itertools, sys

def load(path):
    W, cur = {}, None
    for line in open(path):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        parts = line.split()
        if parts[0] in ('E17', 'E18K6'):
            cur = parts[0]
            W[cur] = (int(parts[1]), [])
        else:
            W[cur][1].extend(parts)
    return W

def build(edges, n):
    adj = [0] * n
    for e in edges:
        u, v = sorted(map(int, e.split('-')))
        assert 0 <= u < v < n, ('bad edge', e)
        assert not (adj[u] >> v) & 1, ('duplicate', e)
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    return adj

def has_triangle_in(adj, S):
    t = S
    while t:
        a = t & -t; t ^= a
        ai = a.bit_length() - 1
        nb = adj[ai] & S
        x = nb
        while x:
            b = x & -x; x ^= b
            bi = b.bit_length() - 1
            if adj[bi] & x:
                return True
    return False

def bad7(adj, n):
    bad = []
    for S in itertools.combinations(range(n), 7):
        m = 0
        for v in S:
            m |= 1 << v
        if not has_triangle_in(adj, m):
            bad.append(S)
    return bad

def has_clique(adj, n, k):
    for S in itertools.combinations(range(n), k):
        m = 0
        for v in S:
            m |= 1 << v
        if all((adj[v] | (1 << v)) & m == m for v in S):
            return True
    return False

def alpha(adj, n):
    best = 0
    def rec(cand, cur):
        nonlocal best
        if cur + bin(cand).count('1') <= best:
            return
        if cand == 0:
            best = max(best, cur); return
        v = (cand & -cand).bit_length() - 1
        rec(cand & ~(1 << v), cur)
        rec(cand & ~(1 << v) & ~adj[v], cur + 1)
    rec((1 << n) - 1, 0)
    return best

def stats(adj, n):
    return dict(n=n, edges=sum(bin(a).count('1') for a in adj) // 2,
                bad7=len(bad7(adj, n)), K5=has_clique(adj, n, 5),
                K6=has_clique(adj, n, 6), alpha=alpha(adj, n))

def main():
    W = load('WITNESSES.txt')
    ok = True
    print('== witnesses ==')
    n, e = W['E17']; a17 = build(e, n); s17 = stats(a17, n)
    print('E17  ', s17)
    if s17['bad7'] != 0 or s17['K5']:
        ok = False
    n, e = W['E18K6']; a18 = build(e, n); s18 = stats(a18, n)
    print('E18K6', s18)
    if s18['bad7'] != 0 or not s18['K5'] or s18['K6']:
        ok = False
    print('== adversarial controls (each corrupted witness must be rejected) ==')
    n, e = W['E17']
    controls = []
    for e_rm in ['0-1', '1-8', '12-14']:
        controls.append(('remove ' + e_rm, [x for x in e if x != e_rm]))
    for e_add in ['0-7', '0-8', '0-9']:
        controls.append(('add ' + e_add, e + [e_add]))
    controls.append(('C17 garbage', [f'{i}-{(i+1)%17}' for i in range(17)]))
    for name, edges in controls:
        a = build(edges, n)
        s = stats(a, n)
        rejected = (s['bad7'] > 0) or s['K5']
        print(f'{name:15s} bad7={s["bad7"]:5d} K5={str(s["K5"]):5s} -> {"REJECTED" if rejected else "ACCEPTED (!!)"}')
        if not rejected:
            ok = False
    print('ALL CHECKS PASSED' if ok else 'FAILURES PRESENT')
    return 0 if ok else 1

if __name__ == '__main__':
    sys.exit(main())
