# Erdős Problem #479 — new strict witnesses beyond the 8·10^10 frontier

**Status: PARTIAL computational package. It does not prove Graham's conjecture**
(infinitely many n for every k ≠ 1). We report **61 previously unsolved negative
k values** (from the 215-entry frontier-unsolved list for |k| ≤ 20,000 searched
to 8·10^10) for which we found and independently verified explicit strict
witnesses n with 8·10^10 < n and 2^n ≡ k (mod n), n > |k|.

## Method

### 0. Frontier fixed first (dated 2026-12-25)

Sources fetched: https://erdosproblemaday.com/problem/479 ,
https://erdosproblemaday.com/submission/bqp3gp (Nicolas Fernando Martini,
PARTIAL 2026-12-22), the linked repository
https://github.com/rolottr/erdos-479-graham-residues at commit c2028c7,
https://mathmining.xyz (embedded RAW row for #479), and
https://oeis.org/A036236 / https://oeis.org/A050259 .
Exact frontier recorded in `logs/frontier_check.txt`:

- 23 negative k values from −93 to −999 have Lean-kernel-checked strict
  witnesses: −93, −117, −141, −203, −251, −285, −321, −353, −369, −523, −623,
  −634, −669, −765, −779, −783, −831, −849, −863, −911, −941, −959, −999
  (pairs in `results/frontier_23_lean_witnesses.tsv`).
- Exhaustive search of the reviewed submission over every n ∈ [2, 8·10^10],
  strict relation n > |k|, for all k ∈ [−20000, 20000]: for negative k,
  19,785 values solved and **215 values still unsolved** up to 8·10^10
  (`results/frontier_unsolved_k_8e10.txt`, copied from the repository's
  `data/e479_negative_k_unsolved_8e10.txt`); positive k: 19,545 solved,
  k = 1 has none. The full published least-n table is shipped as
  `results/frontier_least_n_8e10.tsv.gz` and used by `verify.py`.
- MathMining rows for #479 contain only
  `bqp3gp|479|2026-12-22|Nicolas Fernando Martini|PARTIAL|PARTIAL`.
  OEIS A036236 tabulates positive k; A050259 lists n with 2^n ≡ 3 (mod n).
  No table for negative k ≤ −12 was found by the submission's prior-work
  search; nothing already in the 23 Lean list or the published ≤ 8·10^10
  table is claimed as new.

### 1. Constructive semiprime search n = p·q

For k = −m (m > 0), take n = p·q with p ≥ 2 and q prime. Modulo q, Fermat
gives q − 1 | p(q − 1), hence p q ≡ p (mod q − 1) and
2^(p q) ≡ 2^p (mod q). Therefore **q | (2^p + m)** is necessary for the
q-part. We factor N = 2^p + m with SymPy `factorint` and, for every prime
factor q ≠ p with n = p q > max(m, 8·10^10), check the product directly with
`pow(2,n,n)==n-m`. (When p is composite the direct check is used; no exponent
reduction mod p is assumed.) A timeout on factorint is counted as skipped,
never as a negative result. Code: `code/semiprime_search.py`,
`code/semiprime_all_p.py`; logs in `logs/`.

Base searches actually run (target list = 215 unsolved k):
- prime p from 37 through 199 (35 primes = 7,525 `(p,m)` attempts); `factorint`
  timeout 2 s for p ≤ 137 and 1 s for p ≥ 139; **1,332** attempts timed out and
  were skipped, 6,193 factorizations completed. Logs:
  `logs/semiprime_37_47.log`, `logs/semiprime_53_199.log` (stopped after
  completing p = 137), `logs/semiprime_139_199.log` (p = 139..199 completed;
  1,213 skipped timeouts).
- all integer p from 2 through 100 (99 values = 21,285 attempts; 150 timeout
  skips: 0 in p=2..60 and 150 in p=61..100). Logs `logs/allp_2_60.log`,
  `logs/allp_61_100.log`. These include composite p and repeat prime p.

This search is **constructive, not exhaustive** over n and not exhaustive over
the skipped factorizations; every reported witness is exact regardless.

### 2. Exhaustive C odd-n search beyond 8·10^10

`code/scan_odd.c` (compiled `gcc -O3 -march=native`) scans only odd n in a
supplied interval, computes r = 2^n mod n by exact unsigned-128-bit
square-and-multiply on the bits of n, and records k = −m if 0 < r < n,
m = n − r ≤ 20000, and m is in the frontier-unsolved target list.

Completed chunks cover **every odd n in the continuous interval
[80,000,000,001, 84,000,000,000]** (2,000,000,000 odd values), in four
chunks; total elapsed 1,080 s = 18.0 min (one process per chunk, <= 2
concurrent threads, nice -n 10). Exact chunk bounds, UTC start/end and hits are
in `results/scan_bounds.tsv` and `logs/scan_odd_*`:

