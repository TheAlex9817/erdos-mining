# Erdős problem #450 — exact finite window thresholds y(ε,n)

## What this package contains

An exact, independently verified finite table of the window threshold
`Y(ε,n)` for Erdős problem #450, for `n = 1..9` and a grid of 12 rational
values of ε.  The table has 69 finite entries and 39 entries equal to `INF`.
The largest finite threshold in the table is `Y(1/2, 9) = 170`.

* `results/table.csv` — machine-readable table (all 108 rows)
* `results/table.md` — human-readable threshold matrix, density table, witness summary
* `results/density.csv` — `L_n`, `C_n`, exact density `ρ_n = C_n/L_n`
* `results/certificates.json` — per-row period parameters and failing-window witness
* `code/compute.cpp` — exact periodicity computation
* `verify.py` — independent verification (different algorithm)
* `logs/` — commands, outputs, source snapshots and verification logs
* `reproduce.sh` — build and verification commands

## Exact definition and convention

Let

```
D_n = {n+1, ..., 2n-1}          (divisors strictly in (n,2n))

f_n(m) = 1 if some d in D_n divides m, else 0
```

The sequence `(f_n(m))` is periodic modulo

```
L_n = lcm(n+1, ..., 2n-1),
C_n = sum_{0 <= r < L_n} f_n(r),
ρ_n = C_n / L_n.
```

For a rational `ε = p/q > 0`, we define

```
W_n(a,y) = # { m in {a+1, ..., a+y} : f_n(m) = 1 }
Y(ε,n)   = min { Y >= 1 : for all y >= Y and all integers a,
                             W_n(a,y) <= (p/q) y },
```

or `Y(ε,n) = INF` if no such `Y` exists.  This is the strong all-translate,
all-window-lengths-`>=Y` reading of the problem (the reading stated on
erdosproblemaday.com and in the Formal Conjectures Lean file).  Counting a
window of `y` consecutive integers is the same as maximizing over real `x` in
the open interval `(x,x+y)`.

The problem page explicitly says the quantifier on `x` is unclear.  Under the
"all x" reading used here:

* `Y(ε,n) = INF` exactly when `ε <= ρ_n` for `n >= 2` (and `n=1` has `f ≡ 0`,
  so `Y(ε,1)=1` for every `ε>0`).
* If `ε > ρ_n`, then `Y(ε,n)` is finite and can be computed exactly from one
  period.

This is proved in `code/compute.cpp` and recorded in `results/table.md` and `body.txt`.
Note that the exact equality case `ε = ρ_n` is `INF` for `n >= 2`: every window
length `qL+1` can contain `qC+1 > ρ_n(qL+1)` ones, because `ρ_n < 1` and some
residue has `f_n=1`.

## Method (exact periodicity reduction)

Put `P(t) = sum_{m=1..t} f_n(m)` and for `ε=p/q` define

```
Q(t) = q P(t) - p t,    D0 = p L - q C.
```

A window `(s,t]` fails the bound iff `Q(t) > Q(s)`.  Periodicity gives

```
Q(jL + i) = -j D0 + h(i),   h(i) = q P(i) - p i,   0 <= i < L.
```

If `D0 <= 0` (i.e. `ε <= ρ_n`), no finite threshold exists (for `n>=2`).
If `D0 > 0`, the largest failing window length is

```
max_{m >= 0} ( m L + max { j-i : h(j)-h(i) > m D0 } ),
```

and only `m = m_top` and `m = m_top-1` need be examined, where

```
Δ = max_i h(i) - min_i h(i),    m_top = floor((Δ-1)/D0).
```

This is exact: `j-i` lies in `[-(L-1), L-1]`, so a level `m <= m_top-2` is
strictly beaten by a pair attaining `Δ` at level `m_top`.  The code also
reports a failing-window witness of length `Y-1`.

## Results

### Period data (cross-checked with OEIS A399690/A399691)

| n | L_n | C_n | ρ_n |
|---|---|---|---|
| 1 | 1 | 0 | 0 |
| 2 | 3 | 1 | 1/3 |
| 3 | 20 | 8 | 2/5 |
| 4 | 210 | 90 | 3/7 |
| 5 | 504 | 204 | 17/42 |
| 6 | 27720 | 12360 | 103/231 |
| 7 | 51480 | 21720 | 181/429 |
| 8 | 180180 | 76020 | 181/429 |
| 9 | 4084080 | 1749360 | 7289/17017 |

The fractions `ρ_n` for `n=1..9` agree exactly with the b-files of OEIS
A399690 (numerators) and A399691 (denominators).  Note `ρ_7 = ρ_8 = 181/429`
(the known coincidence for the open interval convention).

### Threshold matrix

Columns are ε; entries are `Y(ε,n)`; `INF` means no finite threshold.  Full
matrix with witnesses: `results/table.md`.

