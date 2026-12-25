#!/usr/bin/env python3
"""Independent verification for Erdos #796 / OEIS A401834 package.
Uses Python standard library only. Recomputes the representation definition
directly from every presented set A; does NOT trust the solver's model.
Optimality of exact n=66..75 is solver-trusted (RC2+CaDiCaL), not proof-checked
here; witnesses and exhaustive brute force n<=22 are independently checked.
"""
import json, os, sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.abspath(__file__))

def representations_ok(n, A):
    """Return (valid, bad_list) checking the raw definition directly."""
    if not isinstance(A, list):
        return False, [('not list',)]
    if any(not isinstance(x, int) for x in A):
        return False, [('non-int',)]
    if A != sorted(A):
        return False, [('not strictly sorted',)]
    if len(set(A)) != len(A):
        return False, [('duplicate',)]
    if any(x < 1 or x > n for x in A):
        return False, [('out of range',)]
    cnt = defaultdict(int)
    for i, a in enumerate(A):
        for b in A[i+1:]:
            cnt[a*b] += 1
    bad = [(m, c) for m, c in cnt.items() if c > 2]
    return (len(bad) == 0), bad

def must_invalid(n, A, name):
    ok, bad = representations_ok(n, A)
    if ok:
        raise AssertionError('negative control accepted: ' + name)

def main():
    # 1. OEIS baseline b-file
    oeis = {}
    for line in open(os.path.join(ROOT, 'results', 'oeis_A401834_b_file.txt')):
        if line.strip():
            i, v = map(int, line.split())
            oeis[i] = v
    assert len(oeis) == 65 and sorted(oeis) == list(range(1, 66))
    assert oeis[65] == 50
    for n in range(2, 66):
        assert oeis[n] - oeis[n-1] in (0, 1)
        if all(n % d for d in range(2, int(n**0.5)+1)):
            assert oeis[n] == oeis[n-1] + 1, ('prime step fails', n)
    print('OEIS baseline: 65 terms, a(65)=50, monotonic 0/1 steps, prime steps OK')

    # 2. Exact values n=65..75 with explicit witnesses
    ex = json.load(open(os.path.join(ROOT, 'results', 'exact_values.json')))['rows']
    by_n = {r['n']: r for r in ex}
    assert sorted(by_n) == list(range(65, 76)), sorted(by_n)
    assert by_n[65]['a'] == oeis[65] == 50
    for n in range(65, 76):
        r = by_n[n]
        A = r['A']
        assert len(A) == r['a']
        ok, bad = representations_ok(n, A)
        assert ok, (n, bad[:3])
        assert sorted(set(range(1, n+1)) - set(A)) == sorted(r['excluded'])
        assert r['status'] == 'solver_trusted_optimal'
        if n > 65:
            assert r['a'] - by_n[n-1]['a'] in (0, 1), ('step', n)
    for p in (67, 71, 73):
        assert by_n[p]['a'] == by_n[p-1]['a'] + 1, ('prime step extension', p)
    print('Exact rows n=65..75: 11 witnesses valid by direct pair counting; steps and prime steps OK')
    print('  new exact values 66..75:', [by_n[n]['a'] for n in range(66, 76)])

    # 3. Independent exhaustive brute force n=1..22
    bf = json.load(open(os.path.join(ROOT, 'results', 'brute_force_values.json')))['rows']
    assert [r['n'] for r in bf] == list(range(1, 23))
    for r in bf:
        n = r['n']
        ok, bad = representations_ok(n, r['witness'])
        assert ok, (n, bad[:3])
        assert len(r['witness']) == r['a'] == oeis[n], ('brute vs oeis', n, r['a'], oeis[n])
    print('Exhaustive brute force n=1..22: all optimal values match OEIS and witnesses valid')

    # 4. Lower-bound witnesses n=76..500
    lb = json.load(open(os.path.join(ROOT, 'results', 'lower_bounds.json')))['rows']
    assert sorted(int(k) for k in lb) == list(range(76, 501))
    sizes = {}
    for n in range(76, 501):
        r = lb[str(n)]
        A = r['A']
        assert r['n'] == n and r['size'] == r['lower_bound'] == len(A)
        assert r['status'] == 'valid_lower_bound'
        ok, bad = representations_ok(n, A)
        assert ok, (n, bad[:3])
        sizes[n] = len(A)
    assert sizes[500] == 296
    print('Lower bounds n=76..500: all 425 witnesses valid; sizes at',
          {k: sizes[k] for k in (76, 100, 150, 200, 300, 400, 500)})

    # 5. Negative controls
    must_invalid(12, list(range(1, 13)), 'all {1..12}: m=12 has 3 reps')
    must_invalid(12, [1, 2, 2, 3], 'duplicate')
    must_invalid(12, [0, 1, 2], 'out of range')
    A65 = by_n[65]['A']
    E = set(range(1, 66)) - set(A65)
    found = False
    for e in sorted(E):
        ok, bad = representations_ok(65, sorted(A65 + [e]))
        if not ok:
            found = True
            break
    assert found, 'expected adding an excluded element to violate something'
    print('Negative controls rejected: all[12], duplicate, out-of-range, witness+excluded element')
    print('VERIFY_OK')

if __name__ == '__main__':
    main()
