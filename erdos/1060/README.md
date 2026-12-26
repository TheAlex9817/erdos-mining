# Erdős #1060 — census of f(n)=#{k: k*sigma(k)=n} for n<=10^12

## Claim

Exact finite census of f(n) (OEIS A327153) for all n <= 10^12, by enumerating
k <= 10^6 via a divisor-sum sigma sieve:

- 785,891 distinct n with f(n) >= 1.
- Histogram: f=1: 762,138; f=2: 23,099; f=3: 648; f=4: 6.
- Maximum f(n) for n <= 10^12 is 4, attained at 6 values:
  5,418,319,872; 6,499,584,000; 162,549,596,160; 715,218,223,104;
  857,945,088,000; 986,134,216,704.
- Least n with f=2: 336; f=3: 333,312; f=4: 5,418,319,872.
- Records: (1,1), (336,2), (333312,3), (5418319872,4).
- All 23,753 n with f(n) >= 2, with witnesses k, are listed in
  `results/n_with_f_ge_2.txt`.

## Method

Divisor-sum sieve computes sigma(k) for k <= 1,000,000 (O(N log N), ~3 s,
< 4 GB RSS). Then n = k*sigma(k) is tallied when n <= 10^12. Completeness:
for k >= 2, sigma(k) >= k+1, so k*sigma(k) >= k(k+1); hence every
preimage of n <= 10^12 has k <= 10^6. Enumeration is therefore complete for
n <= 10^12. Run with nice -n 10, single-threaded, 7.15 s total.

## Verification

- B-file prefix (OEIS A327153, n = 1..65537): 0 mismatches (all 65,537 terms).
- Independent trial-division sigma for k <= 5,000: 0 mismatches vs sieve.
- Independent divisor-enumeration f(n) for n <= 65,537: 0 mismatches vs b-file.
- All 23,753 witnesses re-verified by trial-division sigma: 0 bad.
- Negative control: altered counts differ from computed.

## Novelty / Context

OEIS A327153 b-file covers n = 1..65,537 only. This package extends the
census to n <= 10^12, providing the first complete list of n <= 10^12 with
f(n) >= 2 and exact witnesses. The asymptotic question of Erdős #1060 remains
open; this is a finite computational partial result.

Sources:
- https://www.erdosproblems.com/1060
- https://erdosproblemaday.com/problem/1060
- https://erdosproblemaday.com/report/1060
- https://oeis.org/A327153
- https://oeis.org/A327153/b327153.txt
- https://mathmining.xyz

## Limitations

Only n <= 10^12 (k <= 10^6). Values with n > 10^12 are not tallied.
f(n)=0 is not explicitly enumerated over all n <= 10^12 (only represented n).
No asymptotic proof. Erdős #1060 remains open.