| n | 1/10 | 1/5 | 1/4 | 1/3 | 2/5 | 1/2 | 3/5 | 2/3 | 3/4 | 4/5 | 9/10 | 1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| 2 | INF | INF | INF | INF | 8 | 2 | 2 | 2 | 2 | 2 | 2 | 1 |
| 3 | INF | INF | INF | INF | INF | 14 | 4 | 3 | 3 | 3 | 3 | 1 |
| 4 | INF | INF | INF | INF | INF | 28 | 12 | 5 | 4 | 4 | 4 | 1 |
| 5 | INF | INF | INF | INF | INF | 32 | 14 | 8 | 6 | 5 | 5 | 1 |
| 6 | INF | INF | INF | INF | INF | 134 | 32 | 17 | 7 | 7 | 6 | 1 |
| 7 | INF | INF | INF | INF | INF | 78 | 27 | 14 | 10 | 8 | 7 | 1 |
| 8 | INF | INF | INF | INF | INF | 114 | 30 | 23 | 14 | 9 | 8 | 1 |
| 9 | INF | INF | INF | INF | INF | 170 | 49 | 26 | 14 | 12 | 9 | 1 |

For every finite entry with `ε < 1`, a failing window of length `Y-1` is
recorded in `results/certificates.json` and directly recounted from the
divisor definition by `verify.py`.

## Verification

`python3 verify.py` independently:

1. rebuilds `f_n` in Python directly from `D_n`;
2. recomputes `ρ_n` by exact inclusion-exclusion and checks it against the
   period count and against OEIS A399690/A399691 for `n=1..9`;
3. finds the maximum failing window length by an explicit max-width-ramp
   (monotone-stack) scan on the scaled prefix `Q(t)` over `1+m_top` periods —
   a different algorithm from the bucket/min-index formula in `compute.cpp`;
4. recounts every reported witness window by testing each integer in the
   window for divisibility by each `d in D_n`;
5. for `n <= 4` additionally brute-forces all window lengths up to `3 L_n`
   and compares the entire failing-length maximum.

Log: `logs/03_verify.log`: `checks=117, failures=0`.  Runtime ~1m31s, peak
RSS 141 MB, single thread (`nice -n 10`).

## Reproduction

From this directory:

```
nice -n 10 bash reproduce.sh
```

or manually:

```
g++ -O2 -std=c++17 -o /tmp/opencode/450/compute code/compute.cpp
nice -n 10 /tmp/opencode/450/compute results 9
nice -n 10 python3 verify.py
```

The main computation takes ~1.2 s and 124 MB peak RSS; the independent
verification takes ~1m31s and 141 MB peak RSS.  No file exceeds 100 MB.

## Sources and context

* Erdős problem #450, https://www.erdosproblems.com/450 (snapshot in
  `logs/sources/erdosproblems_450_snapshot.html`).  The page states the problem,
  flags that the quantifier on `x` is unclear, and records Cambie's two
  observations plus a claimed 2026 linear-scale proof (not verified here).
* https://erdosproblemaday.com/problem/450 (snapshot in `logs/sources/`):
  explicitly interprets the threshold as "for every `x` and every window
  length at least `y`", matching our convention.
* Formal Conjectures Lean file
  `FormalConjectures/ErdosProblems/450.lean` (snapshot in `logs/sources/`):
  defines `HasMediumDivisor`, `UniformlySparse`, `windowThreshold`.  Note its
  `localCount` uses `Finset.Ioo x (x+y)` for natural `x,y`, which counts
  `y-1` integers in the open interval; our table uses the maximal count over a
  length-`y` interval (equivalently `y` consecutive integers), so a ±1
  endpoint shift would reconcile the two formalizations.
* OEIS A399690 / A399691: numerators and denominators of `δ(n)`, the density
  of integers with a divisor in `(n,2n)` (Erdős problem #446).  Our `ρ_n` is
  exactly this `δ(n)` and matches the b-files for `n=1..9`.
* OEIS live search (`logs/00_sources.log`): no sequence of `y(ε,n)` window
  thresholds found; related divisor-gap sequence A391118 is for problem #693.
* MathMining (`https://mathmining.xyz/`, snapshot
  `logs/sources/mm_snapshot.html`): `const RAW` has 1712 rows and 531 distinct
  problems; problem 450 has 0 raw rows; NOORIG has 160 entries and none maps to
  problem 450; thealex9817 has 91 raw rows and none for problem 450.  Thus
  problem 450 is not NOORIG and has no existing thealex9817 ruby in this
  snapshot (`logs/00_sources.log`).

## Novelty and limitations

To our knowledge this is the first exact finite table of `y(ε,n)` for problem
#450.  It is a finite computational partial result only:

* Only `n=1..9` and 12 rational ε values are tabulated.  `L_10 = 232,792,560`
  makes direct period enumeration much heavier (though still within ~30 MB as
  a bitset, the exact max-window certificate would need a different optimized
  implementation); `n=10` was not attempted here.
* No asymptotic statement is proved; the problem itself remains open under
  every reading.
* The quantifier on `x`, endpoint convention (`(x,x+y)` integer vs real, `y-1`
  vs `y` integers) and the "all lengths at least y" vs "length exactly y"
  reading are genuine ambiguities on the source page.  Our table is exact for
  the explicit convention stated above.  Other readings can change values by
  a shift or make the threshold trivial.
* The claimed 2026 linear-scale proof linked from the problem page was not
  checked or formalized here.
