# Erdős #829 — exact enumeration of sums of two cubes

## Claim

For positive integers, let \(r(n)\) be the number of **unordered** partitions \(n = a^3+b^3\) with \(1\le b\le a\) (equivalently \(a\ge b>0\)). We exactly enumerate \(r(n)\) for all \(n\le 7\cdot 10^{12}\) and report the maximal partition count, the unique \(n\) attaining it, and the full histogram of representation counts.

Maximal result: \(\max_{n\le 7\cdot10^{12}} r(n)=4\), attained uniquely at
\[
n = 6963472309248 = 19083^3+2421^3 = 18948^3+5436^3 = 18072^3+10200^3 = 16630^3+13322^3 .
\]
This is the known taxicab number \(\mathrm{Ta}(4)\); our computation independently reproduces it and gives the exact census up to \(7\cdot10^{12}\).

Histogram (partitions, \(n\le 7\cdot10^{12}\)):
- \(r=1\): 161419436 values of \(n\)
- \(r=2\): 96892
- \(r=3\): 560
- \(r=4\): 1

Ordered-pair convention (problem's \(1_A*1_A\) with \(A\) cubes of positive integers) is \(R(n)=2r(n)-\epsilon(n)\) where \(\epsilon(n)=1\) if \(n/2\) is a perfect cube (the equal case \(a=b\)), else 0. The maximum and attaining \(n\) are the same under both conventions.

## Definition / convention

Erdős #829: \(A\subset \mathbb N\) set of cubes; is \(1_A*1_A(n)\ll (\log n)^{O(1)}\)? Convolution counts ordered pairs \((x,y)\) of positive integers with \(x^3+y^3=n\). We state the unordered partition count \(r(n)\) with positive cubes \(x\ge y\ge 1\) and relate it to the ordered count above. OEIS A025455 counts \(x\ge y\ge 0\), so \(\text{A025455}(n)=r(n)+1\) when \(n\) is a perfect cube and \(r(n)\) otherwise.

## Method

C++ enumeration: for \(a=1..\lfloor\sqrt[3]{X}\rfloor\), for \(b=1..a\), compute \(s=a^3+b^3\); if \(s\le X\) store \(s\). Sort all sums; scan runs to get counts per \(n\). Memory ~1.3GB at \(X=7\cdot10^{12}\) (161,614,904 pairs), runtime ~10s. Witness extraction by cube-root test.

## Results files

- `results/checkpoints.txt` — maxima at \(10^k\) and histogram.
- `results/n_with_count_ge3_up_to_7e12.txt` — all 561 \(n\) with \(r(n)\ge3\) up to \(7\cdot10^{12}\) (with count).
- `results/verify_small.txt` — independent Python brute-force check.

## Reproduction

```
cd code
g++ -O2 -std=c++17 enumerate.cpp -o enumerate
./enumerate 7000000000000
g++ -O2 -std=c++17 list_high.cpp -o list_high
./list_high 7000000000000 3 > ../results/n_with_count_ge3_up_to_7e12.txt
python3 verify.py 5000
```

## Independent verification

- Python brute force for \(X=5000\) gives identical counts (max 2 at 1729, 4104); histogram matches.
- Witness identities verified exactly by integer cube arithmetic.
- Second pass (list_high) reproduces the same maxima and counts.

## Novelty / Context

Known documented:
- OEIS A025455 table up to \(n=100000\) (Karttunen; includes \(y=0\)): https://oeis.org/A025455
- A001235 taxicab numbers; Ta(4)=6963472309248 known: https://oeis.org/A001235
- Problem page: https://www.erdosproblems.com/829

Our contribution: exact census (histogram and list of all \(n\) with \(\ge3\) representations) up to \(7\cdot10^{12}\), beyond the OEIS tabulated range, with reproducible code and verification. The maximum value itself is known (Ta(4)); we document this honestly and provide the extended exact range/census.

## Limitations

- Does not prove asymptotic bounds; only exact finite enumeration.
- Positive cubes only; signed/zero variants not enumerated.
- Ordered-pair count derived, not separately enumerated (but monotonic transform).
- No claim of new maximum beyond known Ta(4); first 5-representation number (Ta(5)) is beyond this range.