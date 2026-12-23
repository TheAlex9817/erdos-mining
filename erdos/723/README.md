# Erdős #723 (orders of finite projective planes): exact bounded computations

**Verdict, 2026-12-23 (UTC). PARTIAL.** This is an exact, independently verified
finite computation and a census of orders up to 10000. It is **not** a solution
of the prime power conjecture: the general question stays open, and the
smallest unresolved order, 12, remains open here (only a cyclic-group
exclusion is re-derived in section 3).

## The problem

[erdosproblems.com/723](https://www.erdosproblems.com/723), verbatim:

> If there is a finite projective plane of order $n$ then must $n$ be a prime
> power?

> A finite projective plane of order $n$ is a collection of subsets of
> $\{1,\ldots,n^2+n+1\}$ of size $n+1$ such that every pair of elements is
> contained in exactly one set.

The Formal Conjectures target is
[`FormalConjectures/ErdosProblems/723.lean`](https://github.com/google-deepmind/formal-conjectures/blob/main/FormalConjectures/ErdosProblems/723.lean),
`Erdos723.erdos_723`:
`∀ {P L : Type} (_: Membership P L) (_ : Fintype P) (_ : Fintype L), ∀ pp : ProjectivePlane P L, IsPrimePow pp.order`.

## Known facts (external; none of this is claimed as new here)

- If $n$ is a prime power, a plane of order $n$ exists: the Desarguesian plane
  $PG(2,n)$ (classical).
- **Bruck–Ryser** (R. H. Bruck, H. J. Ryser, *The nonexistence of certain
  finite projective planes*, Canad. J. Math. 1 (1949) 88–93): if a plane of
  order $n$ exists and $n \equiv 1$ or $2 \pmod 4$, then $n$ is a sum of two
  squares. This excludes $n = 6, 14, 21, 22, 30, \ldots$
- $n = 10$ is excluded by a very large computer search: C. W. H. Lam,
  L. Thiel, S. Swiercz, *The nonexistence of finite projective planes of order
  10*, Canad. J. Math. 41 (1989) 1117–1123. **Not reproduced here.**
- erdosproblems.com states the conjecture is proved for $n \le 11$ and that
  order 12 is open.
- Cyclic/abelian difference-set searches: D. M. Gordon, *The prime power
  conjecture is true for $n < 2{,}000{,}000$* (Electron. J. Combin. 1 (1994)
  R6); L. D. Baumert, D. M. Gordon, arXiv:math/0304502; D. M. Gordon,
  J. Algebraic Combin. 55 (2022) 109–115. These concern *abelian* planes, not
  the unrestricted question.
- Z. Janko, T. van Trung, *The full collineation group of any projective plane
  of order 12 is a {2,3}-group*, Geom. Dedicata 12 (1982) 101–110.
- A July 2026 working report at [erdosproblemaday.com/report/723](https://erdosproblemaday.com/report/723)
  computes a Hall-multiplier exclusion of cyclic order 12 and scans cyclic
  orders up to 10000. Nothing here supersedes it; its census counts are used
  as an external control below, and section 3 independently re-derives its
  order-12 multiplier argument without claiming novelty.

## What is verified here

### 1. Census of orders 2..10000 (`certificates/census_10000.csv`)

For every $2 \le n \le 10000$ the certificate records: whether $n$ is a prime
power (with $p,k$), whether $n \equiv 1,2 \pmod 4$, whether $n$ is a sum of two
squares (with a witness $a^2+b^2=n$), and a verdict.

| verdict | count |
|---|---|
| prime power (plane exists classically) | 1280 |
| non-prime-power, excluded by Bruck–Ryser | 3012 |
| neither (not decided by these two exact tests) | 5707 |

The three classes partition 9999 values. First excluded by Bruck–Ryser:
$6, 14, 21, 22, 30, \ldots$; first not decided by either test:
$10, 12, 15, 18, 20, \ldots$ The first undecided non-prime-power
is $n=10$ (known excluded externally by Lam–Thiel–Swiercz); the next is
$n=12$, the open case. For $n \le 11$ the only non-prime-powers are 6 and 10:
6 is excluded by Bruck–Ryser, so within this package the statement
"$n \le 11$" is complete only **modulo the external order-10 search**.

The counts 1280 / 3012 / 5707 coincide exactly with the independent July 2026
working report's scan (external control, not my result).

### 2. Desarguesian plane certificates for all 44 prime powers q ≤ 128

`certificates/planes_q128.txt` has one line per prime power
$q = p^k \le 128$: the field polynomial $f$, $v = q^2+q+1$, an FNV-1a-64 hash of
the canonical incidence, and a flag that every axiom check passed. For each
$q$ the program builds $GF(q)$, forms points and lines as the 1- and
2-dimensional subspaces of $GF(q)^3$, and checks exactly:

- $v$ points and $v$ lines, each line with $q+1$ points, each point on $q+1$
  lines;
- for every point $P$, the lines through $P$ partition the other $v-1$ points
  (this implies every pair of points lies on exactly one line, and, by double
  counting, that every pair of lines meets in exactly one point);
- a quadrangle (four points, no three collinear) exists.

Every check passed for all 44 orders, in both implementations. Runtime on
this machine (one process, 16 cores available): C++ certificates 22.8 s;
independent Python verification 2 min 41 s.

### 3. Cyclic multiplier certificate for order 12 (conditional, no novelty)

`certificates/cyclic_multiplier_2_16.txt` independently re-derives the
multiplier-argument exclusion of a *cyclic* plane of order 12 (the same
argument as in the July 2026 working report):

- A point-regular cyclic plane of order 12 would give a cyclic
  $(157,13,1)$ difference set $D \subset \mathbb Z_{157}$.
- By the **First Multiplier Theorem** (Hall 1947; imported theorem, not
  proved here), 2 and 3 are numerical multipliers. Since
  $\gcd(13,157)=1$ one can translate $D$ to $E$ with $\sum E = 0$; then
  $2E = E$ and $3E = E$ exactly.
- Orbits of $\times 2$ on $\mathbb Z_{157}$: $1+52+52+52$ (verified
  $\operatorname{ord}_{157}(2)=52$). Orbits of $\times 3$: $1+78+78$
  ($\operatorname{ord}_{157}(3)=78$). Orbits of $\langle 2,3\rangle$:
  $1+156$.
- No sub-multiset of any of these orbit sizes sums to 13 (exact DP), so no
  such $E$ exists: **no projective plane of order 12 admits a point-regular
  cyclic collineation group** (modulo the named theorem).

Controls: the same script runs $n = 2,\ldots,16$ and excludes no prime power
(a cyclic Singer plane exists for every prime power, so exclusion there would
be a bug). It also excludes $n = 6, 10, 14, 15$ cyclically, which is consistent
with the known nonexistence for 6, 10, 14 and says nothing about the open
unrestricted order 15.

This does not touch the unrestricted order-12 question: Janko–van Trung
already showed that the full collineation group of a hypothetical order-12
plane is a $\{2,3\}$-group, so no point-regular cyclic action is possible.
No novelty is claimed for this certificate.

## Method and independence

- `code/probe723.cpp` (C++17, standard library only): prime power by trial
  division; sum of two squares by exact prime factorization; field elements
  encoded as base-$p$ digit vectors; irreducible polynomial by brute force over
  all monic divisors of degree $\le k/2$; axiom check by an epoch array over all
  points; canonical line serialization hashed with FNV-1a-64.
- `code/verify723.py` (Python 3, standard library only): sieve of smallest
  prime factors; sum of two squares by a two-pointer over squares (no
  factorization); irreducibility by Rabin's criterion (polynomial gcd and
  modular exponentiation); field arithmetic via coefficient lists and explicit
  tables; axiom check by a bitset partition test; its own FNV-1a-64 over the
  same canonical serialization.
- The two programs agree on every census row and on every plane hash. The
  Python verifier reconstructs each certified plane from the certified field
  polynomial and independently re-checks its axioms for all $q \le 128$.
- `code/cyclic_multiplier.py` is a separate exact script: orbit sizes by
  direct multiplication, subset sums by exact DP, with the named multiplier
  theorem as the only imported input.

## Exact commands

```
./run_all.sh
```

or, manually:

```
g++ -O2 -std=c++17 -o /tmp/probe723 code/probe723.cpp
/tmp/probe723 census 10000 > certificates/census_10000.csv
/tmp/probe723 planes 128  > certificates/planes_q128.txt
python3 code/verify723.py census certificates/census_10000.csv
python3 code/verify723.py planes certificates/planes_q128.txt --full-max 128
```

## Limits and what is NOT decided here

- Everything is a finite-range statement. No statement here covers all $n$.
- No projective plane of non-prime-power order is constructed, and none is
  excluded here beyond what Bruck–Ryser gives. The census does **not** reprove
  the order-10 nonexistence (that needs Lam–Thiel–Swiercz's large search) and
  says nothing about order 12.
- For prime powers $q > 128$ the census only records the classical existence
  theorem; the plane axioms are machine-checked only for $q \le 128$.
- The census class `neither` is not a claim that those orders are open: it
  only means the two exact tests used here do not decide them. For example
  $n=10$ is in that class yet is known to have no plane.
- The cyclic exclusion is rigorous only modulo the named First Multiplier
  Theorem, and it covers only planes with a point-regular cyclic collineation
  group; it says nothing about the unrestricted order-12 case.
- The shared trusted base is: the C++ and Python toolchains, the exact integer
  and finite-field arithmetic as written, and the mathematical theorem
  "Bruck–Ryser" used to interpret the arithmetic predicate. The two
  implementations are independent in algorithm and data representation but
  were written in the same session.
- No novelty is claimed: prime-power existence, Bruck–Ryser, order-10
  nonexistence and order-9 classification are all prior work.

## Files

- `README.md` — this report.
- `body.txt` — short submission text.
- `links.txt` — sources.
- `run_all.sh` — reproduction script.
- `code/probe723.cpp` — C++ exact computations (census, Desarguesian planes).
- `code/verify723.py` — independent Python verifier.
- `code/cyclic_multiplier.py` — cyclic multiplier-orbit certificate.
- `certificates/census_10000.csv` — per-order census certificate.
- `certificates/planes_q128.txt` — plane certificates for prime powers ≤ 128.
- `certificates/cyclic_multiplier_2_16.txt` — multiplier orbits for orders 2..16.
- `logs/` — run logs of both programs and both verifiers.
- `hashes.txt` — SHA-256 of all evidence files.

## Sources

- [erdosproblems.com/723](https://www.erdosproblems.com/723)
- [erdosproblemaday.com/problem/723](https://erdosproblemaday.com/problem/723),
  [working report](https://erdosproblemaday.com/report/723)
- [FormalConjectures 723.lean](https://github.com/google-deepmind/formal-conjectures/blob/main/FormalConjectures/ErdosProblems/723.lean)
- Bruck–Ryser 1949, [doi:10.4153/CJM-1949-009-2](https://doi.org/10.4153/CJM-1949-009-2)
- Hall 1947, [doi:10.1215/S0012-7094-47-01482-8](https://doi.org/10.1215/S0012-7094-47-01482-8)
- Lam–Thiel–Swiercz 1989, Canad. J. Math. 41, 1117–1123
- Gordon 1994, [doi:10.37236/1186](https://doi.org/10.37236/1186)
- Baumert–Gordon, [arXiv:math/0304502](https://arxiv.org/abs/math/0304502)
- Gordon 2022, [doi:10.1007/s10801-020-00992-x](https://doi.org/10.1007/s10801-020-00992-x)
- Janko–van Trung 1982, [doi:10.1007/BF00147334](https://doi.org/10.1007/BF00147334)
