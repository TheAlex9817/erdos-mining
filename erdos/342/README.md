# Erdos #342: exact Ulam-number gap census up to 10^8 and extension of A400867

## Claim (new computational result)

For the classical Ulam sequence $a_1=1,a_2=2$, $a_{n+1}$ = least integer $>a_n$ with exactly one representation $a_i+a_j$ ($i<j\le n$), we computed **all Ulam numbers up to $X=10^8$** and tabulated the **complete exact histogram of consecutive gaps** $g=a_{n+1}-a_n$ over that range.

Exact main numbers (all $a\le X=10^8$):

| Quantity | Exact value |
| --- | --- |
| Ulam numbers $\le 10^8$ | **7,399,353** (density 0.07399353) |
| Consecutive gaps (pairs $a_n,a_{n+1}\le 10^8$) | **7,399,352** |
| Pairs $a,a+2$ of consecutive Ulam numbers, $a+2\le 10^8$ | **2,733,156** (36.9378% of all gaps) |
| A400867 terms $k$ with $k,k+2\le 10^8$ (adds $k=1,2$) | **2,733,158**; largest = **99,999,933** |
| Largest gap observed | **587**, first at smaller endpoint **933709** (once) |
| Distinct gap sizes occurring | **123** of $1..587$ (e.g. gap 1: 4 times; gap 4: 2 times; gap 9: 3 times) |
| Gap-2 fraction of all gaps | 0.369377751 |
| Outliers ($z<1/3$, $z>2/3$ with $\lambda=856371966/350477575$) | 243 low, 197 high |
| Ulam $u>69$ with $\cos(2\pi u/\lambda)\ge 0$ | **0** |

Checkpoints: $a_{10000}=132788$, $a_{100000}=1351223$, $a_{1000000}=13509072$; $K(10^k)$ for $k=1..8$ = 6, 26, 125, 827, 7584, 74084, 740368, 7399353 (counting $\le 10^k$; only $10^6$ is itself Ulam among these powers).

Files: `results/run_1e8.summary` (summary/checkpoints), `results/run_1e8.gaps` (complete histogram: `gap count first_smaller_endpoint`, all 587 lines including zero-count gap sizes), `results/run_1e8.gap2` (all 2,733,156 smaller endpoints of consecutive gap-2 pairs), `results/A400867_extended.txt` (b-file-style extension of OEIS A400867 with 2,733,158 terms), `results/statistics.txt` (human-readable digest, top/rare gaps, comparison with published 50,000-gap percentages).

## Method

`code/ulam_fast.cpp` implements the residue-ordered candidate-pruning method of Gibbs (2015) with exact integer arithmetic:

* Fix any rational modulus $\lambda=P/Q$ with $P=856371966$, $Q=350477575$ ($\lambda=2.44344296778474343187\ldots$, near the empirical wavelength $2.44344296778474$). For integer $x$ define the normalized residue $z(x)=((xQ)\bmod P)/P\in[0,1)$.
* Maintain the Ulam indicator as a bitmap and the known Ulam indices in a doubly linked list sorted by $z(a_i)$, plus a finger array for $O(1)$ amortized insertion.
* For each $t$ from 3 upward, search for representations $t=x+y$ with $x<y$ among earlier Ulam numbers. Any such pair has $z(x)+z(y)\equiv z(t)\pmod 1$, hence either $\min(z(x),z(y))\le z(t)/2$ or $\max(z(x),z(y))\ge (z(t)+1)/2$. We scan **both** residue ranges exhaustively (with slack $10^{-5}$ to absorb bucket alignment) and additionally brute-force all $a_i>t/2$ when $z(t)<0.24$ or $z(t)>0.80$. Distinct pairs are deduplicated; scanning stops only after 2 distinct pairs are found. If exactly 1 pair exists, $t$ is the next Ulam number.
* **Correctness does not rely on the empirical wavelength conjecture**: the residue dichotomy holds for *every* $\lambda>0$, so pruning removes only candidates that cannot participate in any representation. Near $\lambda\approx2.443442968$ the candidate sets are small (~6.17 representation trials per integer $t$ on average), giving essentially linear runtime. Memory is ~100 MB; 1 thread; runtime 515 s for $X=10^8$.

