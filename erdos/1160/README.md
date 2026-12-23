# Erdős problem #1160

**Statement.** Let $g(n)$ be the number of groups of order $n$ up to
isomorphism. Conjecture: if $n\le 2^m$ then $g(n)\le g(2^m)$.

- Community database: <https://www.erdosproblems.com/1160> ([Va99, 5.71]; listed
  as open, Question 22.16 of [BNV07]).
- Tracker: <https://erdosproblemaday.com/problem/1160>.
- Formal statement (`FormalConjectures/ErdosProblems/1160.lean`):
  `theorem erdos_1160 : ∀ n m : ℕ, 0 < n → n ≤ 2 ^ m → g n ≤ g (2 ^ m)`,
  plus the variant `erdos_1160.variants.sum : ∀ᶠ m in atTop, ∑ n ∈ Finset.Ico 1 (2 ^ m), g n ≤ g (2 ^ m)`.
  (Reproduced from <https://github.com/google-deepmind/formal-conjectures>.)

## Result (label: PARTIAL, certified exact computation)

**Theorem A (unconditional).** For every $m\in\{0,\dots,10\}$ and every
integer $n$ with $1\le n\le 2^m$:
$$g(n)\le g(2^m).$$
For $m\ge 2$ the maximum of $g$ on $[1,2^m]$ is attained *only* at $n=2^m$.

**Theorem B (conditional on a cited bound).** The same holds for $m=11$
provided $g(2048)\ge 1774274116992170$. That is a published lower bound
(Conway–Dietrich–O'Brien 2008, recorded in OEIS A000001), not recomputed here.

**Corollary (the stronger sum variant of [BNV07, Q22.18]).** For
$7\le m\le 10$, $\sum_{n<2^m} g(n)\le g(2^m)$ (and for $m=11$ under the same
cited lower bound). The sum inequality **fails** for $2\le m\le 6$, matching the
remark that it may hold "as soon as $m\ge 7$".

Exact margins ($g$ on $[1,2^m]$, from `logs/verify_report.json`):

| $m$ | $2^m$ | $g(2^m)$ | largest $g(n)$, $n<2^m$ | at $n$ | ratio |
|----:|------:|---------:|------------------------:|-------:|------:|
| 0 | 1 | 1 | – | – | – |
| 1 | 2 | 1 | 1 (tie with $g(1)$) | 1 | 1 |
| 2 | 4 | 2 | 1 | 1 | 2.00 |
| 3 | 8 | 5 | 2 | 4 | 2.50 |
| 4 | 16 | 14 | 5 | 8 | 2.80 |
| 5 | 32 | 51 | 15 | 24 | 3.40 |
| 6 | 64 | 267 | 52 | 48 | 5.13 |
| 7 | 128 | 2328 | 267 | 64 | 8.72 |
| 8 | 256 | 56092 | 2328 | 128 | 24.09 |
| 9 | 512 | 10494213 | 56092 | 256 | 187.09 |
| 10 | 1024 | 49487367289 | 10494213 | 512 | 4715.68 |
| 11 | 2048 | $\ge 1774274116992170$ (cited) | 49487367289 | 1024 | $\ge 35853$ |

The statement for $n=0$ is trivial ($g(0)=0$), so only $n\ge 1$ is checked.

## Prior work

- Pantelidakis (DPhil thesis, Oxford 2003) proved the conjecture for odd $n$
  and $m\ge 3619$ (as reported on the problem page).
- Li–Qiao, *From almost tight p-group enumeration to 2-group domination among
  finite groups*, arXiv:2610.14509 (v3, 12 Nov 2026), prove
  $f(n)<f(2^m)$ for $1<n<2^m$ when $m$ is large enough.
- Su–Xia, *Almost all finite groups are 2-groups of class two*,
  arXiv:2610.11092 (8 Oct 2026), give $p$-group enumeration results with
  $O(p^{-m/3})$ relative error.
- A Zenodo manuscript (Aydin Heugh, v4, 6 Dec 2026,
  <https://zenodo.org/records/24885397>) claims a complete computer-assisted
  proof. By its own description it is AI-produced and has not been reviewed by
  a human expert. **Nothing in this directory depends on it**, and I did not
  verify it.

What this directory adds: an explicit, reproducible verification of the small
range, which no asymptotic statement covers. It is **not** a resolution of the
problem.

## What is verified here and what is cited

| Value | Source |
| --- | --- |
| $g(n)$ for $1\le n\le 2000$, $n\ne 1024$ | **computed here**: GAP 4.16.1 + SmallGroups 1.7.0 |
| $g(n)$ for $2001\le n\le 2047$ | OEIS A000001 b-file snapshot (`data/oeis_A000001_b000001.txt`) |
| $g(1024)=49487367289$ | cited: Burrell, *On the number of groups of order 1024*, Comm. Algebra 50 (2022) 2408–2410, doi:10.1080/00927872.2021.2006680; also OEIS A000679 and the Wikipedia list |
| $g(2048)\ge 1774274116992170$ | cited lower bound: Conway–Dietrich–O'Brien (2008), recorded in OEIS A000001 |

So for $m\le 10$ every order except $1024$ is counted by the GAP run in this
directory. The inequality at $m=10$ needs only $g(1024)\ge 10494213$; the cited
exact value is 4715.68 times larger, so the conclusion is robust to any error
in $g(1024)$ below that factor.

## Verification chain

1. `code/gap_count.g` runs the SmallGroups library over all orders
   $1\le n\le 2000$ (4.4 s, 149 MB peak RSS): `data/g_smallgroups_gap.csv`,
   `logs/gap_count.log`.
2. `code/crosscheck_gap_vs_oeis.py` compares those 1999 values with the
   complete OEIS A000001 snapshot ($0\le n\le 2047$): **all 1999 agree**;
   order 1024 is the only order absent from the library.
3. `code/verify_1160.py` builds $g$ on $1\le n\le 2047$, verifies Theorems A
   and B and the sum variant, and runs the controls.
4. `code/independent_checks.sh` repeats the max/sum computations in awk,
   directly on the OEIS snapshot, with no Python and no GAP.

## Controls

- Classical anchors: $g(n)$ for $n\le 16$ equals the hand classification
  (1,1,1,2,1,2,1,5,2,2,1,5,1,2,1,14).
- Negative control: naive monotonicity is **false** ($g(24)=15>g(16)=14$,
  $g(48)=52>g(32)=51$), so the statement is not a triviality and the choice of
  the *ceiling* exponent matters.
- Planted failures: the checker rejects deliberately corrupted tables (e.g.
  $g(24)$ raised above $g(32)$, and a wrong $g(1024)$), showing it is not
  vacuous. The $m=11$ step is also shown to fail with a $4\cdot10^{10}$ bound,
  so it genuinely uses the cited lower bound.

## Reproduction

```sh
# GAP with the SmallGrp package is needed; it was installed for this run with
#   micromamba create -p <prefix> -c conda-forge gap        (GAP 4.16.1, SmallGrp 1.7.0)
cd erdos/1160
sh code/fetch_sources.sh            # optional: re-download the OEIS snapshots
gap -q code/gap_count.g > logs/gap_count.log          # writes data/g_smallgroups_gap.csv
python3 code/crosscheck_gap_vs_oeis.py                # RESULT: PASS
python3 code/verify_1160.py                           # RESULT: PASS
sh code/independent_checks.sh                         # awk second implementation
```

`logs/verify_report.json` holds the machine-readable results;
`hashes.txt` holds SHA-256 of every data/code/log file.

## Limits

- **Partial only.** No proof for general $m$ is given.
- The SmallGroups library does not contain order 1024; $g(1024)$ is cited, not
  recomputed (the exact count is about $4.9\cdot 10^{10}$ groups).
- The $m=11$ statement is conditional on the cited Conway–Dietrich–O'Brien
  lower bound for $g(2048)$; the exact value of $g(2048)$ is not known
  (order 2048 is the smallest order whose group count is unknown).
- Every count ultimately comes from the SmallGroups library or the $p$-group
  literature; I did not re-derive them from first principles. The independent
  cross-checks are: fresh GAP run vs OEIS vs A000679, plus the classical
  small-order anchors and the awk re-implementation.
- No Lean build was run (this is finite group counting, not a formalisation);
  the Lean statement was only read from the Formal Conjectures repository.
- The GAP environment lives outside the repository
  (`/home/alexis/.cache/gap-1160/env`) because the shared tmpfs was nearly
  full; see `logs/environment.txt`.

## Files

- `code/` – GAP script, cross-check, verifier, awk checks, fetch script.
- `data/` – GAP counts, OEIS snapshots.
- `logs/` – GAP log and timing, cross-check, verifier, awk output, report
  JSON, environment record.
- `body.txt` – submission body; `links.txt` – sources; `hashes.txt` – checksums.

## Submission

Submitted on 2026-12-23 to <https://erdosproblemaday.com/submit> as a
**partial** claim for problem 1160 (one attempt, HTTP 200, queued, slug
**z9n39f**; see `response.html`). The link given is
<https://github.com/TheAlex9817/erdos-mining/tree/master/erdos/1160>.
