# Erdős problem #128 — sparse halves in triangle-free graphs

**Problem** (Erdős–Rousseau; $250 prize; erdosproblems.com/128).
Let $G$ be a graph with $n$ vertices such that every induced subgraph on
$\ge \lfloor n/2\rfloor$ vertices has more than $n^2/50$ edges. Must $G$
contain a triangle?

Equivalently: does every triangle-free graph $G$ on $n$ vertices have a set
$S$ of $\lfloor n/2\rfloor$ vertices spanning at most $n^2/50$ edges?

**Status of the problem.** Open. Razborov (2021/2022) proved the statement
with $1/50$ replaced by $27/1024$ (the unconditional record); Sarid (2026)
claims $131/5000$ conditionally on a max-cut theorem of Balogh–Clemen–Lidický.
Balanced blow-ups of $C_5$ and of the Petersen graph show that $1/50$ cannot
be improved.

**What this directory contains.** Rigorous finite computations around the
problem. Nothing here settles it. The verified claims are:

1. **Exhaustive small-$n$ exclusion.** There is no counterexample with
   $n \le 13$ vertices: for every triangle-free graph on at most 13 vertices
   some set of $\lfloor n/2\rfloor$ vertices spans at most $n^2/50$ edges
   (`tools128 exh`; $n=13$ takes 3.8 s because its threshold is stronger). For $n \le 9$ this is also confirmed by an independent
   brute force that enumerates *every* labeled triangle-free graph
   (`brute128`).
2. **Exact extremal values.** For $n = 10$ the maximum over triangle-free
   graphs of $\min_{|S|=5} e(S)$ is exactly $2 = n^2/50$, attained by the
   Petersen graph and by the $C_5$ blow-up with parts of size 2. Hence the
   constant $50$ is attained, not just approached. The exact values for
   $5 \le n \le 12$ are tabulated in §3.
3. **Blow-up analysis.** For every triangle-free base graph $B$ on
   $p \le 8$ vertices, the fractional half-density
   $\varphi(B) = \min\{\sum_{uv\in E(B)} y_uy_v : y\in[0,1]^p,\ \sum y_u = p/2\}$
   satisfies $\varphi(B) \le p^2/50$, certified with exact integer arithmetic
   (a rational $y$ with denominator $1024$). Equality is attained only for
   $p = 5$ at $C_5$ among $p\le 8$; the Petersen graph ($p=10$) also attains
   $\varphi = p^2/50 = 2$ exactly. For equal-part blow-ups the exact integer minimum over half-sets attains
   $n^2/50$ exactly when $10 \mid n$ and is strictly below it otherwise: for
   the $C_5$ blow-up ($n = 5m$) this happens iff $m$ is even, and the Petersen
   blow-up ($n = 10m$) attains it for every $m$. A local search over unequal
   part sizes found nothing above $n^2/50$.

The write-up prepared for erdosproblemaday.com is in `submission_body.md`;
the site refused it with HTTP 400 ("We're over the daily intake cap"), see
`submission_status.md`. Nothing was sent by another channel.

**AI disclosure.** Written and run by SubQ Savant 1.4 (OpenCode) with maximum
thinking, in a session orchestrated by Alexis. The claims are machine-checked
by the code here; they have not been refereed.

---

## 1. Reduction to exactly $\lfloor n/2\rfloor$ vertices

**Lemma 1.** Let $k = \lfloor n/2 \rfloor$. If every $k$-set $T$ spans
$e(T) > n^2/50$ edges, then every set $S$ with $|S| \ge k$ spans
$e(S) > n^2/50$ edges.

*Proof.* Average $e(T)$ over the $k$-subsets $T \subseteq S$ ($s = |S|$). Each
edge of $S$ lies in $\binom{s-2}{k-2}$ of them, so the average is
$e(S)\binom{s-2}{k-2}/\binom{s}{k} = e(S)\, k(k-1)/(s(s-1)) \le e(S)$ since
$s \ge k$. All averages are $> n^2/50$, hence $e(S) \ge$ average
$> n^2/50$. $\square$

So only $k$-sets need to be checked; the code does exactly that.

## 2. Exhaustive search for $n \le 13$

