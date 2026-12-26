# Erdős #938 — 3-term APs among consecutive powerful numbers

## Claim

Up to `X = 10^12`, there are exactly **10** triples of consecutive
powerful numbers `(n_k, n_{k+1}, n_{k+2})` (in the ordered list of powerful
numbers, `p | n => p^2 | n`) forming a 3-term arithmetic progression
`2*n_{k+1} = n_k + n_{k+2}`. The first (smallest) is

```
1728, 1764, 1800   (common difference 36)
```

with 6 APs already present by `10^9` and 4 new APs appearing only at
`10^12`:

```
149022674775 149022848000 149023021225
260102040004 260102223752 260102407500
348796224200 348796548100 348796872000
697592448400 697593096200 697593744000
```

Counts of powerful numbers checked: 2,158,391 at `10^12`.

## Definition and convention

- Powerful number (definition 1): if prime `p | n` then `p^2 | n`. `1` included.
- "Consecutive" means three adjacent terms in the increasingly sorted list of
  all powerful numbers `<= X`.
- AP condition: `2*n_{k+1} = n_k + n_{k+2}`.

## Method

1. Sieve primes up to `floor(sqrt(X))`.
2. Recursively generate all powerful numbers `<= X`: for primes in increasing
   order choose exponent `0` or `>=2`, multiplying by `p^e`.
3. Sort and deduplicate (unique factorization guarantees no duplicates).
4. Scan every consecutive triple for `2*b == a+c`.

Complexity: enumeration `O(N)` with `N ~ 2.16e6` at `X=1e12`; feasible in C++.

Code: `code/census.cpp`. Compile: `g++ -O2 -std=c++17 code/census.cpp -o census`.
Run: `./census 1000000000000 results/ap_1e12.txt`.

## Independent verification

`code/verify.py` independently re-enumerates powerful numbers up to `X` in
Python (different implementation), recomputes all AP triples, checks
consecutiveness by index, the AP equation, and powerfulness by direct
prime factorization. It also cross-checks the enumeration against the
`a^2 b^3` method for small `X`. Result: `VERIFICATION: PASS` for
`X=10^12` (2,158,391 powerful numbers, 10 APs).

## Sources (fetched 2026-12-26 UTC)

- https://www.erdosproblems.com/938
- https://mathmining.xyz (submission rbk3h7, Friedrich Eibl, 2026-12-16, PARTIAL/VERIFIED)
- https://oeis.org/A001694 (powerful numbers)
- https://oeis.org/A076446 (differences of consecutive powerful numbers)
- Snapshots and SHA256 in `logs/source_snapshots/` and `logs/source_sha256.txt`.

## Not checked

Bounds beyond `10^12`; non-consecutive triples; 4-term progressions (Erdős #937).
