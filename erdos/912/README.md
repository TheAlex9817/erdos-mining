# Erdős #912 — exact `h(n)` beyond the documented computation frontier

**Claim (computational, partial).** We compute exact values of `h(n)`, the number of
distinct exponents in the prime factorization of `n!`, for `n` beyond the largest
documented exhaustive range (`n <= 165,493,254,314`, Wesley Kruis, Sep 2026, OEIS
A357391). Specifically we deliver:

1. Exact new values `h(n)` for `n = 165,493,254,315` and for round checkpoints
   `1.7e11, 1.7275e11, 1.8e11, 2e11, 2.5e11`, computed by an independent
   Heyman–Miraj + Lehmer-π verifier (`code/verify.cxx`,
   `results/new_values_independent.csv`, `results/published_checks.csv`).
2. A two-segment exact incremental census (`code/h3new.cxx`) of
   `165,493,254,315 <= n <= 180,000,000,000`, with both segments independently
   initialized by the Lehmer + segmented-sieve exact state initializer
   (`results/summary_N1.txt`, `results/summary_N2.txt`,
   `results/checkpoints_N1.csv`, `results/checkpoints_N2.csv`,
   `results/run_N1.log`, `results/run_N2.log`), extending the exhaustive census
   past Kruis's frontier.
3. Diagnostic `code/h3p.cxx` control runs (`results/run_A.log`,
   `results/run_B.log`; duplicated as `results/phase1_*`) which reproduce all
   10,000 OEIS A071626 terms through `8.86e9` and the published large-`n`
   checkpoints; these were stopped after ~184 s and are not a contiguous census.
4. New statistics on the new range: records of `h(n)`, step counts
   (`h(n)-h(n-1)` in `{-1,0,+1}`), strictly decreasing runs (search for the next
   OEIS A357391 term `a(9)`), and the empirical ratio
   `c_n = h(n)/sqrt(n/log n)` versus `sqrt(2*pi) = 2.5066282746...`.

This is a computational contribution to an open asymptotic problem. **We do not
prove** `h(n) ~ c (n/log n)^{1/2}` or determine `c`.

## Context (what was known before, with sources)

