# Erdős Problem #681 — Computational census up to 10^8

## Claim

For each integer `n` in `1 <= n <= 10^8`, we determined whether there exists `k >= 1` such that `n+k` is composite and its least prime factor `p(n+k)` satisfies `p(n+k) > k^2`. We report the exact census of exceptions, the largest exception found, and the maximum minimal witness `k`.

Result summary:

- Range checked: `1 <= n <= 100,000,000`
- `n` with a witness: `99,340,142`
- Exceptions (no witness): `659,858`
- Largest exception `<= 10^8`: `99,999,562`
- Maximum minimal witness `k`: `99`, at `n = 98,823,382` (`m = 98,823,481`)
- `k = 1` works exactly when `n+1` is composite.

This is a finite computational census, not a proof of the asymptotic conjecture.

## Exact definition checked

For integer `n >= 1` and `k >= 1`, let `m = n+k`. We need:

1. `m` composite.
2. `p(m) > k^2`, where `p(m)` is the least prime factor of `m`.

A search for `k` can stop once `k^4 >= n+k`, because for composite `m`, `p(m) <= sqrt(m)`, so `p(m) > k^2` implies `k^2 < sqrt(m)`, i.e. `k^4 < m = n+k`.

## Method

- Computed smallest prime factor (spf) up to `N + Kmax` with `N = 10^8` using a sieve.
- For each `n`:
  - If `n+1` is composite, record `k = 1`.
  - Otherwise scan `k = 2,3,...` while `k^4 < n+k`, checking composite `m=n+k` with `spf(m) > k^2`.
  - If none found, record `n` as an exception.
- Stored full exception list and distribution of minimal `k`.

Code: `code/scan_1e8.py`. A smaller run to `10^7` is in `code/scan.py`.

## Independent verification

- `code/verify.py` independently checks 200 random exceptions from the `10^8` list by trial division; 0 false positives.
- It also independently recomputes witnesses for 2000 random `n <= 10^7` and verifies each returned `(n,k)` satisfies the definition; 0 mismatches.
- The sieve-based scan and the trial-division verifier are separate implementations.

## Reproduction

```bash
cd /home/alexis/Documentos/git/General/erdos/681
nice -n 10 python3 code/scan_1e8.py
nice -n 10 python3 code/verify.py
```

## Context / novelty

- Problem statement: https://www.erdosproblems.com/681
- Related OEIS entry: https://oeis.org/A389680 (its definition asks for no `i > 1` witness; since `k = 1` works whenever `n+1` is composite, our `k >= 1` exceptions are a subset with `n+1` prime and are not the same sequence). No published census to `10^8` was found for the problem-statement `k >= 1` version.
- MathMining: https://mathmining.xyz

The related OEIS variant uses `i > 1`; our contribution is the exact `k >= 1` census to `10^8` with counts, exception list and maximal minimal witnesses.

## Limitations

- Computational, not a proof.
- Exceptions persist throughout the checked range; the conjecture's "sufficiently large" threshold, if finite, is beyond `10^8`.
- Only minimal `k` distribution is stored, not a full `k(n)` table.
- Package stores the exception list (659,858 integers) and summary JSON.
