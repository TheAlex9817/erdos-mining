# Erdős Problem #390 — exact f(n) for n = 16000,17000,…,30000

**Status: PARTIAL finite computation. This does not solve Erdős Problem 390.**
Let f(n) be the least M such that n! is a product of distinct integers in (n, M].
The question whether f(n) − 2n ~ c·n/log n for a constant c remains open.

This package extends the published/verified exact frontier, whose largest n was
15000 (David Balsa, 2026-12-24), to **n = 30000** by computing exact values at
all multiples of 1000 from 16000 through 30000 (15 new checkpoints).

## Results

| n | f(n) | f(n)−2n | (f(n)−2n)·ln n / n | witness size | lower-bound certificate |
|---:|---:|---:|---:|---:|---|
| 16000 | 32361 | 361 | 0.218413 | 13778 | D(y)=1/4 |
| 17000 | 34370 | 370 | 0.212009 | 14653 | D(y)=1/6 |
| 18000 | 36395 | 395 | 0.215014 | 15530 | D(y)=1/3 |
| 19000 | 38409 | 409 | 0.212081 | 16407 | D(y)=1/6 |
| 20000 | 40432 | 432 | 0.213915 | 17284 | D(y)=7/11 |
| 21000 | 42444 | 444 | 0.210420 | 18163 | solver-trusted (D=0; MILP infeasible at 42443) |
| 22000 | 44462 | 462 | 0.209975 | 19041 | D(y)=2/9 |
| 23000 | 46488 | 488 | 0.213092 | 19918 | D(y)=2/11 |
| 24000 | 48504 | 504 | 0.211802 | 20798 | D(y)=5/11 |
| 25000 | 50518 | 518 | 0.209824 | 21678 | D(y)=1/11 |
| 26000 | 52539 | 539 | 0.210746 | 22557 | D(y)=1/8 |
| 27000 | 54571 | 571 | 0.215787 | 23437 | D(y)=1/12 |
| 28000 | 56580 | 580 | 0.212113 | 24318 | solver-trusted (D=0; MILP infeasible at 56579) |
| 29000 | 58596 | 596 | 0.211170 | 25199 | D(y)=1/2 |
| 30000 | 60606 | 606 | 0.208241 | 26083 | D(y)=2/5 |

Every row ships an explicit witness subset of (n, f(n)] whose product is exactly
n! (`results/certs/cert390-<n>.json`), so f(n) ≤ stated value is certified by
exact integer exponent arithmetic. For 13 of the 15 rows, f(n) ≥ stated value is
also certified independently of any solver by a rational LP-dual vector y with
D(y) > 0. For n = 21000 and n = 28000 the LP relaxation is feasible at f(n)−1
(D = 0), so the lower bound rests on the HiGHS MILP infeasibility proof at
f(n)−1; those two rows are labelled solver-trusted in the JSON and in the table.
No gap is left silent.

## Formulation and dual certificate

Only integers j ∈ (n, M] whose prime factors are all ≤ n can occur in a product
equal to n!; call these j the admissible candidates. With binary variables
x_j ∈ {0,1} for admissible j and A the prime-exponent matrix (rows indexed by
primes p ≤ n), exact feasibility is

    A x = b,  x_j ∈ {0,1},  b_p = v_p(n!).

The upper-bound witness is a feasible integer x; `verify.py` recomputes every
prime exponent with integer arithmetic.

For the lower bound, let f be the claimed value, J = {admissible j ∈ (n, f+50]},
c_j = 1 if j ≥ f else 0, and for a rational vector y indexed by primes p ≤ n set

    D(y) = b·y − Σ_{j∈J} max((Aᵀy)_j − c_j, 0).

If a subset of (n, f−1] had product n!, its indicator x (extended by 0 on
[f, f+50]) would satisfy Ax = b, 0 ≤ x ≤ 1, c·x = 0, and then
b·y = x·Aᵀy ≤ Σ_j max((Aᵀy)_j − c_j, 0) + c·x = Σ_j max((Aᵀy)_j − c_j, 0).
Thus D(y) > 0 forces f(n) ≥ f. The shipped y are rational roundings of HiGHS
LP duals; `verify.py` recomputes D(y) exactly with `fractions.Fraction`.

## Method and timing

