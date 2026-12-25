# Erdős problem #675 / OEIS A401757 — computational extension

## Claim (partial)

Extends the documented A401757 table from 200 to 288 terms (88 new values):

- `a(n) = 3609452700` for `n = 201..241`;
- `a(242) = 4108797000`, and `a(n) = 4108797000` for `n = 242..288`;
- explicit lower bound `a(289) > 14108797000`.

## Definition

A401757(n) is the least positive integer `k` such that, for every `j = 1..n`,
`j` is squarefree if and only if `j + k` is squarefree.

## Documented frontier (verified 2026-12-25)

- OEIS A401757: https://oeis.org/A401757
- b-file (200 terms): https://oeis.org/A401757/b401757.txt
- Erdős problem #675: https://www.erdosproblems.com/675
- Last documented terms: `a(198) = a(199) = a(200) = 3609452700`.
- No published table beyond 200 found (OEIS b-file ends at 200).

## Method

Exact segmented squarefree sieve over `k+j`, marking every multiple of `p^2`
for primes `p <= sqrt(max(k+j))`, and comparing the squarefree flags with the
fixed pattern for `j = 1..n`.

1. **Certify the documented endpoint**: exhaustive search for `n = 200` over
   `k = 1..3609452699` finds no solution; `3609452700` satisfies `j = 1..200`.
2. **First plateau**: `K1 = 3609452700` satisfies `j = 1..241` and first fails
   at `j = 242` (`sf(242) = false`, `sf(242+K1) = true`). Since `a(200) = K1`
   is least and the condition is monotone in `n`,
   `a(n) = 3609452700` for `n = 201..241`.
3. **Second plateau**: exhaustive search for `n = 242` over
   `k = 3609452701..4108796999` finds no solution; `K2 = 4108797000` satisfies
   `j = 1..288` and first fails at `j = 289` (`sf(289) = false`,
   `sf(289+K2) = true`). Hence `a(242) = K2`, and by monotonicity again,
   `a(n) = 4108797000` for `n = 242..288`.
4. **Lower bound**: exhaustive search for `n = 289` over
   `k = 4108797001..14108797000` finds no solution; every smaller `k <= K2`
   already fails for `n = 242` or `n = 289`. Therefore
   `a(289) > 14108797000`.

## Exact results

- New terms: `n = 201..288` (88 terms).
  - `n = 201..241`: `a(n) = 3609452700`.
  - `n = 242..288`: `a(n) = 4108797000`.
- `a(289) > 14108797000`.
- Factorizations (observation only, not a classification):
  `3609452700 = 2^2*3^2*5^2*7^2*81847` and
  `4108797000 = 2^3*3^2*5^3*7^3*11^3`.

## Independent verification

- `code/search_segmented.c`: exact segmented squarefree search. Commands and
  observed outputs are in `logs/segmented_verify_a200.log`,
  `logs/segmented_search_242.log`, and `logs/segmented_search_289.log`.
  Observed: `found=0` for `n=200` below `K1`, `found=0` for `n=242` on
  `K1+1..K2-1`, one solution `K2` at `K2`, and `found=0` for `n=289` on
  `K2+1..14108797000`.
- `code/verify_squarefree.py`: independent deterministic trial-division check
  (no sieve): `K1` has 0 mismatches for `j=1..241` and first mismatch at 242;
  `K2` has 0 mismatches for `j=1..288` and first mismatch at 289.
  Output in `logs/verify_plateaus.log`.
- Prefix check by the contributor: PARI/GP recomputation of `a(1)..a(60)`
  against the b-file had 0 mismatches (`logs/prefix_1_60_pari.txt`).

## Results files

- `results/new_terms.csv`: all 88 new `(n, a(n))` entries.
- `results/plateaus.csv`: plateau summary.
- `results/witnesses_201_242.csv`: squarefree witness rows for `K1` around
  the first failure.
- `results/witnesses_K2.csv`: squarefree witness rows `j = 1..289` for `K2`.

## Limitations

- `a(289)` and later are not determined; only the exhaustive lower bound above
  is proved.
- The computation is finite and does not claim a structural classification of
  solutions.

## Novelty statement

This is an original, independently verified computational extension of the
documented A401757 frontier from 200 to 288 terms, with independently verified
endpoint `a(200) = 3609452700` and an explicit lower bound for `a(289)`.