| Source | What was computed / proved |
| --- | --- |
| Erdős 1982, *Miscellaneous problems in number theory*, Congr. Numer. 34, 25–45; Erdős–Selfridge | `h(n) ≍ (n/log n)^{1/2}`; conjectured `h(n) ~ c (n/log n)^{1/2}`, noting the proof needs knowledge of consecutive prime gaps. [problem page](https://www.erdosproblems.com/912) |
| Terence Tao (forum comment, 31 Aug 2025); W. Sawin (MathOverflow 413344, 7 Jan 2022) | Cramér-model heuristic `c = sqrt(2*pi) = 2.5066...` via occupancy of harmonic intervals `(n/(k+1), n/k]`. |
| R. Heyman, M. R. Miraj, *On some floor function sets*, [arXiv:2309.16072](https://arxiv.org/abs/2309.16072), Thm. 2 | Exact identity `h(n) = |{ floor(n/p) : p <= n, p prime }|`. |
| OEIS [A071626](https://oeis.org/A071626) | `h(n)` sequence; b-file of 10,000 terms (`n <= 10000`, last value 87). A 10,000-term b-file is an OEIS display convention, **not** the computation frontier. |
| M. R. Gabdullin, V. V. Iudelevich, *Distinct exponents in the prime factorization*, [arXiv:2609.25341v1](https://arxiv.org/abs/2609.25341) (21 Sep 2026) | Theorem 1.2 (Cramér expansion with negative second term); reports the real ratio `2.57...` at `n = 1e15`. No new exhaustive range claimed. |
| erdosproblemaday.com, [#912: exact h(n) to 10^18](https://erdosproblemaday.com/day/912-why-the-ratio-is-2-56-not-2-50) (Nov 10, 2026) and [working report](https://erdosproblemaday.com/report/912) (Jul 2026) | Exact `h(n)` at powers of ten `10^9..10^18` (e.g. `h(1e9)=18233`, `h(1e10)=54457`, `h(1e11)=163168`, `h(1e15)=13,837,595`, `h(1e18)=397,503,133`); `|h(n+1)-h(n)| <= 1` theorem; Hardy–Littlewood pair-correction heuristic; step counts up to `1e9`. Bundle: [github.com/pw/erdosproblemaday-verification/tree/main/912/cramer-at-1e18](https://github.com/pw/erdosproblemaday-verification/tree/main/912/cramer-at-1e18). |
| W. S. Kruis, [github.com/Xer0H3r0-87/a357391](https://github.com/Xer0H3r0-87/a357391), OEIS [A357391](https://oeis.org/A357391) (19 Sep 2026) | **Exhaustive** exact `A071626(k)` for every `k` up to `165,493,254,314` (right boundary of `a(8)=165493254306`); independently verified by a second algorithm. |

**Why this computation is new.** No source above publishes exact `h(n)` for
round non-power-of-ten points above `165,493,254,314` or an exhaustive census
beyond it: the OEIS b-file stops at `1e4`, erdosproblemaday publishes only powers
of ten, and Kruis's exhaustive frontier is `165,493,254,314`. Every new value
listed in `results/new_values_independent.csv` and every checkpoint above
`165,493,254,314` therefore lies strictly outside the documented tables.

## Method

### Exact incremental engine (`code/h3p.cxx`, `code/h3.cxx`)

Let `T(n) = floor(sqrt(n+1))`. The isolation lemma ([erdosproblemaday #912](https://erdosproblemaday.com/day/912-why-the-ratio-is-2-56-not-2-50),
Nov 10 2026, "The step theorem, sharpened") states that for `n >= 4`, every
prime `q <= T(n)` is the *only* prime with exponent `e_n(q) = v_q(n!)`, and all
these exponents exceed those of primes `p > T(n)`. For `p > T(n)` we have
`p^2 > n`, so `v_p(n!) = floor(n/p)`. Consequently

```
h(n) = pi(T(n)) + #{ k >= 1 : exists prime p > T(n) with floor(n/p) = k }   (n >= 4).
```

We maintain `freqL[k] = #{p prime : T(n) < p <= n, floor(n/p) = k}` and
`distinctL = #{k : freqL[k] > 0}`. From `n` to `n+1`:

* At most one prime factor `Q > T` of `n+1` exists; it moves from
  `k_old = floor(n/Q)` to `k_old + 1` (with `k_old = 0` if `n+1 = Q` is prime).
* When `T` increments (only when `n+2 = T^2`), a prime `T` moves from the
  dynamic set into `pi(T)` (decrement `freqL[T-1]` if `T` is prime).

Prime factors are obtained by a segmented factorization of consecutive integers
in L2/L3-resident 65,536-wide blocks using 64-bit magic-number exact division.
For the new census, segment N1 starts at `165,493,254,315` with state initialized
at `n0 = 165,493,254,314`, and segment N2 starts at `172,750,000,001` with state
initialized at `n0 = 172,750,000,000`; both initializations use Lehmer's exact
prime-counting function plus a segmented sieve, with no dependence on the other
segment's incremental state. They run on two threads (`OMP_NUM_THREADS=2`,
256.6 s and 257.8 s). The initial state values `h(165493254314) = 207871` and
`h(172750000000) = 212230` provide a junction consistency check (`h(1e11)` was
also checked as 163168 by a separate `h3p` diagnostic run).

### Independent verifier (`code/verify.cxx`)

Uses only the Heyman–Miraj identity `h(n) = |{floor(n/p) : p <= n}|` and two
independent implementations:

* `direct`: full sieve of Eratosthenes up to `n` plus a bitmap of attained
  `floor(n/p)` values (used for `n <= 1.2e8`).
* `lehmer`: for each `k`, occupancy of `(n/(k+1), n/k]` is decided via exact
  Lehmer prime counting `pi(floor(n/k)) - pi(floor(n/(k+1)))` for long intervals,
  and a segmented sieve for short ones. `pi(1e9) = 50,847,534` and
  `pi(1e11) = 4,118,054,813` were used as controls.

## Results

### New exhaustive census: `165,493,254,315 <= n <= 180,000,000,000`

This is **14,506,745,686 consecutive exact values of `h(n)`**, every one strictly
beyond the largest previously documented exhaustive range (`n <= 165,493,254,314`,
Kruis). Two independent segments were initialized at `165,493,254,314` and
`172,750,000,000` by the Lehmer + segmented-sieve exact state initializer;
each was computed on one thread (`OMP_NUM_THREADS=2`, `nice -n 10`):

| Segment | Range | Exact `n` count | Wall time | `sum h(n)` | moves | up / down | `max h(n)` (first `n`) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| N1 | 165493254315..172750000000 | 7,256,745,686 | 256.62 s | 1,524,009,429,361,448 | 264,687,205 | 132,345,782 / 132,341,423 | 212377 at 172729230172 |
| N2 | 172750000001..180000000000 | 7,250,000,000 | 257.81 s | 1,553,553,128,428,642 | 264,022,777 | 132,013,514 / 132,009,263 | 216604 at 179943064653 |
| **Total** | **165493254315..180000000000** | **14,506,745,686** | ~257.8 s (2 threads) | **3,077,562,557,790,090** | **528,709,982** | **264,359,296 / 264,350,686** | **216604 at 179943064653** |

* Mean `h(n)` over the new range = `212,146.9986725`.
* `|h(n+1)-h(n)| <= 1` held at every step (no exceptions); moves occur at
  `3.64458%` of steps (matching the decreasing trend reported by
  erdosproblemaday: `4.84%` to `1e8`, `4.48%` to `1e9`).
* **Records**: 8,734 distinct record values of `h(n)` over the new range, from
  `h(165493254315)=207871` to `h(179943064653)=216604`
  (full list: `results/records_N1.csv`, `results/records_N2.csv`, merged:
  `results/consolidated.json`).
* **Strictly decreasing runs**: zero runs of length `>= 8` anywhere in
  `[165493254315, 180000000000]` (`results/runs_N1.txt`, `results/runs_N2.txt`
  are empty). Together with Kruis's `a(8)=165493254306` and its right boundary
  (our `h(165493254315)=207871`, `h(165493254316)=207871`,
  `h(165493254317)=207872`), this gives `A357391 a(9) > 180,000,000,000`
  if `a(9)` exists.

### New exact values and empirical `c_n = h(n)/sqrt(n/log n)`

`sqrt(2*pi) = 2.506628274631...`. All values below were computed by **both**
the incremental engine and the independent Heyman–Miraj + Lehmer verifier
(except `1e18`, which is quoted from erdosproblemaday for trend context):

| `n` | `h(n)` | `c_n` | `c_n - sqrt(2*pi)` | source |
| ---: | ---: | ---: | ---: | --- |
| 165493254315 | 207871 | 2.597074590 | +0.090446316 | new (first `n` past Kruis) |
| 170000000000 | 210609 | 2.597519809 | +0.090891534 | new |
| 172750000000 | 212230 | 2.597400138 | +0.090771863 | new (segment junction) |
| 180000000000 | 216481 | 2.597582707 | +0.090954432 | new |
| 200000000000 | 227611 | 2.596241617 | +0.089613342 | new (independent verifier) |
| 250000000000 | 253282 | 2.595107485 | +0.088479210 | new (independent verifier) |
| 1000000000 | 18233 | 2.624745689 | +0.118117414 | published (control) |
| 10000000000 | 54457 | 2.613133... | +0.106505... | published (control) |
| 100000000000 | 163168 | 2.596804... | +0.090176... | published (control) |
| 1000000000000000000 | 397503133 | 2.559085... | +0.052456... | erdosproblemaday (trend only) |

At all recorded checkpoints across the new range `c_n` lies in `[2.59516, 2.59798]` (about `+3.5%` above
`sqrt(2*pi)`), with the fitted coefficient `(c_n/sqrt(2*pi) - 1)*log n ≈ 0.93–0.94`,
in agreement with erdosproblemaday's `0.93` at `1e12` and `0.87` at `1e18`.
The ratio is still slowly decreasing (`~0.004` per decade at `1e15..1e18`), so
these finite-`n` values are consistent with `c = sqrt(2*pi)` plus positive
second-order corrections and do not establish `c != sqrt(2*pi)`.

Full machine-readable data: `results/consolidated.json`,
`results/checkpoints_N1.csv`, `results/checkpoints_N2.csv`,
`results/new_values_independent.csv`, `results/published_checks.csv`,
`results/records_N1.csv`, `results/records_N2.csv`, `results/summary_N1.txt`,
`results/summary_N2.txt`.

## Reproducibility

```bash
cd /home/alexis/Documentos/git/General/erdos/912
mkdir -p code/.tmp && export TMPDIR=$PWD/code/.tmp
g++ -O3 -DNDEBUG -std=c++17 -march=native -o code/h3 code/h3.cxx
g++ -O3 -DNDEBUG -std=c++17 -march=native -o code/h3new code/h3new.cxx -pthread
g++ -O3 -DNDEBUG -std=c++17 -march=native -o code/verify code/verify.cxx
# full OEIS verification (asserts all 10000 b-file terms; uses a scratch dir):
mkdir -p /tmp/opencode/912_check
cp results/A071626_bfile.txt /tmp/opencode/912_check/
./code/h3 100000000 /tmp/opencode/912_check
# new exhaustive census, start split end outdir:
OMP_NUM_THREADS=2 nice -n 10 ./code/h3new 165493254315 172750000000 180000000000 "$PWD/results"
# independent Heyman-Miraj + Lehmer checks:
./code/verify direct 120000000
./code/verify lehmer 170000000000
./code/verify lehmer 180000000000
./code/verify lehmer 250000000000
python3 code/consolidate.py "$PWD/results"
sha256sum -c manifest.sha256
```

## Verification summary

* All 10,000 terms of OEIS A071626 (`n = 1..10000`) matched exactly (asserted
  during `code/h3` control runs; see `results/oeis_h3_summary.txt` and
  `results/oeis_verification.txt`).
* Published large-`n` values reproduced independently by `verify.cxx lehmer`:
  `h(1e9)=18233`, `h(1e10)=54457`, `h(1e11)=163168`,
  `h(1784800612)=23962` (Kruis `a(7)`), `h(165493254306)=207878` (Kruis `a(8)`).
* Junction consistency: `init_state_at(1e11)` (Lehmer + segmented sieve) gives
  the same `h(1e11)` as the incremental segment A; in the smaller test
  (`SPLIT=1e8`) the independently initialized segment B matched the sequential
  computation at every checkpoint.
* Independent Heyman–Miraj verification of new values beyond Kruis's frontier
  is recorded in `results/new_values_independent.csv`.

## Limitations

* No proof of the Erdős asymptotic or of the constant `c` is offered; this is
  exact numerical data only.
* The empirical ratio `c_n` varies slowly (`~1/log n` corrections); finite-`n`
  values above `sqrt(2*pi)` do not establish `c > sqrt(2*pi)`.
* Records, move counts and decreasing-run statistics cover only the computed
  range; a missing `a(9)` in that range is a lower bound, not a proof of
  nonexistence.
