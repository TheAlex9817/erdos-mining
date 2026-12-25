# Erdős #425: exact F₄(n) for n ≤ 97

This package extends the exact finite table of **F₄(n)** (Erdős problem #425, part (ii)) from the previously published frontier n ≤ 83 to **n ≤ 97**.

```
n = 84..88 : 32
n = 89..96 : 33
n = 97     : 34
```

Complete table: `results/table_F4.txt` (n=1..97).
Explicit witnesses: `results/witnesses_F4.txt` (n=1..97; all checked from the definition by `verify.py`).

## Package layout

- `code/decision.cpp` — exhaustive upper-bound program used to prove the new plateau bounds (pattern families + hash-based core backtracking).
- `code/chain_from83.cpp` — prior program 1 (`chain.cpp`, adapted to resume from the logged n=83 state), run for n=84..89.
- `code/coremax.cpp` — core-maximum search used to certify V₀(96)=11 and V₀(100)=12.
- `code/prior/` — original programs and checkers from the 2026-12-24 submission package (Zenodo DOI 10.5281/zenodo.25586694), kept for reference.
- `results/` — table, witnesses, upper-bound summary.
- `logs/` — real stdout/stderr logs of the completed runs and verification.
- `verify.py` — standard-library independent verifier (definition checks, published-table comparisons, lemma checks, log/plateau consistency).
- `body.txt` — submission text (sections: The claim / What we checked / Not checked / Context).
- `manifest.sha256` — checksums of all files (generated as specified).

## Result and validity argument

Let F_r(n) be the largest size of A ⊆ {1,…,n} such that products of r distinct elements of A are all distinct. For r=4 and |A| ≥ 7, A is 4-good iff it contains no disjoint equal-product k-subset pair (k-relation) for k=2,3,4 (Lemma 1 of the prior submission). The upper-bound programs use:

- For primes p > √n, patterns C_p = {c : pc ∈ A}; relations depend only on the multiset of patterns and the 7-smooth core (reductions (s), (m), (d)); solitary multiples can be replaced by p.
- For a pattern family S (nontrivial patterns), the normalized configuration has size M + L + e(S) + |K|, where M = number of medium primes (√n < p ≤ n/2), L = number of primes > n/2, e(S)=Σ(|C|−1), and K is a compatible subset of the core.
- `decision N T V0` proves F₄(N) ≤ M+L+T by enumerating all internally relation-free pattern families S and testing whether a compatible core subset K of size ≥ T+1−e(S) exists (using an incremental pair/triple/quad product hash backtracking search). It also uses the exact core maximum V₀ as a safe prune (need > V₀ is impossible).

New rigorous bounds obtained (single worker, nice -n 10):

| Plateau end N | Bound proved | Program | Families | Search nodes | Time |
|---|---|---|---|---|---|
| 88 | F₄(88) ≤ 32 | `decision 88 13 11 1` | 16,493 | 2,210,355,009 | 878.9 s |
| 96 | F₄(96) ≤ 33 | `decision 96 13 11 1` | 38,442 | 6,161,294,637 | 2204.9 s |

- F₄(88) ≤ 32 was also reproduced by `chain_from83` (prior program 1) run n=84..89: 129,896,332 nodes, 915.9 s; its node counts for n=84..88 match the prior Zenodo log exactly.
- Prime property: for prime p, p is in no relation with smaller elements, and deleting p gives F₄(p) ≤ F₄(p−1)+1. Hence F₄(89)=33 (prime 89, from F₄(88)=32) and F₄(97)=34 (prime 97, from F₄(96)=33). Monotonicity and the witnesses in `results/witnesses_F4.txt` give all values 84..97.
- Core maxima: V₀(96)=11 (346,135,850 nodes, 69.62 s; `logs/coremax96.out`) and V₀(100)=12 (466,526,914 nodes, 82.90 s; `logs/coremax100.out`).
- Controls: `decision 82 13 11 1` returns `BOUND F4(82) <= 31` (matching the published F₄(82)=31; 5,887 families, 915,320,327 nodes, 333.8 s); the lowered-bound control `decision 82 12 11 1` returns `LARGER` (a larger set exists). Logs: `logs/decision82_control.log`, `logs/decision82_lower_control.log`.

## Verification

Run:

```sh
python3 verify.py
```

It checks, using only the Python standard library (about 6 s):
- every witness n=1..97 directly from the definition (all 4-subset products distinct),
- monotonic steps and prime increments,
- agreement with the published F₄ table (n ≤ 83, q7bsjv), OEIS A400464 (r=2), published F₃ table (n ≤ 97), A401472 (g, 43 terms), the g+1 and prime-power observations,
- sample values and relation/duality lemmas on small sets,
- the upper-bound log lines, plateau consequences, controls and core maxima.

Recorded output: `logs/verify_output.txt` (ends `VERIFY: OK`, wall 5.82 s).

## Reproduction

```sh
# decision program (OpenMP flag optional; logs used one worker)
g++ -O3 -std=c++17 -fopenmp -o decision code/decision.cpp
nice -n 10 ./decision 88 13 11 1 > logs/decision88.out 2> logs/decision88.log
nice -n 10 ./decision 96 13 11 1 > logs/decision96.out 2> logs/decision96.log
nice -n 10 ./decision 82 13 11 1 > logs/decision82_control.out 2> logs/decision82_control.log
nice -n 10 ./decision 82 12 11 1 > logs/decision82_lower_control.out 2> logs/decision82_lower_control.log

# core maxima
g++ -O3 -std=c++17 -o coremax code/coremax.cpp
nice -n 10 ./coremax 96 11 1 2 3 4 5 7 9 16 25 49 81
nice -n 10 ./coremax 100 11 1 2 3 4 5 7 9 16 25 49 81

# prior program 1 resumed from the logged n=83 state (the actual run used Nmax=100 and was stopped during n=90;
# passing 89 reproduces the same completed lines and exits after n=89)
g++ -O3 -std=c++17 -o chain_from83 code/chain_from83.cpp
nice -n 10 ./chain_from83 100 > logs/chain_from83_84-89.stdout.txt 2> logs/chain_from83_84-89.stderr.log
```

`manifest.sha256` is generated by:
```sh
find . -type f ! -name manifest.sha256 | LC_ALL=C sort | xargs sha256sum > manifest.sha256
```

## Limitations and non-claims

- No asymptotic statement about the constant c in F(n)=π(n)+(c+o(1))n^{3/4}/(log n)^{3/2}, or about the O(n^{(r+1)/(2r)}) higher-r bounds, is touched.
- No formal (Lean) proof is supplied.
- The upper-bound searches are exhaustive computer computations (not formally certified); above n=79 the prior review relied on logs, and our new bounds rest on the recorded runs in `logs/`.
- No exact value beyond n=97 is claimed. An N=100 decision run was started and reached level 2 before being stopped (partial log in `logs/attempt_N100_partial.log`); it is not used for any claim.
- The equality range F_r(n)=F₄(n) (4 ≤ r ≤ F₄(n)−3, known for 9 ≤ n ≤ 63) was **not** extended here.
- The finite formula F₄(n)=1+π(n)+#{4,9,16,25,32,49,64,81 ≤ n} matches our range n ≤ 97 but is not claimed beyond it (and is known to fail for large n).

## Provenance

Prior submission read on 2026-12-25: Bitmatico, Erdős #425, 2026-12-24, https://erdosproblemaday.com/submission/q7bsjv (code/data https://doi.org/10.5281/zenodo.25586694). Programs in `code/prior/` and `chain_from83.cpp` derive from that package (with adaptation for resuming n=83); `decision.cpp` and `coremax.cpp` are new for this extension. Published r=3 table and reductions context: jartox11, https://erdosproblemaday.com/submission/fq6are and https://github.com/jartox11/erdos-mining/tree/main/problems/425. OEIS A400464 and A401472.