`code/audit.cpp` is a **fully independent reimplementation** of the same census using a *different* rational modulus $\lambda'=2443442968/10^9 = 2.443442968$ (computed with `__uint128_t` on a different numerator/denominator, separate linked-list/index code, different slack $5\cdot10^{-5}$), enumerating all residue-eligible candidates and recomputing the Ulam indicator, full gap histogram and gap-2 list from scratch.

`verify.cpp` (root) is a completely different, **direct $O(X^2)$** checker: it rebuilds `cnt[s] = min(2, #unordered distinct-summand representations)` for every $s\le X$ from a supplied Ulam list, checks that the greedy rule reproduces the list term by term, checks `cnt[m]==1 iff m is Ulam` for every $m\in[3,X]$, and checks the gap histogram and gap-2 list.

## Exact results (reproduce)

```bash
cd /home/alexis/Documentos/git/General/erdos/342
bash code/build.sh
./code/ulam_fast 100000000 results/run_1e8       # 515 s, 1 thread, ~100 MB; no --full
./code/audit 100000000 > logs/audit_1e8.txt      # 221 s, independent modulus
./code/ulam_fast 3000000 results/prefix_3e6 --full
./verify 3000000 results/prefix_3e6.ulam results/prefix_3e6.gaps results/prefix_3e6.gap2
python3 verify.py
```

`code/build.sh` compiles with `g++ -O3 -march=native -std=c++17`; set `TMPDIR` to a directory with quota if `/tmp` is full. `verify.py` runs every cross-check and prints `ALL CHECKS PASSED` (its log is `logs/verify.log`). `code/direct.cpp` is a minimal direct generator used for additional spot comparisons.

## Independent verification performed

1. **OEIS A002858** b-file (10,000 terms up to 132,788): exact prefix match.
2. **OEIS A400867** b-file (10,000 terms up to 369,257): our `A400867_extended.txt` begins with exactly those 10,000 terms (the first two terms 1,2 correspond to non-consecutive pairs (1,3),(2,4); all subsequent terms are smaller endpoints of consecutive gap-2 pairs).
3. **Direct $O(X^2)$ verifier** (`./verify 3000000 ...`): PASS — every $m\le3,000,000$ has `cnt[m]==1` iff listed as Ulam, and the gap histogram / gap-2 list match exactly.
4. **Independent full-census audit** to $10^8$ (different modulus): identical count 7,399,353, identical full gap-histogram hash `14169437330333269586`, identical gap-2 list hash `16200629079027799854` (`logs/audit_1e8.txt`). Since the gap histogram plus $a_1=1$ determines the entire sequence, this certifies the full Ulam prefix independently.
5. **Published checkpoints**: Gibbs & McCranie (2017) Table 1 $K(10^k)$ for $k=1..8$ match; Gibbs (2015) $a(10^5),a(10^6),a(10^7),a(10^8)$ match; A080288 record gaps $\le587$ all present; A214603 first occurrences: 123 exact agreements, 26 documented firsts beyond $10^8$ (so zero in our range), 0 unexpected disagreements; Jon Wharf's published gap percentages for the first 50,000 gaps agree to $\sim0.1$ percentage point (`results/statistics.txt`).

## Context (what was known before, and why this is new)

