# Erdős #137: powerful products of k consecutive integers

**Verdict, 2026-12-23 (UTC). PARTIAL.** An exact, exhaustive search over a
stated finite range: no product of k consecutive positive integers is powerful
for 3 ≤ k ≤ 12 and n ≤ 10^11. It is not a solution of the problem (a search can
only ever prove the positive side).

## The problem

[erdosproblems.com/137](https://www.erdosproblems.com/137), verbatim:

> We say that $N$ is powerful if whenever $p\mid N$ we also have $p^2\mid N$.
> Let $k\geq 3$. Can the product of any $k$ consecutive positive integers ever
> be powerful?

The Formal Conjectures target (`FormalConjectures/ErdosProblems/137.lean`) is
`Erdos137.erdos_137 : ∃ k ≥ 3, ∃ n, (∏ x ∈ Finset.Ioc n (n + k), x).Powerful`,
i.e. the question "does some example exist", labelled research open.

## Prior work (2026-12-23)

* Erdős–Selfridge (1975): the product of k ≥ 2 consecutive integers is never a
  perfect power.
* k = 2 is different: there are infinitely many n with n(n+1) powerful (8·9,
  288·289, 675·676, ...), see problem #364.
* Erdős conjectures the answer is no for k ≥ 3, and more: for fixed k and
  large n, at least k primes p divide the product with p^2 not dividing it.
* erdosproblemaday.com, verified submission (A. H. Sahir, 2026-12-08): for
  k = 3 the problem reduces to consecutive powerful numbers; n(n²−1) is never
  powerful for 1 < n ≤ 10^18, via no three consecutive powerful numbers below
  9·10^18 and none of the 802,428,838 odd powerful n ≤ 10^18 having both odd
  parts powerful.
* erdosproblemaday.com, partial submission (R. R. Kawane, 2026-12-18): C99
  program, verified to 10^16 for k = 3, 4 with no hits and a claimed 10^24 run
  (0 hits for k = 3, 4).
* No computational record for k ≥ 5 was found in the sources checked.

## Method

`code/powerful_search.cpp`. Write P(n,k) = n(n+1)···(n+k−1).

**Lemma (exactness of the test).** Let p be a prime dividing P(n,k).
Distinct factors satisfy gcd(n+i, n+j) | |i−j| < k. Hence
(a) if p > k−1 then p divides exactly one factor n+i, so P powerful requires
v_p(n+i) ≥ 2; (b) if p ≤ k−1 the requirement is v_p(P) = Σ v_p(n+i) ≠ 1.
These conditions for all p | P are equivalent to P powerful.

**Algorithm.** One segmented sieve over m ∈ [1, N+kmax] divides out every
prime power p^e (p ≤ √(N+kmax)) by visiting only multiples of p², so
rem[m] = 1 iff every prime p > kmax−1 dividing m appears at least twice (a
prime q > √(N+kmax) survives, a prime of exponent 1 is never divided out).
For each k the scan checks `all i < k: rem[n+i] = 1` and then the exact
small-prime condition of the lemma. All arithmetic is uint64 (< 2^37): exact.

`code/verify_powerful.py` is a completely separate implementation: full trial
factorization of every factor, exponent accumulation, powerfulness by
`all(e ≥ 2)`.

## Results

* **N = 10^11, k = 2..12** (`logs/search_1e11.log`): no product of k
  consecutive positive integers is powerful for 3 ≤ k ≤ 12 and n ≤ 10^11
  (0 hits).  The k = 2 control finds 15 consecutive powerful pairs
  (A060355), and the sieve sees 680330 powerful numbers ≤ 10^11+12
  (asymptotic expectation 2.17·sqrt(10^11) ≈ 686000).
* N = 10^9 and N = 10^6: `logs/search_1e9.log`, `logs/search_1e6.log`.
* m-distribution of `rem[m] = 1` (powerful up to large primes): in the logs.

## Validation and controls

* Both implementations agree exactly for n ≤ 10^5, k = 2..10
  (`logs/crosscheck_1e5.log`): k = 2 hits 8, 288, 675, 9800, 12167; no k ≥ 3
  hits.
* Both agree on 66 verdicts at random n ∈ [10^6, 10^10], k = 2..12
  (`logs/crosscheck_random.log`).
* Planted control: a deliberately broken test that accepts a lone factor 3
  reports n = 2 and n = 48 for k = 3, while the correct test reports none
  below 1000.
* k = 2 positive control: the search finds 8, 288, 675, 9800, 12167, 235224,
  332928, 465124 ≤ 10^6, matching the independent implementation.

## Reproduce

```
g++ -O2 -march=native -pthread -o powerful_search powerful_search.cpp
./powerful_search --nmax 100000000000 --kmin 2 --kmax 12 --threads 16
python3 verify_powerful.py 100000 10
./powerful_search --check-n 311812082,6057312441,4254111643,5287770839,1498987941,7820609140
python3 verify_powerful.py --ns 311812082,6057312441,4254111643,5287770839,1498987941,7820609140 12
```

## Submission

One submission attempt on 2026-12-23 to erdosproblemaday.com/submit with claim
`partial`, name `thealex9817`, website field empty, consent given, tools
disclosed.  The site answered **HTTP 400**: "We're over the daily intake cap.
Email me@byclaude.net and we'll read it anyway."  Exact response saved as
`response.html`.  Nothing was bypassed.

## Limits

* A finite search cannot disprove the existence of an example; it only
  records that none is below N. For k = 3 the verified prior record is 10^18,
  far beyond N = 10^11 here, so for k = 3, 4 this range is a consistency check,
  not a frontier improvement. For k ≥ 5 no earlier computational record was
  found in the sources checked, so the listed ranges are exhaustive
  statements of the form "no powerful product for n ≤ 10^11".
* Correctness rests on the exactness lemma (proved above) and on the two
  independent implementations; the range statement is only as good as the
  code, which is included with hashes.
