# Erdős #307: two finite prime sets with (Σ 1/p)(Σ 1/q) = 1

**Question** ([erdosproblems.com/307](https://www.erdosproblems.com/307), asked by
Barbeau [Ba76]). Are there two finite sets of primes `P`, `Q` such that

```
1 = ( sum_{p in P} 1/p ) ( sum_{q in Q} 1/q ) ?
```

The problem is open and *verifiable*: a finite example would settle it
positively; no search can disprove it. This repository entry is a
**computational attempt: PARTIAL, with exact bounded exclusions and proved
structural reductions.** No example was found.

## Labels

- **PROVED here** (elementary, with full proofs below): the reduction of the
  problem to a pair of elementary-symmetric-function identities on one prime
  set, including `P ∩ Q = ∅`. Machine cross-checked on small cases.
- **EXACT (bounded)**: the exhaustive search statement below, in exact integer
  arithmetic. Independent re-verification in `code/verify.py`.
- **LITERATURE**: `|P ∪ Q| ≥ 60` as stated on the problem page; our exact
  evaluation of the same argument gives `≥ 59`.
- **OPEN**: whether any example exists.

## Proved structural reduction

Write `A = Σ_{p∈P} 1/p = a/d1` and `B = Σ_{q∈Q} 1/q = b/d2` in lowest terms,
so `d1 = Π P` and `d2 = Π Q` are squarefree. `A·B = 1` gives `ab = d1 d2`.

**Lemma (largest prime).** If `T = r/s` is in lowest terms and
`T = Σ_{q∈Q'} 1/q` for a finite set `Q'` of primes, then every `q ∈ Q'`
divides `s`.

*Proof.* Induction on `|Q'|`. Let `q* = max Q'` and `Π = Π Q'`. Then
`r·Π = s·Σ_q Π/q`. Modulo `q*` the left side is `0`; on the right every term
`Π/q` with `q ≠ q*` is divisible by `q*`, while `Π/q*` is not, hence `q* | s`.
Now `T - 1/q* = Σ_{q≠q*} 1/q` has reduced denominator whose prime factors lie
in `primes(s) ∪ {q*}`, and induction applies. ∎

Applying it to `1/A = d1/a` gives `Q ⊆ primes(a)`; applying it to `1/B = d2/b`
gives `P ⊆ primes(b)`. Since `a | d1 d2` and `gcd(a, d1) = 1`, we get `a | d2`,
so `primes(a) ⊆ Q` and therefore `primes(a) = Q` and `a = d2` (`a` is a
divisor of the squarefree `d2`). Symmetrically `b = d1`. Hence:

> **If `(P,Q)` is a solution then `A = (Π Q)/(Π P)`, `B = (Π P)/(Π Q)`, and in
> particular `P ∩ Q = ∅`. Equivalently, with `e_k` the elementary symmetric
> function, `(P,Q)` is a solution iff
> `e_{|P|-1}(P) = Π Q` and `e_{|Q|-1}(Q) = Π P`.**

(Conversely those identities give `A·B = 1` immediately.) The disjointness is
also on the problem page; the product identities are what makes the search
one-sided: enumerate `P`, compute `E = e_{|P|-1}(P)`, and test whether `E`
factors into exactly the prime set `Q` whose own elementary symmetric value is
`Π P`.

**Size bound.** `A + B ≥ 2√(AB) = 2`, with equality impossible (`A = B = 1` is
impossible for prime reciprocal sums), so `Σ_{p∈P∪Q} 1/p > 2`. Exact
evaluation (`logs/count_lemma.log`): the sum over the first 58 primes is
`1.99874… < 2` and over the first 59 primes is `2.00235… ≥ 2`, so
`|P ∪ Q| ≥ 59`. The problem page states `≥ 60`; the exact value of this
argument is 59 (the difference is immaterial).

## Computation

`code/search.c` enumerates every prime set `P` with `Π P ≤ 10^9` (4 shards,
≤ 4 processes, ~166 MB each, 20 s total wall), computes `E = e_{|P|-1}(P)` in
64-bit integer arithmetic, rejects non-squarefree `E`, and for squarefree `E`
with `Q = prime factors(E)` tests `e_{|Q|-1}(Q) == Π P` exactly. Only nodes
with `E > Π P` need checking: for a solution one of the two products is the
smaller one and that side satisfies `E > Π P`, so the search covers every
solution with `min(Π P, Π Q) ≤ 10^9`.

| D | nodes | checked (`E > d`) | squarefree `E` | solutions | max &#124;P&#124;+ω(E) |
|---|---|---|---|---|---|
| 10^9 | 583,435,481 | 10,769,405 | 10,220,749 | **0** | **14** |

The run is exact but *vacuous as an exclusion*: it is already implied by
`|P ∪ Q| ≥ 59`, since every candidate it examined has at most 14 union primes,
45 short. Its value is that it exercises and cross-checks the reduction and
records exact near-miss data (`certificates/near_misses.txt`); no non-vacuous
exhaustive search is possible in this budget because any solution needs
`min(Π P, Π Q) ≥ 10^26`-scale products (the smallest 59 primes multiply to
about `10^100`).

Independent verification (`code/verify.py`, `logs/verify.log`), a separate
implementation with `fractions.Fraction` and no shared code with the C search:
1. exact count lemma: `k = 59`;
2. direct pairwise brute force over all 501 prime sets with product ≤ 1000
   (251,001 pairs) checking `A·B == 1` without the reduction, and comparing
   with the reduction predicate: 0 vs 0, they agree;
3. the largest-prime lemma on 200 random `P`: every factor of `e_{|P|-1}(P)`
   divides the denominator of `1/A`;
4. the best near miss was recomputed exactly and matches.

## Honest scope and limits

- No example was found; the problem remains open. The bounded exclusion is
  implied by the 59-prime bound and is recorded as a consistency check, not
  as new mathematical exclusion.
- A meet-in-the-middle over the ≥59-prime union was considered and rejected
  as infeasible within the budget (2^(|U|/2) ≥ 2^29 exact-rational states per
  half, far beyond 2 GB and 20 minutes); the reduction above is what makes
  enumeration one-sided instead.
- Heuristic/randomized searches for near misses were not pursued beyond the
  exact enumeration.

## Files

- `body.txt`, `links.txt`: exact statements and sources.
- `code/search.c`: exact bounded search; `code/count_lemma.log` source
  `code/count_lemma.py`; `code/verify.py`: independent verifier.
- `logs/search_D1e9_s{0..3}.log`: the four shard logs.
- `certificates/near_misses.txt`: best near misses, with the exact recheck.
- `hashes.txt`: SHA-256 of every evidence file.

Reproduce: `cd code && gcc -O2 -o search search.c -lm && cd .. && for s in 0 1 2 3; do ./code/search 1000000000 $s 4; done`
and `python3 code/count_lemma.py && python3 code/verify.py`.
