# Erdős problem #943 / OEIS A085252 — sums of two powerful numbers

Partial package. Exact census of r(n) = #{(a,b): a,b powerful, a+b=n} (unordered
positive pairs) for n <= 10^8, with record maxima, reproducible code and
independent verification.

## Sources (fetched 2026-12-26 UTC)

- https://mathmining.xyz/ (logs/sources/mathmining_index.html)
- https://www.erdosproblems.com/943 (logs/sources/erdosproblems_943.html)
- https://erdosproblemaday.com/problem/943 (logs/sources/epad_problem_943.html)
- https://erdosproblemaday.com/submission/vq6w5j (logs/sources/epad_submission_vq6w5j.html)
- https://erdosproblemaday.com/submission/jpmk5u (logs/sources/epad_submission_jpmk5u.html)
- https://erdosproblemaday.com/report/943 (logs/sources/epad_report_943.html)
- https://oeis.org/A085252/b085252.txt (logs/sources/oeis_b085252.txt)
- https://oeis.org/A085253/b085253.txt (logs/sources/oeis_b085253.txt)

MathMining rows for 943: 6378u7 (Just A Random Guy, SOLVED-claimed/PARTIAL), jpmk5u
(Adam Haytoumi, PARTIAL/VERIFIED), vq6w5j (Antoine MENAUGES, PARTIAL/PARTIAL).
None of these ids appear in NOORIG. No thealex9817 row exists for 943.

## Result

- Frontier: n <= 10^8.
- Powerful numbers up to 10^8: 21044.
- max r(n) = 89 at n = 67,076,100.
- 30 record-breaking n (see results/records.csv).
- Runtime: 2.9 s single-threaded (nice -n 10), < 4 GB RAM.

## Verification

```
cd independent_verification && python3 verify.py
```

Expected: `RESULT: PASS`.

## Files

- code/enum_powerful_sums.c, code/enum_powerful_sums
- independent_verification/verify.py, erdos_ref.py
- logs/commands.txt, logs/scan/run.log, logs/sources/*
- results/summary.txt, records.csv, powerful_numbers.txt
- manifest.sha256
EOF
echo done