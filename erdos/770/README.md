# Erdős problem #770 (OEIS A263647): exact census of `h(n) = 3` for `n <= 500000`

## Claim

For `h(n)` as in Erdős problem #770 (smallest `l >= 3` such that some `2 <= k < l` has
`gcd(k^n - 1, l^n - 1) = 1`, see also problem #820), `h(n) = 3` holds exactly when
`gcd(2^n - 1, 3^n - 1) = 1`.  We report a complete, exact census of all such `n <= 500000`:

- **192978** values of `n <= 500000` have `h(n) = 3` (density 0.385956);
- all **10000** documented terms of OEIS A263647 (`a(10000) = 24898`) are reproduced exactly;
- **182978 new terms** in `24899 <= n <= 500000`, beginning `24899, 24901, 24902, 24903,
  24905, 24907, 24913, 24914, 24917, 24919, ...` and ending `499999`.

Checkpoint counts `#{n <= X : h(n) = 3}`:

| X | count | density |
|---:|---:|---:|
| 100 | 47 | 0.470000 |
| 1000 | 430 | 0.430000 |
| 10000 | 4089 | 0.408900 |
| 20000 | 8075 | 0.403750 |
| 24898 | 10000 | 0.401639 |
| 50000 | 19885 | 0.397700 |
| 100000 | 39355 | 0.393550 |
| 150000 | 58729 | 0.391527 |
| 200000 | 78001 | 0.390005 |
| 250000 | 97259 | 0.389036 |
| 300000 | 116488 | 0.388293 |
| 400000 | 154773 | 0.386933 |
| 500000 | 192978 | 0.385956 |

Additional exact data: `results/minimal_bad_divisors.txt` lists all **26842** minimal bad
divisors `<= 500000`; `results/exact_bad_gcd.tsv` gives the gcd bit length and (when it fits
in 64 bits) the exact gcd for every one of the **26640** exact-tested bad `n` (the
other 192978 exact-tested values are good with gcd 1);
`results/h_small.txt` gives exact `h(n)` for `n <= 40`, matching the published
`h(1..10) = 3,3,3,6,3,18,3,6,3,12`.  `results/n100000/` preserves the independently
verified `N = 100000` census.

## Method

A prime `p` divides `gcd(2^n - 1, 3^n - 1)` iff `ord_p(2) | n` and `ord_p(3) | n`, i.e.
`d_p = lcm(ord_p(2), ord_p(3))` divides `n`.  Hence badness (`gcd > 1`) is upward closed
under divisibility: if `d` is bad and `d | n`, then `2^d - 1 | 2^n - 1` and
`3^d - 1 | 3^n - 1`, so `n` is bad.  A *minimal bad divisor* is a bad `d` with no smaller
bad divisor.

1. `code/minimal_bad.py` computes all minimal bad divisors `d <= B = 5000` by exact Python
   big-integer GCD: 202 divisors.
2. `code/census.c` (built by `code/build.sh` against `libgmp.so.10`, whose C header is absent
   so the stable `mpz` ABI is declared explicitly) scans `n = 1..500000` on 2 threads
   (`nice -n 10`, 2875 s):
   - if `d | n` for one of the 202 bad divisors, `n` is rejected by exact divisibility
     (280382 values, no big-integer work);
   - otherwise it computes the **exact** GMP `mpz_gcd(2^n - 1, 3^n - 1)` (219618 values)
     and marks `n` good iff the gcd is 1.  Every bad `n` found by exact GCD is necessarily
     a minimal bad divisor `> B`, so the census yields the complete minimal bad divisor list
     up to `N`.
3. The pruning is an exact logical implication, not a heuristic or bounded search; every
   survivor is decided by an exact full-size GCD.  Sum of good `n` = 47959729994;
   FNV-1a 64-bit status checksum = `dc6483a169758319`.

## Reproduction

```sh
cd /home/alexis/Documentos/git/General/erdos/770
sh code/run_all.sh 500000 /tmp/opencode/770/repro 5000 2
```

`code/run_all.sh` downloads https://oeis.org/A263647/b263647.txt, builds `code/census`,
runs the exact census, generates prime-factor certificates, and runs `verify.py`,
`independent_full.py` and `stats.py`.  One-off build/run:

```sh
python3 code/minimal_bad.py 5000 /tmp/opencode/770/minimal_B5000.txt
sh code/build.sh
nice -n 10 ./code/census 500000 5000 /tmp/opencode/770/minimal_B5000.txt <out_dir> 2
python3 code/verify.py <out_dir> /tmp/opencode/770/b263647.txt
```

