# Erdős #155 — ordered difference-disjoint Sidon pairs at size 9

**Verdict: PARTIAL exact extension.** This package extends the exact
difference-disjoint Sidon-pair frontier used for Erdős #155 from size
$\Delta=8$ (prior MathMining frontier: $L_2^{\text{pair}}(8)=71$,
$L_2^{\text{ord}}(8)=73$) to size $\Delta=9$:

$$L_2^{\text{pair}}(9)=L_2^{\text{ord}}(9)=95.$$

Consequently, unconditionally,

$$F(N+k)-F(N)\le 8 \qquad\text{for every }1\le k\le 94\text{ and every }N\ge k,$$

and in particular $F(N+94)-F(N)\le 8$ for every $N\ge 94$. This improves the
prior MathMining ceiling $F(N+72)-F(N)\le 7$ to window $k=94$ at ceiling $8$.
Erdős #155 itself remains open.

## The problem

[erdosproblems.com/155](https://www.erdosproblems.com/155), verbatim:

> Let $F(N)$ be the size of the largest Sidon subset of $\{1,\ldots,N\}$. Is it
> true that for every $k\geq 1$ we have
> \[F(N+k)\leq F(N)+1\]
> for all sufficiently large $N$?

Here a Sidon subset means all pairwise sums $a+b$ ($a\le b$) are distinct,
equivalently all positive differences $b-a$ ($a<b$) are distinct. $F(N)$ is
OEIS [A143824](https://oeis.org/A143824); its jump positions are
[A227590](https://oeis.org/A227590) $= $ [A003022](https://oeis.org/A003022)$+1$
(optimal Golomb-ruler lengths). The problem is open. The remark at
erdosproblems.com adds that it "may even hold with $k\approx \epsilon N^{1/2}$".

### Current live MathMining frontier (checked 2026-12-25 UTC)

The live `mathmining.xyz` snapshot has exactly two `RAW` rows for problem 155:

- `rw4u8q | 155 | 2026-12-21 | itsfinidi | PARTIAL | PARTIAL`
- `d9gga2 | 155 | 2026-12-25 | Nicolas Fernando Martini | PARTIAL | VERIFIED`

Problem 155 is **not** in `NOORIG` (both slugs absent; no `NOORIG` entry
mentions 155), and `thealex9817` has no row on 155. The two prior claims are:

1. itsfinidi (2026-12-21): proofs of three theorems on $F(N)$, exact
   $L_2^{\text{pair}}(1\dots7)=(1,3,8,14,23,35,52)$ and
   $L_2^{\text{ord}}(1\dots7)=(1,3,8,14,24,37,53)$, and from-scratch
   OGR(1..12).
2. Nicolas Fernando Martini (2026-12-25, VERIFIED): exact
   $L_2^{\text{pair}}(8)=71$ and $L_2^{\text{ord}}(8)=73$, hence
   $F(N+k)-F(N)\le 7$ for $1\le k\le 72$, $N\ge k$.

This package supplies the next step $\Delta=9=L_2^{\text{ord}}(9)=95$ and
$F(N+k)-F(N)\le 8$ for $1\le k\le 94$.

## Definitions and reduction

For $\Delta\ge1$:

- $L_2^{\text{pair}}(\Delta)$ is the least $K$ such that there exist Sidon sets
  $B,C\subseteq\{0,\dots,K-1\}$, $|B|=|C|=\Delta$, with disjoint positive
  difference sets, $(B-B)^+\cap(C-C)^+=\emptyset$.
- $L_2^{\text{ord}}(\Delta)$ is the least such $K$ with the additional ordered
  condition $b_i\le c_i$ for all $i$ after sorting.

Standard endpoint extraction (prior submissions, Theorems 1–2): if
$F(N+k)-F(N)\ge\Delta$ with $N\ge k$, the $\Delta$ smallest elements of a
maximal Sidon subset of $\{1,\dots,N+k\}$ lie in $[1,k]$, the $\Delta$ largest
have the form $N+C$ with $C\subseteq[1,k]$, and the sliding-window argument
gives $b_i\le c_i$. Thus:

> If $k<L_2^{\text{ord}}(\Delta)$ and $N\ge k$, then
> $F(N+k)-F(N)\le \Delta-1$.

Conversely, this combinatorial threshold is stronger than what is needed for
the actual $F$-inequality; $L_2^{\text{ord}}(9)=95$ gives the ceiling above but
does not assert that a violation of $F(N+95)\le F(N)+8$ exists.

## New certified result at Δ=9

| quantity | value | witness / lower bound |
|---|---:|---|
| $L_2^{\text{pair}}(9)$ | **95** | Shearer's optimal $(2,8)$-DTS scope 94 (OEIS A010895 term 8 = 94; A234943 $T(2,8)=94$), plus two verified examples |
| $L_2^{\text{ord}}(9)$ | **95** | new ordered 9-element witness in $[0,94]$ (below), and $L_2^{\text{ord}}\ge L_2^{\text{pair}}=95$ |

**Ordered witness at $K=95$** (all values in $[0,94]$):

```
B = [0, 10, 15, 29, 45, 51, 77, 85, 94]
C = [2, 13, 20, 33, 66, 70, 91, 93, 94]
```

Both sets are 9-mark Sidon sets; their 36+36 differences are all disjoint
(union size 72); and $b_i\le c_i$ elementwise. The full difference lists are in
`results/ordered_witness_delta9.txt`.

Provenance: it is obtained from Shearer's scope-94 Example 1
$X_1=[0,10,15,29,45,51,77,85,94]$,
$X_2=[0,1,3,24,28,61,74,81,92]$ by reflecting $X_2$ about 92
($X_2^{\mathrm{ref}}=[0,11,18,31,64,68,89,91,92]$) and shifting it right by 2:
$C=X_2^{\mathrm{ref}}+2$. Differences are unchanged by shift/reflection.

The two published optimal $(2,8)$-DTS examples are reproduced in
`results/shearer_scope94_examples.txt` and independently audited.

### Note on novelty and provenance

The *unordered* value $L_2^{\text{pair}}(9)=95$ is the classical difference
triangle set optimum $M(2,8)=94$ plus 1 (Shearer, *Some New Difference Triangle
Sets*, 1991/1998; OEIS A010895/A234943) and is therefore **not** new to the DTS
literature. It appears to be new to the MathMining frontier, where previous
submissions stopped at $\Delta=8$ and did not cite the DTS tables. The *ordered*
threshold $L_2^{\text{ord}}(9)=95$ and the explicit ordered witness are new; no
OEIS match was found for the known ordered prefix `1,3,8,14,24,37,53,73`.

## What is verified here

- `code/verify_independent.py` — pure-Python, stdlib only, independent of the C
  solver:
  - recomputes $L_2^{\text{pair}}$ and $L_2^{\text{ord}}$ exhaustively from
    scratch for $\Delta=2,3,4,5$:
    $(3,8,14,23)$ and $(3,8,14,24)$;
  - audits both Shearer scope-94 examples (9 marks, 72 disjoint differences);
  - audits the new ordered witness at $K=95$ (Sidon, disjoint differences,
    $b_i\le c_i$, range $[0,94]$);
  - checks `results/thresholds.json` consistency;
  - runs 4 negative controls (order violation, non-Sidon, shared difference,
    internal difference collision).
  - Result: `ALL VERIFICATION CHECKS PASSED` (see
    `logs/independent_verification.log`).
- `code/solve_pair.c` — single-thread exhaustive pair search using 128-bit
  difference masks, reflection/swap symmetry, exact OGR bounds and suffix free
  slot pruning. It reproduces the prior $\Delta=8$ boundary
  $M=69$ UNSAT with `testedB=11603347` (matching the Martini report; 60.0 s),
  and runs an independent partial bound at $\Delta=9$: no unordered pair in
  $[0,85]$ (`testedB=99395896`, `cNodes=21747020928`, 408.5 s; see
  `logs/exhaustive_pair_checks.log` and `results/partial_exhaustive_bound.txt`).
  That partial bound alone yields $F(N+k)-F(N)\le 8$ for $1\le k\le 86$ without
  any external lower bound. Small-$\Delta$ solver checks and a $\Delta=5$ SAT
  control are in `logs/small_pair_checks.log` (the initial small-D block inside
  `logs/exhaustive_pair_checks.log` hit a zsh word-splitting error and its
  usage lines are superseded by that corrected log).
- `logs/source_checks.log` — live fetches of mathmining.xyz RAW/NOORIG,
  erdosproblems.com/155, erdosproblemaday.com/problem/155, OEIS A143824, A227590,
  A003022, A010895, A234943, and the archived Shearer DTS pages.

## Honest limits / what is NOT checked

- The lower bound $L_2^{\text{pair}}(9)\ge 95$ is taken from Shearer's published
  exact DTS optimum $M(2,8)=94$ (OEIS A010895/A234943). We did **not** finish
  our own exhaustive UNSAT run at $M=93$: a single-thread measurement on the
  full search was on the order of hours (~$4\times10^8$ canonical 9-mark rulers,
  sampled mean ~736 C-nodes each), so it is reported as out-of-budget rather
  than claimed as independently re-proved. Our own exhaustive computation covers
  the partial range $M\le85$.
- We did not re-run Shearer's uniqueness enumeration of the two scope-94
  examples; we verified the two listed examples are valid.
- We do not resolve Erdős #155, do not compute
  $L_2^{\text{ord}}(\Delta)$ for $\Delta\ge10$ (only a heuristic upper template
  is visible from $M(2,9)=121$), and do not show that a violation at $k=95$
  actually occurs for $F$.
- All computations ran on one CPU thread at `nice -n 10`; peak memory is small
  (<50 MB); no result file exceeds 100 MB.

## Reproduce

```sh
gcc -O3 -march=native -o /tmp/opencode/155/solve_pair code/solve_pair.c
nice -n 10 /tmp/opencode/155/solve_pair 8 69      # reproduces prior Delta=8 UNSAT (M=69)
nice -n 10 /tmp/opencode/155/solve_pair 9 85      # partial Delta=9 UNSAT (M=85)
nice -n 10 python3 code/verify_independent.py
```

The two solver invocations are the ones recorded in
`logs/exhaustive_pair_checks.log`; the verifier output is
`logs/independent_verification.log`. Small-D solver checks (`D=2..7`) were
re-run separately after a zsh word-splitting issue in the logged wrapper and are
recorded in `logs/small_pair_checks.log`.

## Files

- `body.txt` — submission text, ending `claim=partial`.
- `results/thresholds.json` — all $\Delta=1\dots9$ thresholds and consequence.
- `results/ordered_witness_delta9.txt` — ordered certificate + difference lists.
- `results/shearer_scope94_examples.txt` — two optimal $(2,8)$-DTS examples.
- `results/partial_exhaustive_bound.txt` — exact partial exhaustive log summary.
- `code/solve_pair.c` — exhaustive pair search solver.
- `code/run_small_checks.sh` — reproducible small-D solver check script.
- `code/verify_independent.py` — independent pure-Python verifier.
- `logs/source_checks.log` — fetch/parse evidence.
- `logs/exhaustive_pair_checks.log` — solver runs ($\Delta\le8$ boundary and
  $\Delta=9$, $M=85$ partial bound).
- `logs/independent_verification.log` — verifier output.
- `logs/small_pair_checks.log` — corrected small-D solver checks (`D=2..7`).
- `manifest.sha256` — SHA-256 of all package files except itself.

## Sources

- [erdosproblems.com/155](https://www.erdosproblems.com/155)
- [erdosproblemaday.com/problem/155](https://erdosproblemaday.com/problem/155)
  and submissions `rw4u8q`, `d9gga2`
- [mathmining.xyz](https://mathmining.xyz/) (live RAW/NOORIG, 2026-12-25 UTC)
- OEIS [A143824](https://oeis.org/A143824), [A227590](https://oeis.org/A227590),
  [A003022](https://oeis.org/A003022), [A010895](https://oeis.org/A010895),
  [A234943](https://oeis.org/A234943)
- J. B. Shearer, *Difference Triangle Sets: Known optimal solutions* and
  *Lower bounds* (archived pages)
- J. B. Shearer, *Some New Difference Triangle Sets*, J. Combin. Math. Combin.
  Comput. 27 (1998), 65–72 (IBM RC 16610, 1991)
- Y. M. Chee, C. J. Colbourn, *Constructions for Difference Triangle Sets*,
  IEEE Trans. Inform. Theory 43 (1997), 1346–1349
- itsfinidi, `rw4u8q` (2026-12-21); N. F. Martini, `d9gga2` (2026-12-25)
