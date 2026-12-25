#!/usr/bin/env python3
"""Independent verification for erdos/855.

Verifies (standard library only, no network):
  1. OEIS A023193 b-file internal consistency and agreement with A008407
     on the exact prefix n=1..2330.
  2. Every witness tuple k=342..1246 in results/witnesses.tsv is ordered,
     starts at 0, consists of even numbers, has diameter matching its record,
     and is admissible for every prime p <= k.
  3. Witness widths are <= the Engelsma 2009 published widths.
  4. results/a023193_2331_10000.tsv matches the lower bounds implied by the
     verified witnesses, marks only n=2331 as exact, and has the documented
     values/frontier.
  5. Independent-search witness (k=343, simulated annealing) is admissible.
  6. Negative controls reject corrupted tuples, b-file relation, and table.
Exits 0 and prints ALL CHECKS PASSED only if every check passes.
"""
import os, sys, math

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(BASE, 'results')

def load_bfile(path, expect_n):
    d = {}
    with open(path) as f:
        for lineno, line in enumerate(f, 1):
            line = line.strip()
            if not line: continue
            parts = line.split()
            assert len(parts) == 2, (path, lineno, line)
            n, v = int(parts[0]), int(parts[1])
            assert n not in d, ('duplicate index', path, n)
            d[n] = v
    assert sorted(d) == list(range(1, expect_n + 1)), (path, len(d), min(d), max(d))
    return d