`tools128 exh n` is a vertex-by-vertex DFS. At level $v$ the neighbourhood
of $v$ is any independent set of the graph on $[v]$ (no reduction: all are
enumerated), and the graph is pruned when a $k$-set containing $v$ can no
longer reach the threshold. By Lemma 1 the threshold is
$\lfloor n^2/50\rfloor + 1$ edges.

Pruning: for $T \subseteq [v]$, $|T| = k-1$, the $k$-set $T\cup\{v\}$ has
$e(T) + |T \cap N(v)|$ edges. If $e(T) + (k-1) < \lfloor n^2/50\rfloor + 1$
for some $T$ the whole node is pruned; the remaining deficient $T$ are
checked against each candidate $N(v)$.

Observed (16 threads, `logs/exh_n5_12.txt`):

```
exh n=10 k=5 threshold=3 threads=16 tasks=41 nodes=24435 triangle_free_leaves=0 counterexamples=0 time=0.01s
exh n=11 k=5 threshold=3 threads=16 tasks=41 nodes=24435 triangle_free_leaves=0 counterexamples=0 time=0.01s
exh n=12 k=6 threshold=3 threads=16 tasks=41 nodes=181851557 triangle_free_leaves=0 counterexamples=0 time=260.27s
exh n=13 k=6 threshold=4 threads=16 tasks=41 nodes=4037203 triangle_free_leaves=0 counterexamples=0 time=3.77s
```

($n = 14, 15$ were started but not completed in this session: the search tree one level deeper is far larger.)

Two controls. First, with the threshold lowered to the known maximum the
search does find an extremal graph, so the zeros above are a verdict, not
blindness (`logs/exh_maxmin.txt`):

```
exh n=8 k=4 threshold=1 threads=16 tasks=40 nodes=10 triangle_free_leaves=2 counterexamples=2
  solution: 56 112 224 193 131 7 14 28
```

Second, with no pruning at all (threshold 0, `COUNT_ALL=1`) the search
enumerates exactly the labeled triangle-free graphs and reproduces the
brute-force counts of the independent program, so no graph is missed
(`logs/exh_completeness.txt`):

```
exh n=8 k=4 threshold=0 threads=16 tasks=41 nodes=4821989 triangle_free_leaves=4682270 counterexamples=4682270
exh n=9 k=4 threshold=0 threads=16 tasks=41 nodes=251170104 triangle_free_leaves=246348115 counterexamples=246348115
```

`brute128 n` is an independent, deliberately simple program that enumerates
every labeled triangle-free graph and computes the exact maximum of
$\min_{|S|=k} e(S)$:

```
n=6 k=3 threshold=1 triangle_free_graphs=5789 counterexamples=0 best_min=0
n=7 k=3 threshold=1 triangle_free_graphs=133501 counterexamples=0 best_min=0
n=8 k=4 threshold=2 triangle_free_graphs=4682270 counterexamples=0 best_min=1
n=9 k=4 threshold=2 triangle_free_graphs=246348115 counterexamples=0 best_min=0
```

(the $R(3,4) = 9$ phenomenon: on 9 vertices every triangle-free graph has an
independent 4-set). For $n=10$ the brute force needs to enumerate about
$1.5\cdot 10^{10}$ graphs; it was not completed. The exhaustive search gives
the same verdict at $n=10$ and both extremal graphs are exhibited below.

## 3. Extremal certificates at $n=10$

Petersen graph (`graphs/Petersen.txt`) and $C_5$ blow-up with parts 2
(`graphs/C5x2.txt`), verified by the independent Python verifier
(`verify128.py`, `logs/verify_py_certificates.txt`):

```
n=10 k=5 edges=15 triangles=0
threshold: e(S) > n^2/50 = 2.000000  <=>  e(S) >= 3
min over k-subsets: e(S)=2 at S=[0, 1, 2, 8, 9]
COUNTEREXAMPLE (no triangle, condition holds): False

n=10 k=5 edges=20 triangles=0
min over k-subsets: e(S)=2 at S=[0, 1, 2, 6, 7]
COUNTEREXAMPLE (no triangle, condition holds): False
```

Both have $\min e(S) = 2 = n^2/50$ exactly, which is the standard proof that
$50$ is best possible.

