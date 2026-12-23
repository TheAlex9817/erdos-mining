# Submission to erdosproblemaday.com for problem #128 (PARTIAL)

**Problem.** Erdős #128 ($250, Erdős–Rousseau). Let $G$ be a graph on $n$
vertices such that every induced subgraph on $\ge \lfloor n/2\rfloor$
vertices has more than $n^2/50$ edges. Must $G$ contain a triangle?

**Label: PARTIAL** (exhaustive finite verification + exact certificates; the
problem is not settled).

**Result.**

1. *Exhaustive exclusion.* There is no counterexample with $n \le 12$
   vertices: every triangle-free graph on at most 12 vertices has a set of
   $\lfloor n/2\rfloor$ vertices spanning at most $n^2/50$ edges. The search
   enumerates all triangle-free graphs vertex by vertex (all independent
   neighbourhoods, no reduction) with a proven $k$-set pruning; positive and
   negative controls are included. For $n \le 9$ an independent brute force
   over every labeled triangle-free graph agrees ($246{,}348{,}115$ graphs at
   $n=9$).
2. *Exact extremal values.*
   $\mu(n) = \max_{G\ \text{triangle-free}} \min_{|S|=\lfloor n/2\rfloor} e(S)$
   for $5 \le n \le 12$ is $0,0,0,1,0,2,1,2$. In particular
   $\mu(10) = 2 = 10^2/50$, attained exactly by the Petersen graph and by the
   $C_5$ blow-up with parts of size 2 (both verified by an independent exact
   verifier), which is the standard witness that $50$ is best possible.
3. *Blow-up analysis.* For every triangle-free base graph $B$ on $p \le 8$
   vertices,
   $\varphi(B) = \min\{\sum_{uv \in E(B)} y_u y_v : y \in [0,1]^p,\
   \sum_u y_u = p/2\} \le p^2/50$, certified in exact integer arithmetic with
   an explicit rational $y$ (denominator 1024). Among $p \le 8$ equality holds
   only for $C_5$ ($p=5$); the Petersen graph ($p=10$) also attains exactly
   $\varphi = 2 = p^2/50$. For equal-part blow-ups the exact integer minimum
   over half-sets equals $n^2/50$ exactly when $10 \mid n$ ($C_5$; every
   $n = 10m$ for Petersen) and never exceeds it.

**What was known.** Razborov proved the statement with $1/50$ replaced by
$27/1024$ (unconditional record); Sarid claims $131/5000$ conditionally on
Balogh–Clemen–Lidický's max-cut theorem. $C_5$ and Petersen blow-ups show
$1/50$ cannot be lowered. A simulated-annealing census on $\le 26$ vertices
found no counterexample (Cormundus, forum comment on erdosproblems.com/128).

**What this does not do.** It does not settle #128: exhaustive verification
is finite, and the blow-up sweep covers bases with $p \le 8$ only.

**How to check.** Everything is in
https://github.com/TheAlex9817/erdos-mining/tree/master/erdos/128 :
`verify128.py` is an independent exact verifier;
`g++ -O3 -std=c++17 -o tools128 tools128.cpp` and
`./tools128 exh 12 -1 16` reproduces the main run; `logs/` holds the exact
outputs quoted above; `report.md` has the details.

**What is mine.** The code and the runs. No new bound on the problem is
claimed; the contribution is exhaustive verification at small $n$ and exact
blow-up certificates.

**Tools.** SubQ Savant 1.4 (OpenCode), max thinking: wrote and ran all code.
No other model was used. The author has not personally re-checked every
number; everything is reproducible from the committed sources and logs.

Name: thealex9817
