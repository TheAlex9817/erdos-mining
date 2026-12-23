# Erdős #701 (Chvátal's conjecture) — exhaustive verification for ground sets of size ≤ 6

**Verdict, 2026-12-23 (UTC). PARTIAL.**
For every down-set on a ground set of at most 6 elements, some star is a maximum
intersecting subfamily. All 16,353 isomorphism classes (all 7,828,354 labelled
down-sets) were checked exactly; no violation exists. This is **not** a proof
for general ground sets.

## The problem

[erdosproblems.com/701](https://www.erdosproblems.com/701), verbatim:

> Let $\mathcal{F}$ be a family of sets closed under taking subsets (i.e. if
> $B\subseteq A\in\mathcal{F}$ then $B\in \mathcal{F}$). There exists some element
> $x$ such that whenever $\mathcal{F}'\subseteq \mathcal{F}$ is an intersecting
> subfamily we have
> \[
> \lvert \mathcal{F}'\rvert \leq \lvert \{ A\in \mathcal{F} : x\in A\}\rvert.
> \]

This is Chvátal's conjecture [Ch74]: every hereditary family has a largest
intersecting subfamily that is a star.

The Formal Conjectures statement
(`FormalConjectures/ErdosProblems/701.lean`, sha256
`7407b0d472bb24173b6d135cc9da9910dfa75db77788ea634ce44931049d9e6f`; local clone 2026-12-23) is
`Erdos701.erdos_701 : ∀ {X : Type} [Nonempty X] [Fintype X],
∀ (F : Set (Set X)), IsLowerSet F → ∃ x : X, ∀ᵉ (F' ⊆ F), F'.Intersecting →
(#F' ≤ #{ A : Set X | A ∈ F ∧ x ∈ A })`.
The `[Nonempty X]` hypothesis is necessary: for `X = ∅`, `F = {∅}` has no
element `x`, so the statement would fail; our computation covers `n ≥ 1`.
`Set.Intersecting` is Mathlib's predicate: every pair `a, b` of members
(`a = b` allowed) is non-disjoint, so the empty set is never a member of an
intersecting family.

## Status of the problem found by the prior-work search (2026-12-23)

The community database still lists the problem as open/`falsifiable`
(erdosproblems.com shows no status; erdosproblemaday.com relays the database
badge). Two 2026 preprints claim a proof: Chang–Liu–Liu,
*[A proof of Chvátal's conjecture via a sharp correlation inequality](https://arxiv.org/abs/2609.19123)*,
and *[Chvátal's conjecture: a proof from The Book](https://arxiv.org/abs/2609.28404)*;
a Lean formalization is claimed at Palomar entry
`PALOMAR-2026-09-17-000004`, and Formal Conjectures marks the statement
`research solved`. None of this is used here: the verification below is
independent and unconditional. Earlier partial cases: Chvátal [Ch74]
(stronger hypothesis), Sterboul [St74], Frankl–Kupavskii [FrKu23] (covering
number 2), Borg [Bo11] (weighted version under extra assumptions).

## Result

Notation for a ground set $[n]=\{0,\dots,n-1\}$:
* $\mathcal{F}\subseteq 2^{[n]}$ is a **down-set** if $B\subseteq A\in\mathcal{F}\Rightarrow B\in\mathcal{F}$;
* $m(\mathcal{F})=\max\{|\mathcal{F}'| : \mathcal{F}'\subseteq\mathcal{F},\ \mathcal{F}'\text{ intersecting}\}$;
* $s(\mathcal{F})=\max_x |\{A\in\mathcal{F}: x\in A\}|$.

Since every star $\mathcal{F}_x$ is intersecting, $m(\mathcal{F})\ge s(\mathcal{F})$ always;
Chvátal's conjecture is $m(\mathcal{F})\le s(\mathcal{F})$, i.e. equality.

**Verified statement (PARTIAL).** For every down-set $\mathcal{F}$ on $[n]$ with
$1\le n\le 6$, $m(\mathcal{F}) = s(\mathcal{F})$.
The number of isomorphism classes is 3, 5, 10, 30, 210, 16353 for $n=1,\dots,6$
(the known counts of inequivalent monotone Boolean functions, OEIS A003182,
as a positive control), covering 3, 6, 20, 168, 7581, 7828354 labelled
down-sets (Dedekind numbers A000372).

Consequences: for $n\le 6$ the answer to the problem is affirmative; in
particular a counterexample, if one exists, needs at least 7 elements.
(The problem asks about every finite ground set, so this is a partial result.)

## Method and certificates

For each isomorphism class the certificate line in `certs/certs_n<N>.txt` is

```
n  mask(hex)  |F|  m  maxstar  xstar  witness  partition  orbit_count
```

* `mask` is the family as a $2^n$-bit mask (bit $A$ set iff $A\in\mathcal{F}$).
* `witness` is an intersecting subfamily of size $m$ (a lower bound).
* `partition` is a partition of $\mathcal{F}\setminus\{\emptyset\}$ into
  $m$ groups of pairwise disjoint members. An intersecting family meets each
  group at most once, so $m$ groups give the matching upper bound $m$.
  16352 of 16353 classes carry such an integral certificate. The exception,
  mask `7135715371fff` ($|\mathcal{F}|=32$, $m=11$, orbit size 12), has
  intersection-graph chromatic number 12 > 11; for it the upper bound
  $m\le 11$ is certified independently by z3 (see below).
* `orbit_count` is the number of labelled down-sets in the class; per $n$ the
  counts sum to the Dedekind number.

Enumeration is the standard Dedekind recursion (process subsets $A$ in
increasing order; $A$ is forced out if an excluded subset is already below it;
otherwise branch "in"/"out"), so every down-set is generated exactly once.
Classes are canonical forms under all $n!$ permutations.

## Independent verification

`code/verify_certs.py` re-implements the checks from scratch in Python and
reports `ALL CHECKS PASSED`:

* every mask is a down-set; witness is intersecting, inside the family, of size $m$;
* every partition covers the family minus $\emptyset$ and its groups are pairwise disjoint, with exactly $m$ groups;
* star sizes recomputed; $m\le s$ checked for all 16353 classes;
* per $n$, orbit counts sum to the Dedekind number (completeness);
* for $n\le 5$: an independent full enumeration reproduces exactly the same isomorphism-class lists;
* for $n=6$: 300 random labelled down-sets canonicalise into the certified list and sampled orbit counts equal $720/|\mathrm{Stab}|$;
* `--self-test`: a planted inflated $m$ is rejected, a non-down-set is rejected, and the negative control (below) is confirmed.

`code/independent_z3.py` (z3 5.4.1, an independent solver) checks:
all $n\le4$ values against brute force over subfamilies; 40 random classes at
$n=5$ and 40 at $n=6$ (all agree); for the exceptional class it proves
`unsat` for an intersecting family of size 12 and finds 11.

## Controls

* **Negative control (down-closure is essential):** for the triangle family
  $\{\{1,2\},\{1,3\},\{2,3\}\}$, $m=3 > s=2$; for
  $\{123,145,246,356\}$, $m=4 > s=2$. Both confirmed by z3.
* **Positive control:** full power set on 5 points has $m=16=s$ (EKR); the
  class counts match A003182 and the labelled counts match A000372.
* **Planted violation:** the `--self-test` mode of the verifier.

## Special case proved by hand (dimension ≤ 2)

If every member of $\mathcal{F}$ has size $\le 2$ then $m(\mathcal{F})=s(\mathcal{F})$.
*Proof.* Then $\mathcal{F}$ is $\{\emptyset\}\cup$ vertices $\cup$ edges of a graph $G$
(loops allowed). An intersecting subfamily consists of edges that are pairwise
intersecting (a star or a triangle) together with at most one vertex, and that
vertex must lie in every chosen edge. If no triangle is chosen, the size is at
most $d(v)+1=|\mathcal{F}_v|$ for a star centre $v$. If a triangle is chosen, its
three edges force $\ge 3\le d(v)+1=|\mathcal{F}_v|$ for each triangle vertex $v$.
Conversely the star at $v$ has $d(v)+1$ members. Hence $m=\max_v(d(v)+1)=s$.∎

## Structural reduction (proved, used to make the search one-sided)

For a down-set $\mathcal{F}$ and intersecting $\mathcal{F}'\subseteq\mathcal{F}$,
$\mathrm{down}(\mathcal{F}')\subseteq\mathcal{F}$ and the star sizes of
$\mathrm{down}(\mathcal{F}')$ are at most those of $\mathcal{F}$. Hence

> Chvátal's conjecture holds for all down-sets
> $\iff$ for every intersecting family $\mathcal{F}'$,
> $|\mathcal{F}'|\le\max_x|\{A\in\mathrm{down}(\mathcal{F}'): x\in A\}|$.

The right-hand form needs no max-clique computation and is what
`code/random_stress.py` attacks randomly on 7–11 elements (3000 random maximal
intersecting families plus local search per n; n = 12 was not completed within
the time budget). Any positive difference would be a counterexample; none was
found, the worst difference was 0 (see `logs/random_stress.log`). This is a
falsification attempt, not a proof; random greedy intersecting families are
often stars, so its power is limited.

## What is NOT claimed

* No proof or disproof for general $n$; the problem remains as the literature
  states it.
* No assertion about the correctness of the 2026 claimed proofs or their Lean
  formalization; this work neither relies on nor verifies them.
* $n=7$ is not exhausted: it has 490,013,148 isomorphism classes (A003182) and
  was out of the compute budget.
* The random stress test is not a proof, and it did not run for n = 12.

## Reproduce

```sh
cd erdos/701
g++ -O2 -march=native -fopenmp -o code/finder code/finder.cpp
for n in 1 2 3 4 5 6; do ./code/finder $n > certs/certs_n$n.txt; done   # ~30 s at n=6, 16 cores
python3 code/verify_certs.py certs --self-test                          # ~4 min
python3 code/independent_z3.py                                          # ~12 s
python3 code/random_stress.py                                          # random search, minutes
```

## Environment and limits

* Host: 16 logical cores, 14 GiB RAM (about 6 GiB free); Linux; g++ 16.2.1, z3 5.4.1, Python 3.15.
* The exhaustive $n=6$ run used 16 threads, 28 s wall, < 1 GiB (63 MB of masks plus the class table).
* The verifier is single-threaded Python, 4 min 18 s.
* No floating-point decision is made anywhere; all arithmetic is exact integer.

## Files

* `body.txt` — submission text.
* `links.txt` — sources.
* `code/finder.cpp` — enumerator, canonicaliser, exact max-clique and colouring, certificate printer.
* `code/verify_certs.py` — independent Python verifier with `--self-test`.
* `code/independent_z3.py` — z3 cross-checks and controls.
* `code/random_stress.py` — one-sided random/adversarial search for $n=7..12$.
* `code/exact_small.py` — first-principles brute force for $n\le 4$ over all families.
* `certs/certs_n{1..6}.txt` — the certificates; `certs/sha256sums.txt` — hashes.
* `logs/` — run logs.
