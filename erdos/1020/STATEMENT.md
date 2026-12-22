# Erdős #1020 — Erdős Matching Conjecture (EMC)

Source: https://www.erdosproblems.com/1020 (page snapshot: `survey/pages/1020.txt`)
Survey row: `survey/INFORME.md` #1020.

## Statement (verbatim from the page)

Let f(n;r,k) be the maximal number of edges in an r-uniform hypergraph which
contains no set of k many independent edges.

For all r >= 3,
    f(n;r,k) = max( C(rk-1, r),  C(n,r) - C(n-k+1, r) ).

## Lean statement (survey/statements.txt, #1020)

theorem erdos_1020 (r : Nat) (hr : 3 <= r) (n k : Nat) (hk : 0 < k)
    (hrk : r * k - 1 <= n) :
  f n r k = max ((r * k - 1).choose r) (n.choose r - (n - k + 1).choose r)

The formalisation requires k >= 1 and n >= r*k - 1 (the smallest n that
accommodates the first construction); at n = r*k - 1 the equality is trivial.
The source page states the formula with no range on n or k, which is not
literally true for tiny n (e.g. r=3,k=2,n=4).

## Notation used in this directory

ex(n, M_{r,k}) := max { |H| : H is an r-uniform hypergraph on n vertices,
                          matching number nu(H) <= k-1 }        (= f(n;r,k))

A = C(rk-1, r)                      (construction: all r-sets of a fixed (rk-1)-set)
B(n) = C(n,r) - C(n-k+1, r)         (construction: all r-sets meeting a fixed (k-1)-set)
EMC(n;r,k) : ex(n, M_{r,k}) = max(A, B(n)).

The range where both terms are relevant ("nontrivial range"): n in [kr, (r+1)k];
B(n) dominates for n >= (r+1)k, A is constant in n.
