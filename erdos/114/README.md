# Erdős #114: lemniscate length of monic polynomials

**Verdict: PARTIAL, numerical evidence only (no proof).** This run does not
solve the problem. It re-derives and numerically checks the official value
`L(z^n-1)`, confirms the n=2 case numerically (already a theorem of
Eremenko–Hayman), and runs a non-exhaustive full-space numerical search for
n=3 that found no counterexample. It also documents a numerical limitation of
the root-lift quadrature near critical collisions for n≥3.

## The problem

[erdosproblems.com/114](https://www.erdosproblems.com/114), verbatim:

> If $p(z)\in\mathbb{C}[z]$ is a monic polynomial of degree $n$ then is the
> length of the curve $\{ z\in \mathbb{C} : \lvert p(z)\rvert=1 \}$ maximised
> when $p(z)=z^n-1$?

A problem of Erdős, Herzog and Piranian (1958), also Ha74 Problem 4.10.
Known results recorded on the problem page:

- Dolzhenko (1961): `f(n) ≤ 4π n`; Pommerenke (1961): `f(n) ≪ n²`;
  Borwein (1995): `f(n) ≪ n`; Eremenko–Hayman (1999): full conjecture for
  n=2 and `f(n) ≤ 9.173 n`; Danchenko (2007): `f(n) ≤ 2π n`;
  Fryntov–Nazarov (2009): `z^n-1` is a local maximiser and
  `f(n) ≤ 2n + O(n^{7/8})`; Tao (2025): `z^n-1` is the unique maximiser
  (up to rotation/translation) for all sufficiently large n.
- The page lists a 2026 preprint ([arXiv:2611.12830](https://arxiv.org/abs/2611.12830))
  claiming the affirmative answer for all n. Its correctness was **not**
  checked here.

`f(n)` denotes the maximal length.

## Exact identity used

For monic `p` of degree n, the lemniscate `γ = {|p|=1}` maps to the unit
circle by `θ = arg p(z)`, with `dθ/ds = |p'(z)|`. The area formula gives

    L(p) = ∫₀^{2π} Σ_j |1 / p'(z_j(θ))| dθ ,      p(z_j(θ)) = e^{iθ}.

This identity is exact; it is the basis of both implementations.

## Closed form for the official value

With `z^n = 1+e^{iθ}`, `|dz/dθ| = (1/n)|1+e^{iθ}|^{1/n-1}` and all n branches
share the same modulus, so

    L(z^n - 1) = ∫_{-π}^{π} (2 cos(θ/2))^{1/n - 1} dθ
               = 2^{1/n} √π Γ(1/(2n)) / Γ((n+1)/(2n)).

The last equality was cross-checked with mpmath adaptive quadrature for
n=2..6 (`certificates/controls.txt`). Values:

| n | L(z^n-1) |
|---|----------|
| 1 | 6.283185307179586 (= 2π) |
| 2 | 7.416298709205487 |
| 3 | 9.179724222343157 |
| 4 | 11.070020517256610 |
| 5 | 13.006811381918689 |
| 6 | 14.965732189658629 |

## What was verified

1. **Controls (exact cases).** For `(z-a)^n` the lemniscate is a circle of
   radius 1, length `2π`; the corrected implementation reproduces
   `2π = 6.283185307179586` to ≤ 9e-16 for n = 1..4. Translation and rotation
   invariance of the length: agreement to ≤ 7e-15 on a random cubic.
2. **n = 1.** Every monic linear polynomial gives a circle of radius 1:
   length 2π. The assertion is trivially true.
3. **n = 2.** Translation and rotation reduce every quadratic to
   `p(z) = z² + c` with `c ∈ ℝ` real (length depends only on `|c|`). A scan of
   c ∈ [0, 2.5] (51 points) plus golden-section refinement gives the unique
   maximum at `c = 1` (numerically `r* = 0.999999999730`), with
   `L = 7.416298709...`, matching the closed form. This reproduces the known
   theorem of Eremenko–Hayman; it proves nothing new.
4. **Family `z^n - a`, a ≥ 0** (rotation reduces complex a to |a|): grid scan
   over a ∈ [0.05, 2.5] for n = 2,3,4,5 finds the maximum at `a = 1.000` in
   every case (`logs/check.log`).
5. **n = 3, full space.** Every cubic is `z³ + u z + v` after translation, and
   rotation fixes `u` real: a 3-real-dimensional parameter space. Nelder–Mead
   from 10 random starts (non-exhaustive) found the best at
   `u ≈ -1.8e-11`, `v = 0.403511658680 - 0.914974503092i` (`|v| = 1.000000`),
   i.e. a rotation of `z³ - 1`. Its computed length 9.179660040 is **below**
   the exact `L(z³-1) = 9.179724222`. No counterexample was found. This is a
   numerical search, not a proof of the n=3 case.
6. **Independent C implementation** (`code/lemniscate.c`, Durand–Kerner roots
   + Gauss–Legendre, written separately from the Python): reproduces the
   original Python values on `z²-1`, `z³-1`, `z⁴-1` to ~1e-12
   (`certificates/crosscheck_c.txt`). Both use the plain cos substitution, so
   this validates the implementation, not the accuracy at n≥3; at n=2 the C
   value 7.416298709212 is within 3e-12 of the closed form.

## Limits (read before citing)

- **Numerical only.** No interval arithmetic proof of optimality, no
  exhaustive parameter-space covering. Nothing here establishes the
  conjecture for any n beyond the known n=2 theorem.
- **n = 3 search is non-exhaustive**: 10 local optimisations, 128-node
  quadrature during search, 400-node re-evaluation.
- **n = 4, 5, 6 were not searched** (time limit); only the `z^n - a` family
  scan and the exact official values exist for them.
- **Known numerical limitation**: the root-lift quadrature loses accuracy
  near a critical value lying on the unit circle (a collision of two roots of
  `p(z)=e^{iθ}`), especially for n≥3. With 400 nodes it underestimates
  `L(z^n-1)` by ~3e-5 (n=3), ~5e-4 (n=4), ~5e-3 (n=5), ~2e-2 (n=6); the exact
  closed form is used for the official value. The bias is *against* `z^n-1`,
  which is the safe direction when hunting counterexamples, but it means
  candidate lengths within that bias of the official value are inconclusive.
  A low-node evaluation can also be badly wrong: one n=3 start reported
  22.29 at 128 nodes but 9.177 at 400 nodes.
- The first `logs/check.log` run used a malformed coefficient construction for
  the circle controls (they printed 12.57 instead of 2π); this was fixed and
  the corrected values are in `certificates/controls.txt`. The rest of that
  log (z^n-1 comparisons, invariance, family scan) is unaffected by that bug.
- Wall-clock budget was exceeded by this run; it is recorded as incomplete
  rather than dressed up.

## Files

- `code/lemniscate.py` — Python implementation: root-lift length with
  singularity-aware (multiplicity) substitution, Nelder–Mead, checks.
- `code/lemniscate.c` — independent C implementation of the same exact
  identity with Durand–Kerner roots and Gauss–Legendre quadrature.
- `logs/check.log`, `logs/scan2.log`, `logs/opt3.log` — run logs.
- `certificates/controls.txt`, `certificates/exact_values.txt`,
  `certificates/n3_best.txt`, `certificates/n3_best.npy`,
  `certificates/crosscheck_c.txt` — verified numbers and best n=3 coefficients.
- `hashes.txt` — SHA-256 of every evidence file.
