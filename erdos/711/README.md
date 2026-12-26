# Erdős Problem #711 — M(28) ≥ 67 (new lower bound)

## Claim

We give a new rigorous lower bound for Erdős problem #711:

```
M(28) >= 67
```

where `M(n) = max_m f(n,m)` and `f(n,m)` is the least `L` such that the open
interval `(m, m+L)` contains distinct integers `a_1, ..., a_n` with
`k | a_k` for all `1 <= k <= n`.

The value 67 equals the extrapolated formula `3n - 17 = 67` for `n = 28`
(`3 ∤ 28`). The new content is the explicit, independently verified deficient
window of 65 consecutive integers proving `M(28) >= 67`, extending the
certified frontier from `n = 27` to `n = 28`. (Prior certified exact values:
`n <= 26`; prior lower bound: `M(27) >= 64` by David Balsa, 2026-12-25.)

## Witness

Deficient window of `t = 65` consecutive integers starting at

```
a = 57399520707
```

positions `0..64`. Hall set `S = {22,23,24,25,26,27,28}` (7 moduli) has
multiples in the window only at the 6 positions

```
H = {17, 18, 21, 43, 44, 45}
```

so `|H| = 6 < |S| = 7`: a Hall deficiency, hence no system of distinct
multiples for `k = 1..28` exists in this window. Therefore `f(28, a) >= 67`
and `M(28) >= 67`.

An independent maximum bipartite matching between `k = 1..28` and the 65
window positions has size `27 < 28`.

## Method

Hall-deficiency SAT encoding (CaDiCaL 3.1.1 via python-sat), as in the David
Balsa M(27) package: one-hot residue of the window start `a` modulo each
maximal prime power `q = p^e <= n`, Hall-set variables, hit variables, and a
cardinality constraint `sum h <= sum s - 1` with `sum s >= 2`. The solver
found the witness in 20.35 s. The lower bound rests only on the explicit
witness, not on the solver.

## Verification

```
python3.14 verify.py   # stdlib only
```

Checks: listed multiples match the definition; Hall deficiency `|H|<|S|;
independent maximum matching size 27 < 28; negative control (shifted window)
fails. Result: `ALL CHECKS PASSED`.

## Files

- `results/witness.json` — explicit witness (n, t, a, S, H, multiples).
- `code/search.py` — SAT search reproducing the witness (needs python-sat).
- `code/verify.py` — copy of the independent verifier.
- `verify.py` — top-level independent verifier.
- `logs/` — commands, source snapshots, solver output.

## Limitations

- Only a lower bound `M(28) >= 67` is proved; `M(28) = 67` is not established
  (the `t = 66` UNSAT query did not finish within the time budget; see
  `logs/output/sat_n28_t66.log`).
- No claim about `M(n)` for `n >= 29`.
- Finite computational result, not a proof of the asymptotic asked in the problem.

## Novelty / Context

Prior certified exact `M(n)` values only to `n = 26`; prior lower bound
`M(27) >= 64` (David Balsa, 2026-12-25). This package adds `M(28) >= 67`.
OEIS A390246 is the diagonal `f(n,n)` (problem #710), not `M(n)`.
