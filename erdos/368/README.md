# Erdős #368 — largest prime factor of n(n+1)

## Claim

We provide an exact table of F(n) = largest prime factor of n(n+1) for 1 <= n <= 10,000,000, together with (i) a suffix-minimum ("record low") table and (ii) a threshold table giving, for each prime p, the largest n <= 10^7 with F(n) <= p. All 10,000 OEIS b-file terms reproduce exactly.

## Definition / offset

F(n) = max(P(n), P(n+1)) where P(x) is the largest prime divisor of x (P(1)=1), equivalently the largest prime divisor of n(n+1). Sequence is OEIS A074399 with offset n=1, a(1)=2. Problem page: https://www.erdosproblems.com/368

## Method

Linear-ish sieve computing the largest prime factor gpf[x] for every x up to N+1 by iterating primes p in increasing order and assigning gpf[p*k]=p (so the last assignment is the largest prime). Then F(n)=max(gpf[n],gpf[n+1]). Time O(N log log N), memory O(N) 32-bit integers. Run with nice -n 10, single thread. N=10^7 completed in <1s.

## Results

- Full table: results/F_n_1_to_10000000.gz (binary: int64 N header + N uint32 values), sha256 in manifest.
- Suffix minima: results/suffix_minima.tsv (25 records). The smallest F value attained at or after n becomes a new record at the listed n.
- Thresholds: results/thresholds_maxn_F_le_p.tsv (primes p up to 99991): largest n <= 10^7 with F(n) <= p.

Verification: independent re-sieve with a different code path gives 0 mismatches over all 10^7 entries; 200 random entries verified by trial division; all 25 suffix witnesses verified by trial division; first 10,000 entries match OEIS b-file exactly (0 mismatches).

## Reproduction

Compile: g++ -O2 -std=c++17 code/sieve.cpp -o code/sieve
Run: nice -n 10 ./code/sieve 10000000 results/F.bin results/b074399.txt
Verify: gunzip -c results/F_n_1_to_10000000.gz > /tmp/scratchpad/F.bin && g++ -O2 -std=c++17 code/verify.cpp -o code/verify && ./code/verify /tmp/scratchpad/F.bin

## Novelty / Context

Documented computation frontier before this work: OEIS A074399 b-file contains 10,000 terms (n=1..10000) by Charles R. Greathouse IV (https://oeis.org/A074399/b074399.txt). OEIS comments reference Størmer/Mahler/Pólya/Pasten bounds but no larger exhaustive table of F(n) was found. Problem page: https://www.erdosproblems.com/368. Our contribution extends the exact table to n=10^7 (1000x) and adds suffix-minimum and p-smoothness threshold tables not present in the b-file.

## Limitations

- N=10^7 only; no claim about asymptotic bounds.
- Full table stored compressed (19 MB); raw 39 MB not in repo.
- Threshold table only for primes p <= 99991.
- No proof content; computational evidence only.