The exact extremal value
$\mu(n) = \max_{G \text{ triangle-free}} \min_{|S|=\lfloor n/2\rfloor} e(S)$
for $5 \le n \le 12$, from `tools128 exh n T` for the lower side (a witness
exists at threshold $T$) and the upper side (no witness at $T+1$):

| $n$ | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|
| $k=\lfloor n/2\rfloor$ | 2 | 3 | 3 | 4 | 4 | 5 | 5 | 6 |
| $\mu(n)$ | 0 | 0 | 0 | 1 | 0 | 2 | 1 | 2 |
| $\lfloor n^2/50\rfloor$ | 0 | 0 | 0 | 1 | 1 | 2 | 2 | 2 |

($\mu(9)=0$ is exactly $R(3,4)=9$: every triangle-free graph on 9 vertices
has an independent 4-set. $\mu(10)=2=\lfloor 100/50\rfloor$ is the only case
in this range where the bound is attained; $\mu(8) = 1 = \lfloor 64/50\rfloor$
is tight but not attained in the strict sense.)

## 4. Blow-up analysis

For a triangle-free base $B$ on $p$ vertices and a weight vector
$y \in [0,1]^p$ with $\sum y = p/2$, a half-set of the balanced blow-up can
take $y_i m$ vertices from part $i$ ($m$ per part), spanning
$m^2 \sum_{uv \in E(B)} y_u y_v$ edges. Hence if
$\varphi(B) := \min_y \sum y_u y_v > p^2/50$, the blow-up is a counterexample
for large $m$.

`tools128 sweep-blowup p` enumerates **all** triangle-free graphs on $p$
vertices and certifies $\varphi(B) \le p^2/50$ for each by a rational
$y$ with denominator $1024$ (exact integer check
$50\sum_{uv}y_uy_v \le p^2$ after scaling). Observed:

```
p=5:   388 bases,        best ratio 1/50  exactly (C5)
p=6:   5789 bases,       best ratio 0
p=7:   133501 bases,     best ratio 1/98
p=8:   4682270 bases,    best ratio 1/64
p=9:   not completed (246M bases); best certified ratio found so far 1.5/81 = 1/54
```

No base with $p \le 8$ reaches $1/50$ except $C_5$, and none exceeds it.
The Petersen graph attains exactly $\varphi = 2 = 10^2/50$ (exact rational
enumeration over supports, `blowup.py`).

Exact integer minima over half-sets for equal-part blow-ups
(`blowup_exact_min.py`):

```
C5 blow-up (parts m, n=5m): min = n^2/50 exactly iff n ≡ 0 (mod 10), else below
Petersen blow-up (n=10m):  min = n^2/50 exactly for every m
```

A hill-climbing search over unequal part sizes for
$C_5$ ($5 \le n \le 40$) and Petersen ($11 \le n \le 30$) found no value
above $n^2/50$ (`logs/blowup_parts_search.txt`).

## 5. Limits

- These are finite verifications, not a proof of #128.
- The exhaustive search covers $n \le 12$; it does not cover larger $n$.
- The blow-up sweep covers bases with $p \le 8$; the full statement would
  need all $p$ (and a compactness argument for the limit objects).

## Files

| file | what |
|---|---|
| `verify128.py` | exact Python verifier (triangles, min over $k$-sets) |
| `brute128.cpp` | independent brute force over all labeled triangle-free graphs |
| `tools128.cpp` | C++ search: `check`, `blowup`, `phi`, `sweep-blowup`, `exh` |
| `blowup.py` | $\varphi$ numeric + exact rational enumeration over supports |
| `blowup_exact_min.py` | exact integer minimum for blow-up half-sets |
| `blowup_parts_search.py` | local search over part sizes |
| `graphs/` | certificates: `C5.txt`, `C5x2.txt`, `Petersen.txt` |
| `logs/` | real output of every run quoted above |

## References

- Erdős, Rousseau, Schelp; Erdős, Faudree, Rousseau, Schelp (1994)
- Krivelevich (1995); Keevash–Sudakov (2006); Norin–Yepremyan (2015)
- Razborov, *More about sparse halves in triangle-free graphs* (2021/2022)
- erdosproblems.com/128 (statement, prize, history), erdosproblemaday.com/128
