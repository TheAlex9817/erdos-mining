#!/usr/bin/env python3
"""Formula and literature status for Erdős #1020 (EMC) on n in [k*r, (r+1)*k].

A = C(rk-1, r)                 first construction
B = C(n,r) - C(n-k+1, r)       second construction
EMC: ex(n, M_{r,k}) = max(A, B).

Status tags:
  PROBADO   proved in the literature (reference given)
  ABIERTO   not covered by the results listed in survey/pages/1020.txt
"""
from math import comb

def status(r, k, n):
    if k == 1:
        return "PROBADO", "trivial (no 1-matching: H empty)"
    if n < k * r:
        return "PROBADO", "trivial: complete r-graph on n<kr vertices has nu<k"
    if n == k * r:
        return "PROBADO", "Kleitman [Kl68]"
    if r == 2:
        return "PROBADO", "Erdos-Gallai [ErGa59]"
    if k == 2:
        return "PROBADO", "Erdos-Ko-Rado (n >= 2r)"
    if r == 3:
        return "PROBADO", "Luczak-Mieczkowska [LuMi14] (all k)"
    # large-n theorems, checked numerically for the range
    import math
    if n > 2 * k * r * r / math.log(r):
        return "PROBADO", "Frankl-Luczak-Mieczkowska [FLM12] n>2k r^2/log r"
    if n >= 3 * k * r * r:
        return "PROBADO", "Huang-Loh-Sudakov [HLS12]"
    if n >= 2 * k * r ** 3:
        return "PROBADO", "Bollobas-Daykin-Erdos [BDE76]"
    if n > 100 * k * k * r:
        return "PROBADO", "Frankl-Furedi [FrFi87]"
    if r >= 5 and k > 101 * r ** 3 and n < k * (r + 1.0 / (100 * r)):
        return "PROBADO", "Kolupaev-Kupavskii [KoKu23]"
    if n <= k * (r + 1.0 / (2 * r ** (2 * r + 1))):
        return "PROBADO", "Frankl [Fr17]"
    return "ABIERTO", "not covered by survey/pages/1020.txt"

def main():
    print(f"{'r':>2} {'k':>2} {'n':>3} {'C(n,r)':>8} {'A':>8} {'B':>8} {'EMC':>8}  status")
    for r in range(2, 6):
        for k in range(1, 5):
            for n in range(k * r, (r + 1) * k + 1):
                A, B = comb(r * k - 1, r), comb(n, r) - comb(n - k + 1, r)
                st, why = status(r, k, n)
                print(f"{r:>2} {k:>2} {n:>3} {comb(n,r):>8} {A:>8} {B:>8} {max(A,B):>8}  {st:8} {why}")

if __name__ == "__main__":
    main()
