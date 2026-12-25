# Erdős #468 — exact interval extension of the divisor-prefix debut census beyond \(4\times 10^9\)

**Status: PARTIAL (exact finite computation; no asymptotic result).**

This package computes exact values of the debut count
\[
a(n)=|D_n\setminus\bigcup_{m<n}D_m| \qquad(\text{OEIS A387502})
\]
for **every** integer in the 1,000,000-term interval
\[
4{,}000{,}000{,}000 < n \le 4{,}001{,}000{,}000,
\]
strictly beyond the currently published exact-census frontier (\(4\times10^9\),
a PARTIAL unrerun claim; verified data stops at \(10^9\)).  The interval values
are computed from the definition by a single increasing scan of all
\(m\le 4\times10^9\); the prior census is not used as an input.

## Problem

[erdosproblems.com/468](https://www.erdosproblems.com/468), verbatim:

> For any \(n\) let \(D_n\) be the set of sums of the shape
> \(d_1, d_1+d_2, d_1+d_2+d_3,\ldots\) where \(1<d_1<d_2<\cdots\) are the
> divisors of \(n\). What is the size of \(D_n\setminus \bigcup_{m<n}D_m\)?
> If \(f(N)\) is the minimal \(n\) such that \(N\in D_n\) then is it true that
> \(f(N)=o(N)\)? Perhaps just for almost all \(N\)?

Conventions (OEIS A387502/A387503, Formal Conjectures):
\(D_n\) is the set of prefix sums of the increasing list of divisors \(>1\) of
\(n\), with \(n\) included; \(D_1=\varnothing\).
\(a(n)=|D_n\setminus\cup_{m<n}D_m|\) is the number of **debut** sums at \(n\),
\(U(x)=\sum_{n\le x}a(n)=|\cup_{m\le x}D_m|\) (A387503),
\(Z(x)=\#\{n\le x:a(n)=0\}\),
\(R(x)=\#\{N\le x:N\in D_m\text{ for some }m\le x\}\).
For a prime \(p\le x\), \(a(p)=0\) means \(p\) is already a prefix sum of a
smaller integer; \(Z_p(x)\) counts those primes.

## Exact result for the new interval

File: `results/a_values.bin` — one byte per integer in the interval, in order
\(a(4{,}000{,}000{,}001),\ldots,a(4{,}001{,}000{,}000)\).

* Length: 1,000,000 bytes.
* SHA-256 of the byte stream:
  `141188e8a4c2f3fa29facfb32eb80db2e679d141aac87d10f525881fada15324`
* `results/main_summary.txt` holds the machine-readable summary and full
  histogram \(a(n)=k:k\)-count.

| quantity on \(4\cdot10^9<n\le4.001\cdot10^9\) | value |
|---|---:|
| \(\sum a(n)\) over the interval | 769,530 |
| mean \(a(n)\) on the interval | 0.769530 |
| \(Z\) increment (number with \(a(n)=0\)) | 560,362 (56.0362%) |
| maximum \(a(n)\) in interval | 45, at \(n=4{,}000{,}399{,}200=2^5\cdot3^2\cdot5^2\cdot7^2\cdot17\cdot23\cdot29\) |
| \(\pi(4{,}001{,}000{,}000)-\pi(4\cdot10^9)\) | 45,166 |
| zero-debut primes in interval | 24,702 (54.6916% of those primes) |
| entries with \(a(n)\ge 82\) | 0 |

No new global record occurs in this interval: the published (PARTIAL) frontier
maximum is \(81\) at \(2{,}327{,}925{,}600\), and every value here is \(\le45\).
The top of the interval histogram is
`45:1, 41:1, 38:1, 35:2, 32:2, 31:2, 30:1, 29:2, 28:3, 26:2, 25:9, 24:9, ...`
(full histogram in `results/main_summary.txt`).

Conditional arithmetic **if** the existing 4e9 PARTIAL totals are taken as a
base (they were not rerun here): the combined values at
\(4{,}001{,}000{,}000\) would be
\(U=3{,}089{,}658{,}608\), \(Z=2{,}234{,}706{,}454\),
\(Z_p=104{,}074{,}507\), \(\pi=190{,}006{,}978\).
The new interval itself is computed from scratch and does not depend on those
base numbers.

## Why only an interval, not a full census to a larger round bound

For \(n\le4\cdot10^9\) the largest prefix sum is
\(\max_n(\sigma(n)-1)=20{,}473{,}689{,}599\) (recorded in the twn379
summary). Materialising the union of all prefix sums therefore needs at least
\(20{,}473{,}689{,}600\) bits \(=2{,}559{,}211{,}200\) bytes \(\approx2.38\) GiB
for a bare 1-bit-per-value table (the reference 4e9 implementation reports
about 3.3 GiB with buffers). That already exceeds the 1 GB RAM limit; a full
census to \(5\cdot10^9\) would need a \(\sim25.6\times10^9\)-bit table
(\(\approx3.2\) GB). Splitting by value ranges would require several full
sweeps of \(4\cdot10^9\) integers. We therefore report the honest partial
range: a contiguous 1,000,000-term exact extension immediately above the
frontier, using a bitmap cut at \(X=6\cdot10^9\) plus a small target hash for
interval sums above \(X\). The final run used **single-thread, nice -n 10**,
peak RSS **806,000 KB (about 787 MiB)**, wall time **10 min 0 s**
(`logs/main_run.err`).

## Method

`code/extend468.c` (C11, no dependencies beyond libm):

1. **Phase 0.** Factor the 1,000,000 interval integers by a segmented prime
   sieve and collect every interval prefix sum \(>X=6{,}000{,}000{,}000\) in an
   open-addressing hash table: 688,676 occurrences, **637,485 distinct
   target values**.
2. **Phase 1.** Sweep \(m=2,\ldots,4{,}000{,}000{,}000\) in windows of
   \(2^{18}\) integers. For each window the **two-sweep lemma** adds divisors
   in increasing order without storing divisor lists or sorting:
   first \(d=2,\ldots,\lfloor\sqrt v\rfloor\) at multiples with \(d^2\le n\),
   then \(d=\lfloor\sqrt v\rfloor,\ldots,1\) at multiples with \(d^2<n\) adding
   the cofactor \(e=n/d\) (which increments by 1, so the inner loop has no
   division). Every running sum is a prefix sum. Values \(<2^{23}\) are written
   directly into the cache-friendly first 1 MiB of the bitmap; values in
   \([2^{23},X]\) are counting-sorted by 1 MiB slabs and written slab by slab;
   values \(>X\) are matched against the interval target hash and their seen
   flag set on a hit. The bitmap is 750,000,016 bytes (715 MiB).
   Total candidates handled: 27,771,353,430; high probes: 572,641,809.
3. **Phase 2.** Process \(n=4{,}000{,}000{,}001,\ldots,4{,}001{,}000{,}000\) in
   increasing order. For each \(n\) generate and sort its divisors \(>1\),
   accumulate prefix sums, and count/set those not yet seen in the bitmap
   (\(s\le X\)) or in the target-hash seen flags (\(s>X\)). This yields exact
   \(a(n)\), the histogram, \(\pi\) on the interval and zero-debut primes.
4. **Built-in checkpoints.** While sweeping, at \(n=10^6,10^7,10^8,10^9\) the
   program popcounts the bitmap and compares against published verified values
   from the 10^9 baseline (ty4w37). All four match exactly (see below); this
   exercises the same phase-1 marking code on the first quarter of the scan.

## Independent verification

`verify.py` (Python 3 standard library only) runs offline and ends with
`ALL INDEPENDENT CHECKS PASSED`; actual output is in
`logs/independent_verification.log`. Checks performed:

1. **OEIS literal check.** Recompute \(a(n)\) from the definition for
   \(n\le10{,}000\) by divisor enumeration and compare all 10,000 terms with
   bundled `results/b387502.txt`; partial sums match `results/b387503.txt`.
2. **Self-test against literal definition.** Stored `results/selftest_interval_a.bin`
   from `extend468 200000 20000 400000` matches a fresh Python literal
   computation for all 20,000 terms of \((200000,220000]\) byte for byte.
3. **Main result consistency.** Recomputes length, SHA-256, sum, zero count,
   maximum and its index, full histogram, interval prime count and zero-debut
   prime count from `results/a_values.bin`; all agree with
   `results/main_summary.txt`.
4. **Published checkpoint match** at \(10^6,10^7,10^8,10^9\) (see table below).
5. **Independent medium and large brute checks (C, different algorithm).**
   `code/brute_interval.c` uses explicit segmented factorization, sorted
   divisor lists and the literal prefix-sum/seen definition (no two-sweep):
   * `T=6,000,000, W=50,000, X=8,500,000`: exact `MATCH`, 50,000 terms
     (`logs/verify_6e6_extend.log`, `logs/verify_6e6_brute.log`). This also
     exercises the slab-bucket and \(>X\) hash paths.
   * `T=100,000,000, W=100,000, X=6,000,000,000`: exact `MATCH`, 100,000
     terms, 28.3 s, peak RSS 442,884 KB (`logs/verify_1e8_extend.log`,
     `logs/verify_1e8_brute.log`). This uses the same \(X=6\cdot10^9\) and
     same extend468 code path as the main run.
6. **Deterministic rerun.** The main job was run a second time after fixing a
   SHA-finalization length bug in the program's internal digest (the byte
   stream was already correct and matched independent brute checks); the rerun
   reproduces the identical 1,000,000-byte file and SHA-256
   `141188e8...fada15324`. The first run's logs were replaced by the clean
   rerun logs.

### Published checkpoints passed by the main run

| \(n\) | \(U(n)\) computed = published | \(R(n)\) computed = published | result |
|---:|---:|---:|:---|
| 1,000,000 | 811,945 | 676,495 | PASS |
| 10,000,000 | 7,969,334 | 6,696,147 | PASS |
| 100,000,000 | 78,543,929 | 66,416,200 | PASS |
| 1,000,000,000 | 776,649,757 | 660,062,620 | PASS |

Published source: jartox11 `ty4w37` (VERIFIED 2026-12-23), repository
`jartox11/erdos-mining/problems/468`; values also repeated in the twn379
summary.

## Reproduction

```sh
cd /home/alexis/Documentos/git/General/erdos/468
gcc -O3 -march=native -std=c11 -o /tmp/opencode/468/extend468 code/extend468.c -lm
mkdir -p /tmp/opencode/468/results_main
/usr/bin/time -v nice -n 10 /tmp/opencode/468/extend468 \
    4000000000 1000000 6000000000 /tmp/opencode/468/results_main 0 \
    > logs/main_run.log 2> logs/main_run.err
# (same output file bytes and SHA-256 as shipped results/a_values.bin)
cp /tmp/opencode/468/results_main/a_values.bin results/a_values.bin   # if regenerating
nice -n 10 python3 verify.py | tee logs/independent_verification.log
```

Independent literal brute:

```sh
gcc -O3 -march=native -std=c11 -o /tmp/opencode/468/brute_interval code/brute_interval.c -lm
mkdir -p /tmp/opencode/468/out6e6
/tmp/opencode/468/extend468 6000000 50000 8500000 /tmp/opencode/468/out6e6 0
/tmp/opencode/468/brute_interval 6000000 50000 /tmp/opencode/468/out6e6/a_values.bin
mkdir -p /tmp/opencode/468/out1e8
/tmp/opencode/468/extend468 100000000 100000 6000000000 /tmp/opencode/468/out1e8 0
/tmp/opencode/468/brute_interval 100000000 100000 /tmp/opencode/468/out1e8/a_values.bin
```

Commands, versions and output manifest are in `logs/commands.txt` and
`manifest.sha256`.

## Files

* `README.md`, `body.txt` — package and submission text.
* `code/extend468.c` — main interval-extension program.
* `code/brute_interval.c` — independent literal-definition brute for ranges.
* `code/brute_check_small.py` — independent Python literal check helper.
* `verify.py` — offline independent verification (ends `ALL INDEPENDENT CHECKS PASSED`).
* `results/a_values.bin` — exact \(a(n)\) bytes for \((4\cdot10^9,4.001\cdot10^9]\).
* `results/main_summary.txt` — summary, histogram, checkpoints.
* `results/frontier.json` — parsed frontier facts.
* `results/b387502.txt`, `b387503.txt`, `b167485.txt` — bundled OEIS b-files.
* `results/selftest_interval_a.bin`, `selftest_summary.txt`,
  `verify_1e8_interval_a.bin` — verification fixtures.
* `logs/` — source checks, main run logs, brute logs, verification log, commands.
* `manifest.sha256` — SHA-256 of every file in the package.

## Context and novelty

Live sources checked on 2026-12-25 (all HTTP 200; bodies hashed in
`logs/source_checks.log`):

* **erdosproblems.com/468** — exact statement above; tags number theory,
  divisors; formalised yes; OEIS A167485, A387502, A387503; 0 proof claims.
* **erdosproblemaday.com/problem/468** — OPEN, database updated 2025-08-31;
  four attempts:
  * site working report (2026-07-28, PARTIAL): mean bound
    \(\sum_{n\le x}|D'_n|\le(2\pi/\sqrt3)x\), certified to \(10^6\), records
    25, 29, 32 at 240240, 277200, 942480;
  * `ty4w37` (jartox11, 2026-12-23, VERIFIED): exact \(a(n)\) for all
    \(n\le10^9\); byte SHA-256
    `ccd40bd439d7cb474907f6b5524534d12fd6b814f55c8bea36c25997a144f0c6`;
    \(U(10^9)=776{,}649{,}757\), \(Z=555{,}640{,}762\), max 68 at
    563,603,040;
  * `wggs4t` (Javi Lopez, 2026-12-25, VERIFIED): asymptotic lower bound for
    the count of \(n\in[t/2,t]\) with large \(a(n)\); no exact census beyond
    4e9;
  * `twn379` (Nicolas Fernando Martini, 2026-12-25, **PARTIAL**): claims exact
    \(a(n)\) for all \(n\le4\cdot10^9\), new records
    \(a(1{,}396{,}755{,}360)=73\), \(a(2{,}327{,}925{,}600)=81\), byte SHA-256
    `c8a99bfc...d42ca337`; site review notes the new range up to 4e9 was
    **not rerun** by the reviewer.
* **mathmining.xyz** — RAW has 1712 entries, 160 NOORIG entries; problem 468
  is **not** in NOORIG; RAW contains exactly the three 468 rows `ty4w37`,
  `wggs4t`, `twn379`, none attributed to this workspace; thus no prior ruby
  of ours exists and the three frontier entries are as above.
* **OEIS** — A387502 (record indices 2,12,36,144,336,1320,1980,5040,8400,
  25200,75600,...; mean first 100000 terms 0.8349), A387503 (partial sums),
  A167485 (least witness \(f\) including divisor 1; b-file 20000 terms).
  The bundled b-files are part of the verification.

The new contribution is the exact contiguous 1,000,000-term interval
immediately above the 4e9 frontier (SHA-256
`141188e8a4c2f3fa29facfb32eb80db2e679d141aac87d10f525881fada15324`), with
internal checkpoints matching verified published \(U,R\) through \(10^9\),
plus exact interval histogram and prime statistics. The problem itself, the
asymptotic question \(f(N)=o(N)\) (and the "almost all" variant), and the true
maximal order remain open and are untouched here. No exhaustive priority
search beyond the listed sources was done; "not found in the checked sources"
is not a priority claim.

## Limitations

* Finite computation only; no proof or disproof of any part of #468.
* The new interval (4e9, 4.001e9] was computed by one C implementation. It is
  not backed by a second complete independent run to \(4\cdot10^9\); support
  comes from exact agreement of the same code path with independent literal
  brute force at \(T=6\cdot10^6\) and \(T=10^8\) (100,000 interval terms), from
  the four published checkpoints up to \(10^9\), and from deterministic
  byte-identical rerun.
* The full census up to \(4\cdot10^9\) and beyond was not independently
  reproduced here; the existing 4e9 claim is PARTIAL and was not rerun by its
  reviewer. We neither confirm nor refute the claimed 4e9 totals.
* Membership of prefix sums above \(X=6\cdot10^9\) was tracked only for the
  637,485 target values occurring in the chosen interval, not as a full union
  table; this is sufficient and exact for the reported interval.
* No new global record is claimed (interval maximum 45 < 81). No Lean
  formalization. No exhaustive literature or priority search.
