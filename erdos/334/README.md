# Erdős Problem #334 / OEIS A062241 — first-ruby computational package

## Claim (partial)

This package records the live frontier for Erdős problem #334 and a certified
partial result toward the next terms of OEIS A062241.

* OEIS A062241 is published through `a(29) = G(109) = 2570169839` (b-file
  `n=0..29`).  A reader submission on erdosproblemaday.com (`axuvqc`,
  `jartox11`, 2026-12-23, PARTIAL) claims the five new terms
  `a(30)..a(34)` for `y = 113,127,131,137,139`, namely
  `G(113)=G(127)=328878692999`, `G(131)=513928659191`,
  `G(137)=844276851239`, `G(139)=1043702750999`.  The site's own review
  (2026-12-24) reproduced the upper bounds and sampled the lower-bound census
  but did not run the author's exhaustive census.  The live `erdosproblems.com/334`
  page states the problem in asymptotic form and gives Balog's bound.
* For the next three prime indices, we verify explicit negative-pseudosquare
  obstructions:
  `G(149) <= 4306732833311`, `G(151) <= 8402847753431`,
  `G(157) <= 47375970146951`.
  The certificates list, for every odd prime `q <= y`, an explicit `r_q` with
  `r_q^2 == -M (mod q)`, together with `M == 7 (mod 8)`; Lemma A then proves
  non-representability.  These are explicit finite witnesses.
* We also run a single-threaded exhaustive census at `y = 149` from the prior
  frontier `1043702750999` up to `2000000000000`
  (`results/census149_summary.txt`), finding no non-representable odd integer
  without a prime factor `<= 149`.  Thus every integer in
  `[1043702750999, 2000000000000)` is a sum of two positive 149-smooth
  integers.  Combined with the cited published prefix
  `[2, 1043702750999)` this gives `G(149) > 2000000000000`, and because
  149-smooth integers are also 151- and 157-smooth, also
  `G(151) > 2000000000000` and `G(157) > 2000000000000` (conditional on the
  cited prefix below 1043702750999).
* We do **not** certify equality `G(y) = M(y)` for `y = 149,151,157`.  The
  remaining interval `[2000000000000, M(149))` was not searched, and no
  census was run at `y = 151` or `y = 157`.  `body.txt` ends with
  `claim=partial`.

## Definition and notation

Let `P^+(1)=1` and let `P^+(m)` be the greatest prime factor of `m > 1`.
An integer is `y`-smooth if `P^+(m) <= y`.  Define

```
S_y = {m >= 1 : P^+(m) <= y},
G(y) = min {n >= 2 : n not in S_y + S_y},
F(n) = min_{1 <= a < n} max(P^+(a), P^+(n-a)).
```

Then `G(y) = min{n >= 2 : F(n) > y}`.  OEIS A062241 is indexed with
`a(0)=G(1)=3` (taking 1 as the zeroth prime) and for `k >= 1`,
`a(k) = G(prime(k))` with `prime(1)=2`.  In particular the next prime indices
after `k=34` (`prime(34)=139`) are `k=35,36,37` with primes `149,151,157`.

The finite table `G(y)` is the inverse of the best nondecreasing `f(n)` in
Erdős's problem: every `n` is a sum of two positive `f(n)`-smooth integers
iff `n < G(f(n))` for all `n`.

## Frontier table found from live sources (accessed 2026-12-25)

| k / prime y | value | status / source |
|---|---|---|
| `a(0)=G(1)` .. `a(29)=G(109)` | `3 .. 2570169839` | OEIS A062241 b-file (published; last term 2010) |
| `a(30)=G(113)`, `a(31)=G(127)` | `328878692999` | claimed by submission `axuvqc` (2026-12-23), PARTIAL; site review sampled lower bound |
| `a(32)=G(131)` | `513928659191` | same claimed source |
| `a(33)=G(137)` | `844276851239` | same claimed source |
| `a(34)=G(139)` | `1043702750999` | same claimed source |
| `y=149 (a(35))` | `2000000000000 < G(149) <= 4306732833311` | lower bound: this census (conditional prefix); upper bound: A045535(34) + explicit certificate |
| `y=151 (a(36))` | `2000000000000 < G(151) <= 8402847753431` | lower bound: same 149-smooth census; upper bound: A045535(35) |
| `y=157 (a(37))` | `2000000000000 < G(157) <= 47375970146951` | lower bound: same 149-smooth census; upper bound: A045535(36) |

The published OEIS sequence agrees with A045535(k-1) through `k=29`; the
question in A062241 whether this agreement is a coincidence or theorem remains
open.  The prior submission claims agreement through `k=34` but its exhaustive
lower bound was only sampled by the site review.

## Lemmas used

**Lemma A (negative-pseudosquare obstruction).** Let `M == 7 (mod 8)` and
suppose `-M` is a nonzero quadratic residue modulo every odd prime `q <= y`.
Then `M` is not a sum of two positive `y`-smooth integers, hence
`G(y) <= M`.

Proof sketch: the hypotheses give `M` coprime to every odd prime `<= y`, and
`(q/M) = (-M/q) = 1` for every odd `q <= y` by quadratic reciprocity; also
`(2/M)=1` for `M == 7 (mod 8)`, while `(-1/M)=-1` for `M == 3 (mod 4)`.  If
`M=a+b` with `a,b` `y`-smooth then `gcd(b,M)=1` and the Jacobi symbol is
multiplicative, giving `1 = (b/M) = (-a/M) = (-1/M)(a/M) = -1`, a
contradiction.  (The full version also appears in the erdosproblemaday.com
working report of 2026-07-28.)

