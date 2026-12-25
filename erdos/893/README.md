# Erdős problem #893 / OEIS A046801 — certified extension of τ(2^n−1)

**Status: PARTIAL finite computation.** No resolution of Erdős #893 is claimed.
This package extends the published OEIS A046801 b-file (1212 terms) with
certified exact values of `a(n) = τ(2^n−1)` and extends the partial-sum
sequence OEIS A401468 (`f(n) = Σ_{k≤n} a(k)`).

## Claim

Let `a(n) = τ(2^n−1)` (OEIS A046801) and `f(n) = Σ_{1≤k≤n} a(k)` (OEIS A401468,
the function in Erdős problem #893).

1. **Contiguous extension of A046801 beyond its 1212-term b-file.** We certify
   the 16 new terms `a(1213)..a(1228)`:

   | n | a(n) | n | a(n) |
   |---:|---:|---:|---:|
   | 1213 | 16 | 1221 | 524288 |
   | 1214 | 256 | 1222 | 32768 |
   | 1215 | 8388608 | 1223 | 16 |
   | 1216 | 536870912 | 1224 | 105553116266496 |
   | 1217 | 32 | 1225 | 2097152 |
   | 1218 | 150994944 | 1226 | 64 |
   | 1219 | 512 | 1227 | 64 |
   | 1220 | 3221225472 | 1228 | 2097152 |

2. **Exact values for 246 of the 288 indices 1213..1500**, including the
   contiguous block above (disjoint from it: 230 additional exact values).
   The remaining 42 indices are recorded as **gaps**: FactorDB gives a
   partially factored `2^n−1` with a proven composite cofactor of 217–418
   digits, so `τ(2^n−1)` is **not** known/claimed there. Gaps (42): 1229,
   1231, 1237, 1243, 1249, 1259, 1283, 1291, 1297, 1315, 1319, 1325, 1331,
   1339, 1343, 1345, 1349, 1351, 1357, 1367, 1379, 1381, 1385, 1387, 1403,
   1415, 1417, 1421, 1423, 1429, 1439, 1447, 1451, 1453, 1463, 1465, 1475,
   1477, 1481, 1483, 1493, 1499. (The first gap, n=1229, blocks any further
   contiguous b-file extension.) Notable exact value: n=1279 is the Mersenne
   prime `2^1279−1`, so `a(1279)=2`. The maximum τ in the extension is
   2594073385365405696 at n=1260.

3. **Extension of A401468.** `f(n)` is computed exactly for n=1001..1228
   (228 new terms beyond the A401468 b-file ending at n=1000), using the
   published A046801 b-file for `a(1..1212)` and the new certified values for
   `a(1213..1228)`; `f(1228) = 9943438380420331`. The entire prefix
   `f(1..1000)` matches the OEIS A401468 b-file exactly.

4. **Exactness and checks.** Every reported `τ` is certified from an exact
   factorization: the product of the listed prime powers equals `2^n−1` in
   exact integer arithmetic, and every factor is proven prime by PARI/GP
   `isprime` (single-threaded, `nbthreads=1`). The OEIS b-file tail
   n=1200..1212 is reproduced from certified factorizations (including
   `a(1212)=25165824`), and the b-file prefix n=1..80 is independently
   recomputed by direct PARI/GP `factor(2^n−1)` and matches.

This is finite computational data only; it does not settle Erdős #893.

## Method

- **Factorizations.** `code/fetch_factordb.py` queries the FactorDB API for
  the factorization of `2^n−1` for n=1200..1500 (raw responses cached under
  `/tmp/opencode/893/live/fdb`; consolidated to
  `results/factorizations_source.json`, 301 records: 258 `FF`, 42 `CF`,
  1 `P`). Every record's factor product is re-checked exactly against
  `2^n−1`; all 301 products match.
- **Certified primality.** `code/certify_and_tau.py` collects all 3240
  distinct factor candidates and proves each with PARI/GP 2.19.1
  `isprime(x)` (flag 0, proven), called with `default(nbthreads,1)` and
  `nice -n 10`; results and per-prime times are cached in
  `results/prime_certifications.json`. Result: 3198 proven prime and 42
  proven composite (the 42 composite cofactors of the `CF` records).
- **Classification.** A record is exact iff every listed factor is proven
  prime; then `τ = ∏(e_i+1)`. A `CF` record (one with a composite factor) is
  recorded as a gap and assigned no τ value. `FF` and `P` records with all
  factors prime are exact.
- **f(n).** Partial sums are recomputed from the A046801 b-file and the new
  exact terms; `f(1..1000)` is checked against the A401468 b-file.

## Verification

`code/verify.py` is an offline, stdlib-only (plus PARI/GP subprocess)
independent checker that does not trust the main script's classification:

- Re-checks every factorization product against `2^n−1`.
- Independently proves primality of every distinct factor by a **different
  method**: factors `< 2^64` via deterministic Miller–Rabin in pure Python
  (bases 2, 325, 9375, 28178, 450775, 9780504, 1795265022); factors `≥ 2^64`
  via PARI/GP `isprime(p, 2)` (APRCL proof). Result matches: 3198 prime,
  42 composite.
- Recomputes all τ values, exact/gap classification, contiguous extension,
  and the A401468 extension; checks the b-file tail n=1200..1212; directly
  recomputes `τ(2^n−1)` for n=1..80 via PARI `factor` and matches the b-file;
  checks `f(1..1000)` against A401468 and `f(2n)/f(n) > 2` numerically for
  n=1..614 (minimum ratio 3.0 at n=1); re-checks the MathMining first-ruby
  condition from the raw page.
- Negative controls: perturbed τ, a gap assigned a τ, corrupted product, a
  composite factor with matching product (`63 = 9·7`), and Miller–Rabin traps
  are all rejected.

Actual output is in `logs/verify.log`; it reports `ALL CHECKS PASSED`
(single-threaded, 100% CPU, wall 248.0 s, peak RSS 51,236 KB; 1902 small
factors by deterministic Miller–Rabin, 1338 large factors by PARI APRCL).
The main certification run was also single-threaded (98% CPU, wall 195.4 s,
peak RSS 46,536 KB).

## Files

- `README.md` — this document.
- `body.txt` — claim / checked / not checked / context, ending `claim=partial`.
- `code/check_sources.py` — parses saved live frontier pages.
- `code/fetch_factordb.py` — FactorDB source-table builder with product check.
- `code/certify_and_tau.py` — primality certification and τ/f(n) computation.
- `code/verify.py` — independent offline verification script.
- `results/live/` — raw live page/b-file snapshots (2026-12-25).
- `results/live_sources.json` — parsed frontier and first-ruby condition.
- `results/factorizations_source.json` — FactorDB factorizations (1200..1500).
- `results/prime_certifications.json` — main primality proof cache/timings.
- `results/verify_primality_independent.json` — independent proof cache.
- `results/a046801_extension.tsv` — 288 rows n=1213..1500 (exact/gap).
- `results/a046801_new_contiguous_b.txt` — b-file style 1213..1228.
- `results/a401468_f_extension_b.txt` — b-file style f(n) for 1001..1228.
- `results/extension_summary.json`, `results/verify_summary.json` — summaries.
- `logs/frontier_check.txt` — live source check output.
- `logs/fetch_factordb.log` — source-table build output.
- `logs/certify.log` — main certification run log (single-threaded).
- `logs/verify.log` — independent verification log.
- `logs/commands.txt`, `logs/environment.txt` — commands, versions, resources.
- `manifest.sha256` — checksums of every file except itself.

## Reproduce

```sh
cd erdos/893
nice -n 10 python3 code/check_sources.py > logs/frontier_check.txt
# factorizations are stored offline; to refetch from FactorDB:
# nice -n 10 python3 code/fetch_factordb.py --lo 1200 --hi 1500 \
#     > logs/fetch_factordb.log
nice -n 10 python3 code/certify_and_tau.py > logs/certify.log
nice -n 10 python3 code/verify.py > logs/verify.log
sha256sum -c manifest.sha256
```

Resource limits used: `nice -n 10`, single-threaded (`default(nbthreads,1)`),
peak RSS far below 1 GB, no file > 100 MB, scratch under `/tmp/opencode/893`.

## Context and novelty

Live sources checked on 2026-12-25 (UTC):
- `https://mathmining.xyz`: RAW has 1712 rows, NOORIG has 160 keys; problem
  893 has **0** RAW rows, is not a NOORIG key, and there are **0**
  `thealex9817` rows for 893 (91 `thealex9817` rows globally). Thus the
  problem is not NOORIG and there is no existing "our ruby": the first-ruby
  condition holds.
- `https://www.erdosproblems.com/893`: statement
  `f(n)=Σ_{1≤k≤n} τ(2^k−1)`, asks whether `f(2n)/f(n)` tends to a limit;
  Kovač–Luca [KoLu25] show `limsup = ∞`; formalised statement yes; 0 proof
  claims; revision date 2025-10-20; links OEIS A046801, A401468.
- `https://erdosproblemaday.com/problem/893`: OPEN, database updated
  2025-08-31. Its only listed attempt is the site's working report
  (`/report/893`, date 2026-07-28, PARTIAL): proves the uniform bound
  `f(2n)/f(n) > 2`, a Bang–Zsigmondy weighted reduction, and an exact
  certificate through ratio index n=138 (factorizations through n=276); it
  explicitly says it is not a range extension over Kovač–Luca's
  database-assisted exact data through ratio index 603.
- `https://oeis.org/A046801`: "Number of divisors of 2^n−1"; b-file has 1212
  terms ending `1212 25165824`; table credited to Max Alekseyev (terms 1..500
  T. D. Noe, 501..1206 Amiram Eldar); last modified 2026-12-25.
- `https://oeis.org/A401468`: `a(n) = Sum_{k=1..n} A046801(k)` ("This is f(n)
  in Erdős Problem 893"); b-file has 1000 terms ending
  `1000 532247658549923`.

The new contribution is the certified exact extension of A046801 beyond
n=1212 (16 contiguous terms to n=1228, and exact values for 246 of 288
indices through n=1500, with all 42 unavailable indices documented) and the
A401468 partial-sum extension to n=1228. The underlying factorizations are
taken from the public FactorDB/Cunningham data and were not discovered here;
novelty of the stated exact table as a single consistent extension is
asserted only relative to the sources checked above (no exhaustive literature
search).

## Limitations

- Finite computation only; it does not prove or disprove that
  `f(2n)/f(n) → ∞` (Erdős #893 remains open).
- 42 values with n≤1500 are unknown here because the corresponding
  FactorDB entries have a composite cofactor (217–418 digits). No factor of
  these cofactors was found/claimed; they were only confirmed composite. No
  ECM/GNFS factoring was attempted. In particular n=1229 is the first gap,
  so the b-file extension is contiguous only through n=1228.
- Values for n>1228 beyond the gap are exact for those individual n (each
  `2^n−1` is independently fully factored and certified) but do not form a
  contiguous b-file extension.
- The factorizations themselves were sourced from FactorDB, not discovered
  here; the package's independent contribution is exact product checks,
  proven primality of every factor, and the resulting sequence/partial-sum
  data.
- No MathMining/OEIS submission was made; no git commit/push was performed.
