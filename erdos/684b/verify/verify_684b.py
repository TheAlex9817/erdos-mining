#!/usr/bin/env python3
"""Independent exact verification for Erdős #684 / OEIS A392019 a(n).

a(n) = least k in [0,n] such that u(k) > n^2, where u(k) is the product of the
prime powers p^{v_p(C(n,k))} over primes p <= k (v_p via Legendre/Kummer exact
integer arithmetic); 0 if no such k.
"""
import sys, math, urllib.request, random, json, gzip

def vp_fact(m, p):
    s = 0
    while m:
        m //= p
        s += m
    return s

def vp_binom(n, k, p):
    return vp_fact(n, p) - vp_fact(k, p) - vp_fact(n - k, p)

def primes_upto(limit):
    s = bytearray([1]) * (limit + 1)
    s[0:2] = b'\x00\x00'
    for i in range(2, int(limit**0.5) + 1):
        if s[i]:
            s[i*i::i] = b'\x00' * (((limit - i*i) // i) + 1)
    return [i for i in range(2, limit + 1) if s[i]]

def a_exact(n, primes):
    n2 = n * n
    # incremental exact check: for each k compute u(k) from valuations for p<=k
    # valuations of C(n,k) recomputed via Legendre for primes<=k (k is small in practice)
    for k in range(0, n + 1):
        u = 1
        for p in primes:
            if p > k:
                break
            e = vp_binom(n, k, p)
            if e:
                u *= p ** e
                if u > n2:
                    return k
    return 0

def main():
    path = sys.argv[1] if len(sys.argv) > 1 else 'results/a_n_up_to_5000000.tsv'
    table = {}
    opener = gzip.open if path.endswith('.gz') else open
    with opener(path, 'rt') as f:
        for line in f:
            n, v = line.split()
            table[int(n)] = int(v)
    print('loaded', len(table), 'values; max n', max(table))

    primes = primes_upto(2000)  # a(n) < 2000 for n <= 5e6 observed

    # 1) OEIS A392019 terms via JSON
    try:
        url = 'https://oeis.org/search?q=id:A392019&fmt=json'
        raw = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0'}), timeout=30).read()
        d = json.loads(raw)
        r = d['results'][0] if isinstance(d, dict) and 'results' in d else (d[0] if isinstance(d, list) else d)
        oeis = [int(x) for x in r['data'].split(',')]
        off = int(r.get('offset','1').split(',')[0])
        mism = 0
        for i, val in enumerate(oeis):
            n = off + i
            if table.get(n) != val:
                mism += 1
        print('OEIS prefix terms:', len(oeis), 'offset', off, 'mismatches:', mism)
    except Exception as e:
        print('OEIS fetch failed:', e)

    # 2) exact independent samples
    samples = list(range(1, 201))
    rnd = random.Random(20261225)
    samples += [rnd.randint(201, min(5000000, max(table))) for _ in range(40)]
    samples += [1000, 5000, 10000, 100000, 1000000, 2000000] + ([5000000] if 5000000 in table else [])
    bad = 0
    for n in samples:
        if n not in table: continue
        val = a_exact(n, primes)
        if val != table[n]:
            bad += 1
            print('MISMATCH n=%d table=%d exact=%d' % (n, table[n], val))
    print('independent exact samples checked:', len(samples), 'mismatches:', bad)

    # 3) statistics
    nonzero = sum(1 for v in table.values() if v != 0)
    zeros = [n for n, v in table.items() if v == 0]
    mx = max(table.values())
    ats = [n for n, v in table.items() if v == mx]
    print('nonzero=%d zeros=%d zeros_list=%s' % (nonzero, len(zeros), zeros[:30]))
    print('max a(n)=%d at n=%s' % (mx, ats[:5]))

if __name__ == '__main__':
    main()