**Lemma B (only numbers without small prime factors matter).** If every
`n in [2,N)` with no prime factor `<= y` is a sum of two positive `y`-smooth
integers, then so is every `n in [2,N)`.  Proof by induction: if `p <= y`
divides `n`, then either `n=p=1+(p-1)` or `n/p < n` and multiplying a
representation of `n/p` by `p` gives one for `n`.

**Lemma C (stage chaining).** If every `n in [2,M')` is a sum of two
`y'`-smooth integers (`y' < y`) and every `n in [M',M)` without a prime factor
`<= y` is a sum of two `y`-smooth integers, then every `n in [2,M)` is a sum
of two `y`-smooth integers.

## Method and code

Files in `code/`:

* `census334.c` — production single-threaded C census.  For each block of
  `2^24` integers it stores one bit per odd `n`.  A bit pass (`D=2^21`) ORs
  shifted bit patterns of `y`-smooth `t < D` for every `y`-smooth `s` in the
  window into the block bitmap.  Smooth numbers in windows are produced via
  the unique product decomposition `l*m` with `l` 23-smooth and `m` a product
  of primes in `(23,y]`.  Uncovered odd `n` with a prime factor `<= y` are
  skipped by Lemma B; the remaining uncovered `y`-rough odd `n` are resolved
  by walking `s` downwards and looking up `t=n-s` in a bit table of `y`-smooth
  `t < 2^25` (then `t < 2^28`, then exhaustive enumeration of all `y`-smooth
  `t <= n/2` if needed).  Compiles the AVX2 shift-OR kernel with
  `gcc -O3 -march=native -funroll-loops`.
* `make_certificates.py` — writes `results/cert_y{149,151,157}.txt`, each
  containing explicit roots `r_q^2 = -M (mod q)` for all odd `q <= y`.
* `verify_independent.py` — independent Python-standard-library verifier.  It
  re-derives the OEIS mapping, checks literal `G(y)` for small `y=1,2,3,5,7,11`,
  verifies a boundary representation at `A=1043702750999`, recomputes the
  explicit root certificates, checks the census summary, and independently
  re-verifies a deterministic sample of windows using Python big-integer
  bitsets (`D=2^20`) and trial-division smoothness tests.
* `build.sh` — build command for `census334.c`.

Run commands and observed outputs are in `logs/`; the main census summary is
`results/census149_summary.txt`; certificates are `results/cert_y*.txt`;
source snapshots are in `results/sources/`.

## Verification summary

* `make_certificates.py`: all three candidate upper bounds pass `M == 7 mod 8`
  and all odd-prime root checks (`results/cert_y*.txt`).
* Self-test of `census334.c`: on `y=7` up to 312 it returns only
  non-representable `311` (`G(7)=311`), and on `y=11` up to 480 only `479`
  (`G(11)=479`); `logs/selftest.log`.
* Main census: `processed_up_to=2000000000000`, `blocks=57001`,
  `U=201377102`, `H=182641984`, `walk=9053151548`, `fallback=0`,
  `exhaustive_visited=0`, `nonrep_count=0`, `elapsed=721.60s`,
  `max_t_min=27971629` at `max_t_arg=1989643931629`
  (`results/census149_summary.txt`, `logs/census149_run.log`).  Resource
  sample: 1 thread, nice 10, RSS 38988 kB (`logs/resource_limits.log`).
* Independent verifier: PASS: OEIS consistency `k=1..29`, literal
  `G(y)` for `y=1,2,3,5,7,11`, boundary control at
  `A=1043702750999`, all three explicit certificates, and 8 independent
  windows of `2^18` integers (2,097,152 integers total) with no failures;
  `logs/independent_verify.log`, `results/independent_verify_result.json`.

## Not checked / limitations

* The interval `[2000000000000, M(149))` was not searched, so `G(149)=M(149)`
  is not established.  No census for `y=151` or `y=157` was performed beyond
  the common `y=149` lower bound `2000000000000`.
* The prefix `[2, 1043702750999)` is taken from the cited published/submitted
  claim (`axuvqc`), not re-run by this package; accordingly any bound
  `G(y)>2000000000000` for `y=149,151,157` depends on that published prefix.
* `verify_independent.py` independently checks sampled windows, certificates,
  and small literal values; it does not re-run the full `[A,B)` census.
  The main census is a single-threaded C run on one machine.
* The OEIS b-file values for A062241/A045535 were read from the snapshots in
  `results/sources/`; the leastness of the A045535 values from scratch was not
  recomputed here.
* Nothing here proves any asymptotic statement about Erdős #334; no Lean
  formalization is included.

## Sources (accessed 2026-12-25)

* https://erdosproblems.com/334 (statement, Balog bound, OEIS links)
* https://oeis.org/A062241 and https://oeis.org/A062241/b062241.txt (offset 0, `a(0..29)`)
* https://oeis.org/A045535 and https://oeis.org/A045535/b045535.txt (least negative pseudosquares, b-file 0..50)
* https://erdosproblemaday.com/problem/334 (open status, links, report summary)
* https://erdosproblemaday.com/submission/axuvqc (the `axuvqc`/`jartox11` PARTIAL claim and review)
* https://erdosproblemaday.com/report/334 (2026-07-28 working report, Lemma A and G(73)=G(79) result)
* https://mathmining.xyz root snapshot: RAW row `axuvqc|334|2026-12-23|jartox11|PARTIAL|PARTIAL`; problem 334 is not in NOORIG; no other 334 row.
* https://github.com/jartox11/erdos-mining/tree/main/problems/334 (cited by the submission)
