# Erdős #414 — exact square-frontier certificate at \(N=10^{12}\)

## Claim

Finite theorem (computational, exact): for every \(1\le m,n\le 10^{12}\), the orbits of \(m\) and \(n\) under
\[
T(x)=x+\tau(x)
\]
coalesce, where \(\tau(x)\) is the number of positive divisors of \(x\). Equivalently, every integer in \([1,10^{12}]\) lies in one connected component of the undirected graph with edges \(x\sim T(x)\).

This extends the documented finite frontier \(10^{10}\) (erdosproblemaday working report) and the \(10^{8}\) Mian–Siddique certificate. It does **not** solve the open infinite problem.

## Definitions and offset

- \(\tau(n)\): divisor count.
- \(h_1(n)=T(n)\), \(h_k(n)=T(h_{k-1}(n))\).
- Orbits are strictly increasing, so two starts coalesce iff their forward orbits meet.
- Square-frontier reduction (Li, arXiv:2606.17926; erdosproblemaday report): for \(N=k^2\), every component meeting \([1,N-1]\) is represented by a frontier point \(N+r\) with \(r\in E\), where \(E=\{\tau(N-j)-j : 1\le j\le 2k-2,\ \tau(N-j)\ge j\}\). If all \(N+r\) (\(r\in E\)) lie in one component, then all \(n<N\) do.

Here \(k=10^6\), \(N=10^{12}\).

## Method

1. Segmented divisor-count sieve over \([N-2k+2,\ N+8\cdot 10^7]\) = \([999998000002,\ 1000080000000]\) (81,999,999 integers).
2. Enumerate active deficits \(j\) with \(\tau(N-j)\ge j\): 32 deficits, 27 distinct frontier offsets \(r\).
3. Build reference orbit starting at \(N+1\); follow each frontier orbit until it hits the reference orbit.
4. All 27 frontier orbits meet the reference orbit; common meeting value \(1000030000878\) (reference index 1886818).
5. Square bridge on reference segment: \(1000015^2=1000030000225\), \(\tau=9\).
6. \(N\) itself reaches the reference orbit in 4 steps (value \(1000000000195\), index 13).

## Exact results

- \(k=10^6\), \(N=10^{12}\)
- factored interval: \([999998000002,\ 1000080000000]\), length 81,999,999
- active deficits: 32
- frontier endpoints: 27
- reference orbit length: 3,495,638
- max join steps: 965,021
- all frontier orbits meet: true
- checksum64 of \(\tau\) segment: `e20be8e1405051a5`
- runtime: 16.6s, peak RSS 948 MiB (single thread)

Full tables: `results/active_deficits.tsv`, `results/joins.tsv`.

## Reproduction

```sh
cd /home/alexis/Documentos/git/General/erdos/414
g++ -O2 -std=c++17 code/frontier_cert.cpp -o code/frontier_cert
nice -n 10 ./code/frontier_cert 1000000 80000000 > logs/run_1e12.txt
python3 verify.py
```

## Independent verification

`verify.py` recomputes \(\tau(N-j)\) for all 32 active deficits by trial division (primes up to \(10^6\)) and checks the square bridge \(\tau(1000015^2)=9\). All 32 deficits matched; no mismatches.

## Novelty / Context (sources)

- Erdős–Graham, *Old and New Problems and Results in Combinatorial Number Theory* (1980), p.82 (problem attributed to Spiro).
- OEIS A064491 (orbit of 1).
- Li, *Square-Annular Dynamics and Coalescence Frontiers for \(n+\tau(n)\)*, arXiv:2606.17926 (2026).
- erdosproblemaday working report: exact frontier at \(10^{10}\) (accessed 2026-07-28).
- Mian–Siddique, kernel-checked certificates up to \(10^8\) (arXiv:2609.22298).

Our new contribution is the exact certificate at \(10^{12}\), beyond the documented \(10^{10}\) frontier, with full active-deficit and join tables.

## Limitations

- Finite theorem only; no uniform statement for all \(n\).
- The square-frontier route still requires a uniform square-hitting lemma for the infinite problem.
- Single-threaded C++; memory ~1 GiB for this range.
- Does not prove or disprove Erdős #414.