# Erdős Problem #415: ordering patterns in consecutive Euler phi values

## Claim

Partial. We provide an independent exact finite computation of `F(n)` for Euler's totient
function under both strict and weak ordering conventions, together with first-occurrence
thresholds, missing-pattern data, and independent brute-force checks. This does not prove
the asymptotic theorems in the literature.

## Exact definitions

Let `phi = Euler's totient function`.

For a block `phi(m+1), ..., phi(m+k)` with `m >= 1` and `m+k <= n`:

- **Strict distinct ranks**: the block counts only if all `k` values are distinct. Its pattern
  is the permutation of `{0,...,k-1}` obtained by replacing each value by its rank among
  the sorted values. There are `k!` such patterns.
- **Weak order with ties**: equal values receive the same rank. The pattern is the
  standardized rank tuple over an initial segment of ranks. There are the ordered Bell
  (Fubini) numbers many such patterns.

`F_strict(n)` is the largest `k` such that all `k!` strict patterns occur in some block with
`m+k <= n`. `F_weak(n)` is the largest `k` such that all weak patterns of length `k`
occur.

## Published context and frontier

- Problem statement and discussion: https://www.erdosproblems.com/415
- Discussion thread: https://www.erdosproblems.com/forum/discuss/415
- Pollack, Pomerance, Treviño, longest decreasing run asymptotic: cited on the problem page.
- Chojecki, "Consecutive totient patterns" (July 13, 2026): https://www.ulam.ai/research/erdos415-sol.pdf
- April circulation draft: https://www.ulam.ai/research/erdos415.pdf
- Formal claim summary: https://erdosproblems.ai/wiki/problems/arithmetic_functions/E0415/claims/2026_04_19_chojecki
- OEIS status on the problem page: "Possible" (no exact finite `F(n)` table identified).

No exact finite `F(n)` table was found in the checked sources. The checked finite result is
Chojecki's Appendix A sieve, which verifies that only 15 of the 24 strict patterns of length 4
occur by 826, with the strictly decreasing length-4 block first occurring at block start 823 (ending at n=826 in our indexing).

## Method

1. Exact linear sieve for Euler's totient up to `N`.
2. Sliding windows over `phi(2..N)`.
3. Pattern canonicalization by relative order, strict and weak.
4. Exhaustive pattern sets for each length.
5. Independent brute-force direct totient computation and pattern check for small `N`.
6. Second implementation recomputed checkpoints.

Commands used are recorded in `logs/`.

## Exact results through N = 10,000,000

Strict convention:

- `F_strict(10,000,000) = 3`
- First reach `k=2`: n = 6
- First reach `k=3`: n = 315
- `k=4` not reached by 10,000,000
- No additional strict length-4 patterns appear between 1,000,000 and 10,000,000 (still 18/24)
- Strict decreasing length-4 first occurs at n = 826
- Seen strict patterns by 1,000,000: k=3: 6/6; k=4: 18/24; k=5: 45/120
- Missing strict length-4 patterns by 1,000,000:
  `(0,1,3,2), (0,2,3,1), (1,0,3,2), (1,3,2,0), (2,3,0,1), (2,3,1,0)`
- Last strict length-3 pattern to appear is the decreasing pattern `(2,1,0)` at n = 315

Weak convention:

- `F_weak(10,000,000) = 3`
- First reach `k=2`: n = 6
- First reach `k=3`: n = 5,188
- `k=4` not reached by 10,000,000
- No additional weak length-4 patterns appear between 1,000,000 and 10,000,000 (still 43/75)
- Seen weak patterns by 1,000,000: k=3: 13/13; k=4: 43/75
- Missing weak length-4 patterns by 1,000,000: 32 of 75 (listed in results/logs)
- Last weak length-3 pattern to appear is the all-equal pattern `(0,0,0)` at n = 5,188

## Tests of the problem's questions

1. `F(n) = (c+o(1)) log log log n` for positive `c`: finite data alone cannot decide the
   asymptotic. The published strict asymptotic is `log_3 n / log_6 n + ...`, so the answer is no
   for positive `c`.
2. First missing pattern always reverse-decreasing: no. The strict decreasing length-4 pattern
   first occurs at 826, while other length-4 patterns are still missing.
3. Natural ordering most likely: no under the density reading for `k=2`; the natural weak
   ordering `(phi(1),phi(2)) = (1,1)` has density 0, while each strict ordering has density 1/2.

## Independent verification

- Direct totient computation matched the sieve for the first 5,000 values (0 mismatches).
- Independent recomputation reproduced strict first reach `k=3` at 315 and weak first reach
  `k=3` at 5,188.
- Strict decreasing length-4 first occurrence at 826 matches the published counterexample.

## Limitations

- `F(n)` remains 3 through 10,000,000 under both conventions; `k=4` is not fully observed.
- Finite computations do not establish asymptotic constants.
- Weak convention uses ordered Bell pattern counts; this is one natural reading of "allow equality."

## Novelty

This computation independently reproduces and extends the finite counterexample at 823-826 through
10,000,000, with explicit missing-pattern sets and independent checks. It is a finite-data
contribution, not a new proof.
PY