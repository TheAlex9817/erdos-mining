# Erdős Problem #731 — extension of A006197

## Claim

We extend OEIS A006197 (least positive integer m such that m does not divide
binomial(2n,n)) beyond the documented frontier n=1..10000 (T. D. Noe b-file)
to n=1..1,000,000, with 0 mismatches against all 10,000 documented terms.
We also report exact record maxima up to n=10,000,000 and summary statistics.

## Definition / offset

f(n) = least m >= 1 with m ∤ C(2n,n). OEIS A006197, OFFSET 1,1; a(1)=3.
(C(2,1)=2; 1,2 divide 2; 3 does not.)

## Method

Divisibility via Kummer's theorem: for prime p, v_p(C(2n,n)) equals the number
of carries when adding n+n in base p. For a candidate m with factorization
m = prod p_i^{e_i}, m | C(2n,n) iff v_{p_i}(C) >= e_i for all i.
We test m=2,3,... until one fails. All terms are prime powers (OEIS comment),
but the code tests every m.

Implementation: C++ (`code/compute.cpp`), -O2, single thread. Precomputed
smallest prime factors; Kummer carry count O(log_p n) per (n,p).

## Validation

- Reproduced all 10,000 OEIS b-file terms exactly: 0 mismatches.
- Independent verifier `verify/verify_legendre.py` recomputes v_p via
  Legendre's formula v_p(n!)=(n-s_p(n))/(p-1) and checks 2000 terms plus
  30 random n up to 1e6: 0 mismatches.

## Exact results

- `results/f_100000.txt`: f(n) for n=1..100000.
- `results/f_1000000.txt`: f(n) for n=1..1000000.
- `results/records_up_to_10000000.txt`: 38 record maxima, last (9738896, 409).
- `results/summary_10000000.txt`: max 409, mean 55.3633 over 1..10^7.

Maxima: up to 1e5 max 167; up to 1e6 max 281; up to 1e7 max 409.

## Reproduction

```
g++ -O2 -std=c++17 code/compute.cpp -o code/compute
./code/compute 100000 results/f_100000.txt
python3 verify/verify_legendre.py results/f_100000.txt 2000
```

## Novelty / Context

OEIS A006197 b-file documents n=1..10000 (T. D. Noe). Erdos problem #731 asks
for asymptotic of f(n) for almost all n; EGRS75 gives exp((log n)^{1/2+o(1)}).
No published exact computation beyond n=10000 is documented in OEIS comments/links
or the problem page. Our values for n>10000 are new exact data; records and
statistics quantify the growth and support the refined heuristic.

Sources:
- https://www.erdosproblems.com/731
- https://oeis.org/A006197
- https://oeis.org/A006197/b006197.txt
- Erdos, Graham, Ruzsa, Straus, "On the prime factors of C(2n,n)", Math. Comp. 29 (1975), 83-92.

## Limitations

- Computed up to 1e7 for statistics only (full table not stored due to size);
  full table stored up to 1e6.
- Single-threaded; 1e7 took ~21s. 1e8 would take ~3.5 min and ~1.3GB table.
- We do not claim any proof of the asymptotic; data only.
EOF
echo done