lo_n	hi_n	odd_n_scanned	start_utc	end_utc	num_hits	unique_hits_k_n
80100000001	80999999999	450000000	2026-12-25T19:16:05Z	2026-12-25T19:19:45Z	1	-3339:80369665813
81000000001	83000000000	1000000000	2026-12-25T18:47:11Z	2026-12-25T18:56:57Z	1	-13481:82639737883
83000000001	84000000000	500000000	2026-12-25T19:10:40Z	2026-12-25T19:14:48Z	2	-12777:83134547821;-7134:83581044853
80000000001	80100000000	50000000	2026-12-25T19:10:09Z	2026-12-25T19:10:35Z	0	


Four frontier-unsolved k were hit directly: −3339 (n = 80,369,665,813),
−7134 (n = 83,581,044,853), −12777 (n = 83,134,547,821), and −13481
(n = 82,639,737,883; independently also found by the semiprime search at the
same n). Three of these k are odd, one even. Since odd k forces odd n, the
odd-n scan is an exhaustive exclusion over [8·10^10, 8.4·10^10] for the 207 odd
frontier-unsolved k (except the three odd hits). Even n were not scanned; for
the 8 even frontier-unsolved k only odd n were checked (this found −7134), so
no exhaustive even-n claim is made.

### Summary of discovery labels

- Total new frontier-unsolved k with verified strict witness n > 8·10^10:
  **61** (58 credited to the semiprime search, 3 to the exhaustive odd-n scan;
  −13481 is confirmed by both).
- Distinct logged `(k,n)` witness pairs from all discovery logs: 70.
- Smallest |k| newly solved: |k| = 1119 (−1119, n = 369…105307).
- Witness sizes: smallest n = 80,369,665,813, largest n = 187,539,570,331,173,628,129,008,609,118,014,829,796,726,297,260,195,609,341,773 (60 digits).

## Results

One smallest verified witness per new k is stored in `results/new_witnesses.tsv`
(columns `k, n, p, q, method`; `p,q` present for semiprime rows). The 23
published Lean k and the published ≤ 8·10^10 table are disjoint from these 61:

| k | n | discovery |
|---:|---:|---|
| -1119 | 369398779164379359210613768105307 | semiprime_search |
| -1737 | 55549004007008238433347659 | semiprime_search |
| -1925 | 140737488357253 | semiprime_search |
| -3213 | 17223939478644459923989916630744339711 | semiprime_search |
| -3339 | 80369665813 | exhaustive_odd_scan |
| -3381 | 173466793963 | semiprime_search |
| -4995 | 68192391267373 | semiprime_search |
| -5615 | 72589390630613822308655583371525786770589568338270089669 | semiprime_search |
| -7134 | 83581044853 | exhaustive_odd_scan |
| -7337 | 928807058483 | semiprime_search |
| -7629 | 1525180704478201 | semiprime_search |
| -8411 | 73072748074551427 | semiprime_search |
| -8423 | 11017666349639884446602355523 | semiprime_search |
| -8471 | 209789841293 | semiprime_search |
| -8712 | 635655200101 | semiprime_search |
| -8775 | 432297354257 | semiprime_search |
| -9227 | 187539570331173628129008609118014829796726297260195609341773 | semiprime_search |
| -9345 | 192057749464172359 | semiprime_search |
| -9363 | 1017048324979 | semiprime_search |
| -9377 | 322970879807 | semiprime_search |
| -9567 | 801384091085715752156441772108973228897 | semiprime_search |
| -9945 | 1398431837873597 | semiprime_search |
| -10023 | 494557921426018656459731649879011105397749381 | semiprime_search |
| -10185 | 9688790379549522939428957263 | semiprime_search |
| -10449 | 610363439584963 | semiprime_search |
| -10539 | 89989301055710509283 | semiprime_search |
| -10761 | 1199853244564571 | semiprime_search |
| -11529 | 803591612782979681884919355241378396393 | semiprime_search |
| -11955 | 2334280793980986839 | semiprime_search |
| -12231 | 1122149703707 | semiprime_search |
| -12459 | 48415347556394133024695635828993812223279 | semiprime_search |
| -12558 | 1904460289859 | semiprime_search |
| -12777 | 83134547821 | exhaustive_odd_scan |
| -13121 | 2426074170424057674240382797742022323 | semiprime_search |
| -13179 | 737226537251 | semiprime_search |
| -13481 | 82639737883 | semiprime_search |
| -13635 | 172142102190649 | semiprime_search |
| -13835 | 38257800209114513 | semiprime_search |
| -13937 | 25872937366486999 | semiprime_search |
| -14181 | 26369138111460523158079 | semiprime_search |
| -14391 | 1021278977689754698994049829551149 | semiprime_search |
| -14835 | 1104468517849 | semiprime_search |
| -15189 | 5085241840457 | semiprime_search |
| -15551 | 10723472090334655541852239 | semiprime_search |
| -16035 | 1335518663132756144838372854041957 | semiprime_search |
| -16377 | 5299824157352743 | semiprime_search |
| -17501 | 324987967177 | semiprime_search |
| -17529 | 15062392575565381243381573 | semiprime_search |
| -17651 | 2978204730031 | semiprime_search |
| -17669 | 2199023273221 | semiprime_search |
| -17931 | 539038950798037 | semiprime_search |
| -18089 | 3459809875428516054411487499203 | semiprime_search |
| -18171 | 257323015555172923862436255761 | semiprime_search |
| -18435 | 2663060010783384642619449721 | semiprime_search |
| -18461 | 51251229952927 | semiprime_search |
| -18671 | 8720111813523771915067226068723 | semiprime_search |
| -19125 | 2373857976029 | semiprime_search |
| -19323 | 1666220267779 | semiprime_search |
| -19677 | 109145382293 | semiprime_search |
| -19755 | 451069953029 | semiprime_search |
| -19895 | 4971447464153652751815173 | semiprime_search |