Discovery used `scipy.optimize.linprog`/`milp` (SciPy 1.18.1, NumPy 2.5.5,
HiGHS) under `OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2` and
`nice -n 10`. For each n, LP feasibility binary search finds the minimal M
where a fractional solution exists (M_LP); then one MILP solves at M_LP. For
13 rows the MILP is feasible there, and the LP is infeasible at f−1, yielding
the positive rational dual certificate D(y) > 0 and exact f = M_LP. For
n = 21000 and 28000 the MILP at M_LP was infeasible; the solver then tested
M_LP+1, M_LP+2, … until a witness was found and proved infeasibility at f−1.
Total per-checkpoint compute time (LP search + MILP + dual LP, including the
gap follow-up) was about 1373 s ≈ 22.9 min for all 15 new checkpoints; n = 30000
alone took 139.4 s. All runs are logged in `logs/`.

## Verification and prefix agreement

Run:

    python3 verify.py

`verify.py` is stdlib-only and does not import the solver. It checks every
certificate's witness product/exponents exactly, recomputes D(y) exactly,
reports D>0 certification or the honest solver-trusted label, rejects
duplicate/out-of-range certificates, validates the published reference table
(183 values), checks the 169-term OEIS A193429 b-file, checks the published
sample f(20) ≤ 44 witness, and checks the prefix recomputation table if present.
The observed verification run is in `logs/verify.log`.

Published/verified reference values included in `results/reference_published.tsv`:
OEIS A193429 terms n=0..168; the reviewer-verified checkpoints of Maël Savina
(500,1000,1500,2000,2500,3000,4000,5000); and David Balsa's six values
(6000,7000,8000,9000,10000,15000). Our solver's prefix recomputation (`code/reproduce_prefix.py`, logged in
`logs/reproduce_prefix_small.log` and `logs/reproduce_prefix_large.log`) matched
all 183 published values exactly: 169 OEIS terms and 14 large checkpoints
(including n=5000,7000,15000, where the lower bound remained solver-trusted as
in the published record). `results/prefix_recompute.tsv` records this. The new
values all have n > 15000, strictly beyond the prior frontier.

## Reproduce

```
python3 -m venv /tmp/opencode/390/venv
/tmp/opencode/390/venv/bin/pip install -r code/requirements.txt
cd erdos/390
OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 nice -n 10 \
  /tmp/opencode/390/venv/bin/python code/solve_exact.py 30000
OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 nice -n 10 \
  /tmp/opencode/390/venv/bin/python code/solve_exact.py $(seq 16000 1000 29000)
# gap rows (already proved infeasible at M_LP in logs):
OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 nice -n 10 \
  /tmp/opencode/390/venv/bin/python code/solve_gap.py 21000 42441 results/certs
OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 nice -n 10 \
  /tmp/opencode/390/venv/bin/python code/solve_gap.py 28000 56576 results/certs
python3 code/make_summary.py
python3 verify.py
```

## Not checked / limitations

- Only the 15 checkpoints 16000,17000,…,30000 were computed; not every n in
  [16000,30000]. The asymptotic constant question in Erdős #390 is untouched.
- The two lower bounds at n = 21000 and n = 28000 are solver-trusted (HiGHS
  MILP infeasibility at f−1); the other 13 lower bounds are exact rational
  LP-dual certificates independent of the solver.
- No human peer review and no formal proof assistant verification. Computation
  and write-up were AI-assisted under the requester's direction.
- Correctness of the certified upper bounds and the 13 dual lower bounds does
  not depend on HiGHS; re-running the solver is only needed to rediscover values.

## Context

- Problem statement: https://erdosproblemaday.com/problem/390
- Reviewed 2026-12-05 submission (Savina): https://erdosproblemaday.com/submission/9v2qs6
  (and earlier row https://erdosproblemaday.com/submission/ateamn)
- Reviewed 2026-12-24 submission (Balsa): https://erdosproblemaday.com/submission/0kffhd
- Repository shipped with Balsa submission: https://github.com/davidbp87-droid/erdos-390-exact-f-values
- OEIS sequence: https://oeis.org/A193429 (b-file has 169 terms, n=0..168)
- MathMining page check: https://mathmining.xyz embedded problem-390 rows list
  only the two Savina rows and the Balsa row (see `logs/frontier_check.txt`);
  no submission by thealex9817 on #390 was present.
- Prior frontier (2026-12-25): exact f(n) known up to n=15000; OEIS A193429 has
  168 terms; Savina/reviewer checkpoints to n=5000. This package adds exact
  values for n=16000,17000,…,30000, extending the max verified exact n from
  15000 to 30000.
