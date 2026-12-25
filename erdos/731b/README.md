# Erdős Problem #731 — extension of A006197 (follow-up)

## Claim

We extend OEIS A006197 (least positive integer m such that m does not divide
binomial(2n,n)) to a full exact table for n = 1..10,000,000, with 0 mismatches
against all 10,000 documented OEIS terms and against the prior table to 1,000,000.
We also report exact record maxima up to n = 10,000,000 (38 records, last (9738896, 409))
and summary statistics (max 409, mean 55.363286).

## Definition / offset

f(n) = least m >= 1 with m ∤ C(2n,n). OEIS A006197, OFFSET 1,1; a(1)=3.
(C(2,1)=2; 1,2 divide 2; 3 does not.)

## Frontier check (2026-12-25)

OEIS A006197 page and b-file (T. D. Noe) document n = 1..10,000 only.
- https://oeis.org/A006197 (page; links b-file)
- https://oeis.org/A006197/b006197.txt (observed last line: "10000 25")
No published frontier beyond 10,000 was found.

## Method

Divisibility via Kummer's theorem: for prime p, v_p(C(2n,n)) equals the number
of carries when adding n+n in base p. For candidate m with factorization
m = prod p_i^{e_i}, m | C(2n,n) iff v_{p_i}(C) >= e_i for all i.
Test m = 2,3,... until one fails. All terms are prime powers (OEIS comment),
but the code tests every m.

Implementation: C++ (code/compute.cpp), -O2, single thread. Precomputed
smallest prime factors; Kummer carry count O(log_p n) per (n,p).

## Validation

- Prefix n=1..10,000 vs freshly fetched OEIS b-file: 0 mismatches.
- Prefix n=1..1,000,000 vs prior f_1000000.txt: 0 mismatches.
- Records/summary (1..10^7) vs prior results: 0 mismatches (38 records, last 9738896 409).
- Independent verifier verify/verify_legendre.py (Legendre formula) on 10,000 terms + 650 random n (including large n) + all 6 record n beyond 1e6: 0 mismatches.

## Exact results

- results/f_10000000.txt.gz: f(n) for n=1..10,000,000 (gzip of "n f(n)" lines; 24 MB).
- results/records_up_to_10000000.txt: 38 record maxima, last (9738896, 409).
- results/summary_10000000.txt: max 409, mean 55.363286 over 1..10^7.

Maxima: up to 1e5 max 167; up to 1e6 max 281; up to 1e7 max 409.

## Reproduction

```
g++ -O2 -std=c++17 code/compute.cpp -o code/compute
nice -n 10 ./code/compute 10000000 out.txt 2000 2000
python3 verify/verify_legendre.py out.txt 10000
```

## Novelty / Context

OEIS A006197 b-file documents n=1..10000 (T. D. Noe). Erdos problem #731 asks
for asymptotic of f(n) for almost all n; EGRS75 gives exp((log n)^{1/2+o(1)}).
No published exact computation beyond n=10000 is documented. Our values for
n>10000 are new exact data; records and statistics quantify the growth.

Sources:
- https://www.erdosproblems.com/731
- https://oeis.org/A006197
- https://oeis.org/A006197/b006197.txt
- Erdos, Graham, Ruzsa, Straus, "On the prime factors of C(2n,n)", Math. Comp. 29 (1975), 83-92.

## Limitations

- Full table stored compressed (gzip) due to size; uncompressed ~100 MB.
- Single-threaded; 1e7 took ~20 s.
- We do not claim any proof of the asymptotic; data only.
