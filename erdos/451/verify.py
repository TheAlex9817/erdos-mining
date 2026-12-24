#!/usr/bin/env python3
"""Independent verification for Erdős #451 / OEIS A386620 results.

Checks, for each claimed pair (n, N):
  1. N > 2n;
  2. residue criterion: for every prime p with n < p < 2n,
     N mod p is 0 or > n;
  3. direct product criterion: gcd(N - i, P) == 1 for i = 1..n,
     where P = prod_{n < p < 2n} p (exact, avoids factoring N - i).

Also checks every published term a(1)..a(209) from the OEIS b-file copy.
Usage: python3 verify.py [results/new_terms.json]
"""
import json, math, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

def is_prime(x):
    return x >= 2 and all(x % d for d in range(2, math.isqrt(x) + 1))

def window_primes(n):
    return [p for p in range(n + 1, 2 * n) if is_prime(p)]

def valid_residue(n, N, primes):
    if N <= 2 * n:
        return False
    return all((r := N % p) == 0 or r > n for p in primes)

def valid_product(n, N, primes):
    if N <= 2 * n:
        return False
    P = math.prod(primes)
    return all(math.gcd(N - i, P) == 1 for i in range(1, n + 1))

def check(n, N, label=''):
    ps = window_primes(n)
    r1 = valid_residue(n, N, ps)
    r2 = valid_product(n, N, ps)
    if r1 != r2:
        raise AssertionError(f'{label}: residue/product mismatch at n={n}, N={N}')
    if not r1:
        raise AssertionError(f'{label}: INVALID at n={n}, N={N}')
    return len(ps)

def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / 'results' / 'new_terms.json'
    bfile = HERE / 'results' / 'b386620.txt'
    npub = 0
    for line in bfile.read_text().splitlines():
        if not line.strip(): continue
        n, v = map(int, line.split())
        check(n, v, 'published')
        npub += 1
    print(f'published b-file OK: {npub} terms (n=1..{npub})')
    data = json.loads(path.read_text())
    assert data.get('sequence') == 'OEIS A386620 / Erdos 451'
    for rec in data['terms']:
        n = int(rec['n']); N = int(rec['value']); floor = int(rec['floor'])
        assert N > floor, (n, N, floor)
        npr = check(n, N, 'new')
        print(f'new term n={n}: N={N} valid (residue + product criteria, {npr} primes, floor={floor})')
    print('ALL_CHECKS_OK')

if __name__ == '__main__':
    main()