* Erdős problem #342 ([erdosproblems.com/342](https://www.erdosproblems.com/342)) asks whether infinitely many pairs $a,a+2$ occur, whether differences are eventually periodic, and whether the density is 0. The best proved upper bound is $a_n\le e^{O(\sqrt n)}$ (Kravitz, [arXiv:2611.17584](https://arxiv.org/pdf/2611.17584)); see also Clément–Steinerberger, *Small gaps in the Ulam sequence*, [arXiv:2501.16285](https://arxiv.org/abs/2501.16285).
* **OEIS A002858** ([oeis.org/A002858](https://oeis.org/A002858)): the public b-file ([b002858.txt](https://oeis.org/A002858/b002858.txt)) tabulates only the first 10,000 terms (up to 132,788). Its comments record much larger individual checkpoints computed by Jud McCranie and Philip Gibbs: $a(10^9)=13517664323$, $a(28\cdot10^9)=378485625853$, and that the only gap-1 pairs below that point are $(1,2),(2,3),(3,4),(47,48)$.
* **OEIS A400867** ([oeis.org/A400867](https://oeis.org/A400867), "Numbers k such that k and k+2 are both Ulam numbers"): its b-file ([b400867.txt](https://oeis.org/A400867/b400867.txt), Seiichi Manyama, Oct 2026) tabulates **10,000 terms up to 369,257**. This is the documented tabulated frontier specifically for $a,a+2$ pairs.
* **Gibbs & McCranie, *The Ulam Numbers up to One Trillion*, viXra:1711.0134 (2017)** ([vixra.org/pdf/1711.0134v1.pdf](https://vixra.org/pdf/1711.0134v1.pdf)): all Ulam numbers $<10^{12}$ were computed with an $O(N)$ algorithm, but the published tables are $K(N)$ and outlier counts at powers of 10 (Table 1), outliers $<10^4$ (Table 2), and record gaps (Table 3). They do **not** publish a full gap-frequency histogram at any $X$ nor a count/list of $a,a+2$ pairs at large $X$ (Table 1's outlier discussion mentions gap-2 pairs qualitatively only).
* **OEIS A214603** ([oeis.org/A214603](https://oeis.org/A214603)) and [a214603.txt](https://oeis.org/A214603/a214603.txt) (Jud McCranie): *first occurrence* of each gap size up to 890 (from computations reaching $\approx7\cdot10^{11}$), not frequency counts. **A080288** ([oeis.org/A080288](https://oeis.org/A080288)) lists only successive record gaps up to 1373.
* **PrimePuzzles Puzzle 215** ([primepuzzles.net/puzzles/puzz_215.htm](http://primepuzzles.net/puzzles/puzz_215.htm), Jon Wharf): percentages of the most popular gaps for the **first 50,000 gaps** (roughly $u\le6.75\cdot10^5$); **decompwlj.net/seq/A002858** ([decompwlj.net/seq/A002858](https://decompwlj.net/seq/A002858)) tabulates 100,000 terms (up to 1,351,223) and remarks that gap 2 carries ~37% of terms.
* **Novelty**: our exact full consecutive-gap frequency distribution over 7,399,352 gaps up to $X=10^8$ (roughly 148x more gaps than the 50,000-gap published percentage sample), the exact gap-2 pair count 2,733,156, and the 2,733,158-term extension of the OEIS A400867 census (273x its 10,000-term b-file) are new tabulated exact data. No source found documents a gap-frequency histogram or exact gap-2 pair census at this scale.

## Limitations

* This is computational evidence, **not a proof** of any of Erdős's three questions (infinitely many $a,a+2$; eventual periodicity of differences; density zero). The observed gap-2 frequency 36.94% and density 0.07399353 are empirical only.
* The value $X=10^8$ is far below the $\sim10^{12}$ private computations of Gibbs & McCranie; our contribution is the *public exact tabulation* of the gap statistics and the A400867 extension, not a new record for raw Ulam-number range.
* $K(10^8)=7,399,353$ counts Ulam numbers $\le10^8$; $10^8$ is not itself Ulam, so it also equals the number $<10^8$ in Gibbs & McCranie's convention.
* Outlier metadata depends on the rational approximation $\lambda=856371966/350477575$ and the strict inequalities $z<1/3$, $z>2/3$; near these boundaries a slightly different decimal $\lambda$ (as used by Gibbs & McCranie) can shift counts by $\pm1$ (we get 197 high outliers vs their 198 for $N=10^8$). Outlier counts are auxiliary and do not enter the core gap/count results, which are modulus-independent by the exact residue argument above.
* `results/run_1e8.gap2` lists smaller endpoints $a$ of consecutive gap-2 pairs with $a+2\le10^8$; `results/A400867_extended.txt` prepends $1,2$ and thus gives all A400867 terms $k\le99999998$ (the last is 99999933). Pairs with $a\le10^8<a+2$ are not determined by this run.
