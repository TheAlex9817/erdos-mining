# Erdős Problem #1003 — Exact Smooth-Exponent Fermat Classification Through $10^{200}$ ($\omega(O) \le 3$) and $10^{80}$ ($\omega(O)=4, 5 \nmid O$)

**Scope:** Exact partial structural theorems and dual-verified exhaustive finite classifications for [Erdős Problem #1003](https://www.erdosproblems.com/1003) (OEIS [A001274](https://oeis.org/A001274): $\phi(n) = \phi(n+1)$). This repository does **not** prove or disprove the infinitude conjecture.

## Problem Statement & Prior Baselines

Erdős Problem #1003 asks whether there are infinitely many $n \ge 1$ such that $\phi(n) = \phi(n+1)$. Denote by $O$ the odd member and $E$ the even member of $\{n, n+1\}$.

Prior baselines credited and reproduced here:
- **OEIS A001274:** Full sequence enumeration up to $10^{15}$ (42,999 terms; $(5186, 5187)$ the only consecutive pair below $10^{15}$).
- **Erdős Problem a Day working report (Jul 2026):** Proved the radical-kernel bijection, classified all $\omega(O) \le 3$ radicals as $\operatorname{rad}(O) \in \{105, 165, 195, 255\}$ (plus $O \in \{1, 3, 15\}$), and exhaustively classified $\omega(O) \le 3$ solutions for $O \le 2^{64}-1 \approx 1.84 \times 10^{19}$ (11,514 candidates, 15 solutions total) by factoring $O \pm 1$ on every candidate.

## Main Theorems & Certified Results

### 1. New Unconditional Structural Theorems

- **Theorem 1 ($O > 1,\; 3 \nmid O \implies \omega(O) \ge 7$):** Excluding the trivial solution $n = 1, O = 1$ (where $\phi(1) = \phi(2) = 1$), every solution to $\phi(n) = \phi(n+1)$ with $O > 1$ and $3 \nmid O$ satisfies $\omega(O) \ge 7$ (hence $O \ge 5\cdot 7\cdot 11\cdot 13\cdot 17\cdot 19\cdot 23 = 37{,}182{,}145$). Indeed, any solution satisfies $\frac{\phi(O)}{O} \le \frac{1}{2}(1 + \frac{1}{O})$, whereas if $1 \le k = \omega(O) \le 6$ with $3 \nmid O$, then $O \ge T_k := \prod_{i=1}^k p_i$ (the $k$ smallest primes $\ge 5$) and $\frac{\phi(O)}{O} \ge \frac{\phi(T_k)}{T_k} > \frac{1}{2}(1 + \frac{1}{T_k}) \ge \frac{1}{2}(1 + \frac{1}{O})$ for every $1 \le k \le 6$; at the tightest case $k = 6$,
  $$\prod_{p \in \{5,7,11,13,17,19\}} \frac{p-1}{p} = \frac{829440}{1616615} = \frac{165888}{323323} \approx 0.513072 > \frac{1}{2}\!\left(1 + \frac{1}{1616615}\right).$$
- **Theorem 2 (Exact radical classification for $5 \nmid O, \omega(O) \le 4$):** Every solution with $5 \nmid O$ and $\omega(O) \le 4$ either has $(n, O) \in \{(1, 1), (3, 3)\}$ or has $\omega(O) = 4$ and
  $$\operatorname{rad}(O) \in \{3003,\; 3927,\; 4389,\; 4641,\; 5187,\; 5313\} = \{3\cdot 7\cdot 11\cdot\{13, 17, 19, 23\},\; 3\cdot 7\cdot 13\cdot\{17, 19\}\}.$$
- **Theorem 3 (Zero-Factoring Smooth-Exponent Fermat Criterion):** Let $\operatorname{rad}(O) = T$ and write $E = O \pm 1 = U \cdot M$ where $U$ strips all primes $p \mid \phi(T)$ with $p \nmid T$ (so $S_{\rm strip} = \{2\}$ for $\omega(O)=3$ and $S_{\rm strip} \subseteq \{2, 5\}$ for the 6 radicals of Theorem 2). If $\phi(E) = \phi(O)$, then:
  1. $M$ is **squarefree** ($\ell^2 \mid M \implies \ell \mid \phi(E) = \phi(O) \implies \ell \mid T \text{ or } \ell \in S_{\rm strip}$, contradiction);
  2. Every prime $\ell \mid M$ satisfies $(\ell - 1) \mid \phi(O)$;
  3. By Fermat's Little Theorem and CRT, for every integer $g$ coprime to $M$ (in particular **both $g = 2$ and $g = 3$**, since $2 \in S_{\rm strip}$ and $3 \mid T$ unconditionally):
     $$g^{\phi(O)} \equiv 1 \pmod M.$$
  Because $\phi(O)$ is smooth over the prime factors of $T \cdot \phi(T)$, checking $g^{\phi(O)} \equiv 1 \pmod M$ requires **zero factoring** and only $O(\log O)$ modular operations, unlocking searches hundreds of orders of magnitude past $2^{64}-1$.

### 2. Dual-Verified Exhaustive Classification Across 32,641,163 Candidates

| Regime | Radical $T$ | Cutoff | Exact lattice candidates | Certified exact solutions ($n$) |
|---|---:|---:|---:|---|
| $\omega(O) = 3$ | $105 = 3\cdot 5\cdot 7$ | **$10^{200}$** | 4,659,515 | $104, 2204, 2625, 2834$ |
| $\omega(O) = 3$ | $165 = 3\cdot 5\cdot 11$ | **$10^{200}$** | 3,775,629 | $164, 495, 13365$ |
| $\omega(O) = 3$ | $195 = 3\cdot 5\cdot 13$ | **$10^{200}$** | 3,527,783 | $194, 584, 975, 73124$ |
| $\omega(O) = 3$ | $255 = 3\cdot 5\cdot 17$ | **$10^{200}$** | 3,190,942 | $255$ |
| **Subtotal $\omega(O)\le 3$** | **All 4 + $\{1,3,15\}$** | **$10^{200}$** | **15,153,869** | **Exact 15 solutions (none in $(73{,}125, 10^{200}]$)** |
| $\omega(O)=4, 5\nmid O$ | $3003 = 3\cdot 7\cdot 11\cdot 13$ | **$10^{80}$** | 3,340,763 | $7378371$ |
| $\omega(O)=4, 5\nmid O$ | $3927 = 3\cdot 7\cdot 11\cdot 17$ | **$10^{80}$** | 3,015,397 | *(none)* |
| $\omega(O)=4, 5\nmid O$ | $4389 = 3\cdot 7\cdot 11\cdot 19$ | **$10^{80}$** | 2,897,863 | *(none)* |
| $\omega(O)=4, 5\nmid O$ | $5313 = 3\cdot 7\cdot 11\cdot 23$ | **$10^{80}$** | 2,715,467 | $525986$ |
| $\omega(O)=4, 5\nmid O$ | $4641 = 3\cdot 7\cdot 13\cdot 17$ | **$10^{80}$** | 2,813,723 | *(none)* |
| $\omega(O)=4, 5\nmid O$ | $5187 = 3\cdot 7\cdot 13\cdot 19$ | **$10^{80}$** | 2,704,081 | $5186, 5187$ *(consecutive pair)* |
| **Subtotal $\omega(O)=4, 5\nmid O$** | **All 6 radicals** | **$10^{80}$** | **17,487,294** | **Exact 4 solutions (none in $(7{,}378{,}371, 10^{80}]$)** |

## Dual Independent Implementations & Verification

- **Solver A (`solve1003_a.cpp`):** Base-2 smooth-exponent Fermat check ($2^{\phi(O)} \equiv 1 \pmod M$), ascending prime recursion, forbidden-prime pre-sieve $q \le 4{,}000$ (`out_a.json`, 486s on 4 cores).
- **Solver B (`solve1003_b.cpp`):** Independently written base-3 smooth-exponent Fermat check ($3^{\phi(O)} \equiv 1 \pmod M$), reverse prime recursion, disjoint forbidden-prime pre-sieve $q \in (4{,}000, 12{,}000]$ (`out_b.json`, 765s on 4 cores).
- **Deterministic Verifier (`verify.py`, Python stdlib only, `< 2s`):** Re-proves Theorems 1 & 2, independently computes exact lattice candidate counts for all 10 radicals via Python DP matching both C++ solvers, verifies every hit in `out_a.json` $\cup$ `out_b.json` via exact factorization + radical-kernel bijection, live-recomputes all 10 radicals exhaustively in pure Python through $10^{20}$ (strictly past the EPAD $2^{64}-1$ baseline), and passes `--self-test` (`CONTROL_OK` + 3 planted-fault `VIOLATION:` exit `10`).

```sh
python3 verify.py
python3 verify.py --self-test
```