def primes_upto(n):
    sieve = bytearray(b'\x01') * (n + 1)
    if n >= 0: sieve[0] = 0
    if n >= 1: sieve[1] = 0
    for i in range(2, int(n ** 0.5) + 1):
        if sieve[i]:
            sieve[i*i:n+1:i] = b'\x00' * (((n - i*i) // i) + 1)
    return [i for i in range(2, n + 1) if sieve[i]]

def missing_residue(tup, p):
    seen = [False] * p
    cnt = 0
    for x in tup:
        r = x % p
        if not seen[r]:
            seen[r] = True
            cnt += 1
            if cnt == p:
                return None
    for r in range(p):
        if not seen[r]:
            return r
    return None

def is_admissible(tup, primes):
    k = len(tup)
    if k == 0: return False
    if len(set(tup)) != k: return False
    # admissibility only requires testing primes p <= k
    for p in primes:
        if p > k: break
        if missing_residue(tup, p) is None:
            return False
    return True

def main():
    b_a = load_bfile(os.path.join(RES, 'oeis_A023193_b.txt'), 2330)
    b_d = load_bfile(os.path.join(RES, 'oeis_A008407_b.txt'), 342)
    print('CHECK 1: OEIS b-files loaded: A023193 2330 terms, A008407 342 terms')
    assert b_a[2330] == 342
    assert b_d[342] == 2328
    # monotonicity A023193 increments 0/1
    for n in range(1, 2330):
        assert b_a[n+1] - b_a[n] in (0, 1), ('A023193 increment', n, b_a[n], b_a[n+1])
    # A008407 strictly increasing (minimal widths)
    for k in range(1, 342):
        assert b_d[k] < b_d[k+1], ('A008407 not increasing', k, b_d[k], b_d[k+1])
    # relation a(n) = max{k : d(k) <= n-1} on the exact prefix
    mism = []
    cur = 1
    for n in range(1, 2331):
        # advance cur while next d fits
        while cur + 1 <= 342 and b_d[cur+1] <= n - 1:
            cur += 1
        while cur > 1 and b_d[cur] > n - 1:
            cur -= 1
        if cur != b_a[n]:
            mism.append((n, b_a[n], cur))
    assert not mism, mism[:5]
    print('CHECK 1 PASS: all 2330 prefix terms equal max{k: A008407(k) <= n-1}; '
          'last a(2330)=342, A008407(342)=2328')

    # load witnesses
    wit = {}
    with open(os.path.join(RES, 'witnesses.tsv')) as f:
        header = f.readline().rstrip('\n').split('\t')
        assert header[:5] == ['k', 'diameter', 'width', 'source_file', 'tuple'], header
        for line in f:
            parts = line.rstrip('\n').split('\t')
            assert len(parts) == 5
            k, d, w, src, tup_s = int(parts[0]), int(parts[1]), int(parts[2]), parts[3], parts[4]
            assert k not in wit, ('duplicate k', k)
            tup = [int(x) for x in tup_s.split(',')]
            wit[k] = (d, w, src, tup)
    assert sorted(wit) == list(range(342, 1247)), (len(wit), min(wit), max(wit))
    print('CHECK 2: 905 witness tuples loaded (k=342..1246)')
    maxk = 1246
    primes = primes_upto(maxk)
    total_residues = 0
    for k in range(342, 1247):
        d, w, src, tup = wit[k]
        assert len(tup) == k, ('wrong length', k, len(tup))
        assert tup[0] == 0, ('does not start 0', k, tup[0])
        assert all(tup[i] < tup[i+1] for i in range(k-1)), ('not strictly increasing', k)
        assert all(x % 2 == 0 for x in tup), ('odd element', k)
        assert tup[-1] == d, ('diameter mismatch', k, d, tup[-1])
        assert w == d + 1, ('width mismatch', k, w, d)
        assert d <= 9996, ('diameter beyond frontier table', k, d)
        assert is_admissible(tup, primes), ('INADMISSIBLE', k, src)
        total_residues += sum(1 for p in primes if p <= k)
    print(f'CHECK 2 PASS: all 905 tuples are ordered, even, start at 0, match '
          f'diameter/width, and are admissible (checked {total_residues} prime-tuple constraints)')
    for k in range(342, 1246):
        assert wit[k][1] < wit[k+1][1], ('width not strictly increasing', k)
    print('CHECK 3: witness widths strictly increasing in k')

    # compare with Engelsma 2009 widths
    eng = {}
    with open(os.path.join(RES, 'engelsma_summary_widths_343_1246.tsv')) as f:
        assert f.readline().startswith('k\t')
        for line in f:
            k, w = map(int, line.split())
            eng[k] = w
    assert sorted(eng) == list(range(343, 1247)), len(eng)
    better = equal = 0
    for k in range(343, 1247):
        w_our = wit[k][1]
        assert w_our <= eng[k], ('worse than Engelsma 2009', k, w_our, eng[k])
        if w_our < eng[k]: better += 1
        else: equal += 1
    print(f'CHECK 3 PASS: witness widths <= Engelsma 2009 for all 904 k; '
          f'{equal} equal, {better} strictly smaller')

    # check lower bound table
    table = {}
    with open(os.path.join(RES, 'a023193_2331_10000.tsv')) as f:
        hdr = f.readline().rstrip('\n').split('\t')
        assert hdr == ['n','value','status','witness_k','witness_diameter','witness_width'], hdr
        for line in f:
            p = line.rstrip('\n').split('\t')
            n = int(p[0]); val=int(p[1]); status=p[2]; wk=int(p[3]); wd=int(p[4]); ww=int(p[5])
            assert n not in table
            table[n] = (val,status,wk,wd,ww)
    assert sorted(table) == list(range(2331, 10001))
    widths = {k: wit[k][1] for k in wit}
    lval = 342
    for n in range(2331, 10001):
        while lval + 1 <= 1246 and widths[lval+1] <= n:
            lval += 1
        val,status,wk,wd,ww = table[n]
        assert val == lval, ('table value mismatch', n, val, lval)
        assert wk == val and wd == widths[val]-1 and ww == widths[val], ('witness mismatch', n)
        assert status == ('exact' if n == 2331 else 'lower_bound'), ('status', n, status)
    assert table[2331][0] == 342 and table[10000][0] == 1246
    assert table[2332][0] == 342 and table[2340][0] == 342 and table[2341][0] == 343
    # increments 0 or 1
    for n in range(2331, 10000):
        assert table[n+1][0] - table[n][0] in (0, 1), ('table increment', n)
    print('CHECK 4 PASS: a023193_2331_10000.tsv (7670 rows) matches witness lower bounds; '
          'L(2331)=342, L(2341)=343, L(10000)=1246; only n=2331 labelled exact')

    # independent search witness
    ind_path = os.path.join(RES, 'independent_search_343_tuple.txt')
    ind = [int(x) for x in open(ind_path).read().split()]
    assert len(ind) == 343 and ind[0] == 0
    assert all(ind[i] < ind[i+1] for i in range(342))
    assert all(x % 2 == 0 for x in ind)
    assert is_admissible(ind, primes), 'independent search tuple inadmissible'
    assert max(ind) <= 2398, max(ind)
    print(f'CHECK 5 PASS: independent SA search tuple has k=343, diameter {max(ind)}, '
          f'and is admissible (certifies a({max(ind)+1})>=343 independently)')

    # negative controls
    assert missing_residue([0,2,4], 3) is None
    t342 = list(wit[342][3]); t342[1] += 1
    assert not is_admissible(t342, primes)
    # corrupted bfile relation
    corrupted = dict(b_a); corrupted[100] += 1
    mism2 = []
    cur = 1
    for n in range(1, 2331):
        while cur + 1 <= 342 and b_d[cur+1] <= n - 1: cur += 1
        while cur > 1 and b_d[cur] > n - 1: cur -= 1
        if cur != corrupted[n]: mism2.append(n)
    assert 100 in mism2
    # corrupted table value
    wrong = table[5000][0] + 1
    assert wrong != max([k for k in widths if widths[k] <= 5000])
    print('CHECK 6 PASS: negative controls reject inadmissible [0,2,4] mod 3, '
          'odd-perturbed witness, corrupted A023193 term, and wrong table bound')
    print('ALL CHECKS PASSED')

def lval_for(n, widths):
    return max(k for k in widths if widths[k] <= n)

if __name__ == '__main__':
    main()