`results/good_n.txt` starts with the 10000 lines of the OEIS b-file.

## Independent verification

- `code/verify.py` (CPython big ints, independent of GMP and of the C program): all structural
  checks, FNV-1a checksum, `sum_good`, all 14 checkpoint counts, exact reproduction of all
  10000 OEIS b-file terms, divisibility closure of the bad set, exact
  `math.gcd(2**n - 1, 3**n - 1)` at 440 stratified sample `n` (including all `n <= 300`),
  and `g | 2^n - 1`, `g | 3^n - 1` for 26635 exact 64-bit gcd witnesses (`logs/verify_N500000.log`).
- `code/independent_full.py` recomputes **all 43834 exact GCDs for `n <= 100000`** with
  CPython `math.gcd` alone: 0 mismatches (`logs/independent_full_N100000.log`).  The
  `N = 500000` status vector agrees with this fully verified prefix byte-for-byte.
- `code/brute_small.c` is a completely unpruned GMP reference; it agrees with the pruned
  census for every `n = 1..3000` (`logs/brute_small.log`).
- `code/witness_certs.py` produces independently checkable prime-factor certificates
  (`d, p, ord_p(2), ord_p(3)`) for minimal bad divisors: every one of the 4681 minimal bad
  divisors `<= 100000` is certified (`results/n100000/witness_certs.tsv`), and 26635 of the
  26842 minimal bad divisors `<= 500000` additionally have an exact 64-bit gcd witness
  verified by modular exponentiation.
- `code/ordersieve.py` gives a third, order-theoretic cross-check for `n <= 100000`:
  sieving multiples of `lcm(ord_p(2), ord_p(3))` over all 78496 primes `p <= 10^6`
  reproduces 60490 of 60645 bad `n`; the 155 residual bad `n` (152 minimal bad divisors
  and 3 multiples of 3995) have smallest common prime factor `> 10^6` and are certified
  individually (`logs/order_sieve_N100000.log`).

## Context and novelty

Documented computation frontier:

- Erdős problem #770, https://www.erdosproblems.com/770 — asks whether densities `delta_p`
  exist and whether `liminf h(n) = infinity`, and states "It is probably true that `h(n) = 3`
  for infinitely many `n`"; no computational data.
- Erdős problem #820, https://www.erdosproblems.com/820 — lists `H(n)` for `1 <= n <= 10`
  as `3,3,3,6,3,18,3,6,3,12` and identifies the `h(n) = 3` indices as OEIS A263647.
- OEIS A263647, https://oeis.org/A263647 , b-file https://oeis.org/A263647/b263647.txt —
  "Robert Israel, Table of `n, a(n)` for `n = 1..10000`", i.e. the **first 10000 terms,
  ending at `a(10000) = 24898`**; cites Ailon & Rudnick,
  https://arxiv.org/abs/math/0202102 , for the conjecture that the sequence is infinite.
- #770 forum discussion, https://www.erdosproblems.com/forum/discuss/770 — reports a check
  of only the **20000 smallest primes `p`** (1278 with `gcd(2^p-1,3^p-1) > 1`, primes up to
  about 224737), plus isolated statements about `p = 5^k`.

Why ours is new: we extend the exact determination from the 10000 documented terms
(`n <= 24898`) to a **complete census of every integer `n <= 500000`**, a 20-fold extension
in range with 182978 terms beyond the published b-file, plus exact checkpoint counts, the
complete minimal bad divisor census up to `500000`, and prime-factor certificates.  No
full-integer computation beyond `24898` is documented in the sources above.

## Limitations

- This is exact finite-range computational evidence, not a proof of infinitude of A263647,
  of the existence of `delta_p`, or of `liminf h(n) = infinity`.  The observed density
  0.385956 at `5 * 10^5` is a finite-range statistic only (it decreases slowly: 0.401639 at
  `24898`, 0.393550 at `10^5`, 0.385956 at `5 * 10^5`).
- The full `h(n)` (beyond deciding `h(n) = 3`) is computed exactly only for `n <= 40`;
  `h(36) = 1406` is the largest value there, so extending the full `h(n)` table is far more
  expensive than the `h(n) = 3` census.
- The multiplicative-order sieve over `p <= 10^6` is a partial cross-check on `n <= 100000`
  only; completeness of the bad set rests on the exact GCD computations, not on that sieve.