`results/direct_scan_hits.tsv` lists the four C-scan hits; `results/summary.json`
has machine-readable totals. All files are <100 MB.

## Verification

Run `python3 verify.py`. It is stdlib-only and independent of the search code:
for every row it checks k is in the 215 frontier-unsolved list, k is not in the
shipped published least-n table, k is not in the 23 Lean list, n > 8·10^10,
n > |k|, and `2^n mod n == n−|k|` by **two** independent Python paths:

1. CPython built-in `pow(2, n, n)`;
2. a written-out binary square-and-multiply loop with no built-in `pow`.

When p,q are given it also checks p*q = n and computes the residue separately
modulo p and modulo q. It checks the 4 direct-scan rows, duplicate k absence,
frontier reference values (−219, −19985 in unsolved; published −93 witness), and
negative controls (changed k and a perturbed n). Observed log:
`logs/verify.log` → `ALL CHECKS PASSED` (61 witnesses, 61 unique k,
direct_scan_hits_ok=4).

A third independent program, `code/VerifyWitnesses.java`, uses
`java.math.BigInteger.modPow` (JDK arithmetic, separate language/runtime) on all
61 rows and reports `JAVA_VERIFICATION_OK checked=61`; log
`logs/verify_java.log`. Every witness's final exact predicate was also checked
inside the discovery programs before output.

## Limitations

- Positive finite witnesses only. Nothing here approaches Graham's conjecture
  (infinitely many n for every k ≠ 1) or proves infinitude for any new k.
- The semiprime search is constructive, not exhaustive: factorint timeouts were
  skipped (1,332 in prime-p runs and 150 in p=61..100 all-p runs), only p ≤ 199
  (prime runs) / p ≤ 100 (all-p runs) were attempted, and only n = p·q
  semiprimes are covered by this construction.
- The exhaustive C scan covers **odd n only** in [8·10^10, 8.4·10^10]; even n
  were not scanned. For odd k this is exhaustive over n because odd k forces
  odd n; for the 8 even k, even n are unchecked. The search does not cover
  [2, 8·10^10] again; that range and the 215 unsolved list are taken from the
  reviewed submission's exhaustive scans.
- We do not claim that any reported n is the least strict solution; beyond
  8·10^10, only the direct-scan interval is exhaustive (odd n), and some
  semiprime witnesses are far outside it.
- No Lean formalization and no human peer review; computations and write-up
  were AI-assisted. If earlier outside work exists beyond the checked sources,
  these are independent verifications, not a first-known claim.

## Novelty

The reviewed 2026-12-22 submission and repository table cover every n
≤ 8·10^10 for |k| ≤ 20,000 and leave 215 negative k unsolved; no earlier table
for negative k ≤ −12 was found in its dated prior-work search. MathMining #479
shows only that submission. Relative to these dated checked sources, our 61 k
were unsolved before this package, and our witnesses all have n > 8·10^10
(smallest 80,369,665,813, largest 60-digit). We do not call them "first known"; we
claim 61 new verified witnesses beyond the recorded frontier.

## Reproduce

```
python3 -m venv /tmp/opencode/479/venv
/tmp/opencode/479/venv/bin/pip install sympy
gcc -O3 -march=native -o /tmp/opencode/479/scan_odd code/scan_odd.c
nice -n 10 /tmp/opencode/479/venv/bin/python code/semiprime_search.py 37 199 1
nice -n 10 /tmp/opencode/479/venv/bin/python code/semiprime_all_p.py 2 100 1
nice -n 10 /tmp/opencode/479/scan_odd 80000000001 84000000000 1 0 \
  results/frontier_unsolved_k_8e10.txt
python3 code/collect_new_witnesses.py
python3 verify.py
javac -d /tmp/opencode/479/java_class code/VerifyWitnesses.java
java -cp /tmp/opencode/479/java_class VerifyWitnesses results/new_witnesses.tsv
```
