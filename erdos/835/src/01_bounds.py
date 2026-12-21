#!/usr/bin/env python3
"""Erdos #835 -- exact integer bounds (Stage 1).

Problem (erdosproblems.com/835): does some k>2 admit a coloring of the
k-subsets of [2k] with k+1 colors such that for every (k+1)-subset A all
k+1 colors appear among the k-subsets of A?
Equivalent: chi(J(2k,k)) = k+1 for the Johnson graph J(2k,k).

Exact facts used (each is an integer identity checked below):
* An independent set of J(2k,k) = family of k-subsets pairwise meeting in
  <= k-2 points = (k-1)-(2k,k,1) packing, so alpha = D(2k,k,k-1).
* Counting (k-1)-subsets: k*D <= C(2k,k-1), i.e. D <= C(2k,k-1)/k.
* If S(k-1,k,2k) exists then D = C(2k,k-1)/k (every (k-1)-subset covered once);
  otherwise D <= floor(C(2k,k-1)/k) - 1.
* chi >= ceil(C(2k,k)/alpha).
"""
from math import comb

def s_divisibility(t, k, v):
    """Return (ok, list of (s, lambda) or first failing s)."""
    bad = []
    for s in range(t + 1):
        num, den = comb(v - s, t - s), comb(k - s, t - s)
        if num % den:
            bad.append((s, num, den))
    return bad

print("k  v   C(v,k)  packing_ub  residue  S(k-1,k,2k)  alpha_used  chi_lb  k+1  beats k+1")
for k in range(3, 8):
    v = 2 * k
    ub = comb(v, k - 1) // k
    bad = s_divisibility(k - 1, k, v)
    s_exists = not bad
    alpha = ub if s_exists else ub - 1
    total = comb(v, k)
    chi = -(-total // alpha)
    print(f"{k}  {v:2d}  {total:5d}  {ub:8d}  {comb(v,k-1)%k}  {str(s_exists):11s}  {alpha:8d}  {chi:5d}  {k+1:3d}  {chi > k + 1}")
    if bad:
        for (s, num, den) in bad:
            print(f"      S({k-1},{k},{v}) impossible: lambda_{s} = C({v-s},{k-1-s})/C({k-s},{k-1-s}) = {num}/{den} not integer")
