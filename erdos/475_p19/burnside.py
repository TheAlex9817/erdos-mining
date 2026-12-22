#!/usr/bin/env python3
"""Numero de orbitas de F_p^* sobre los t-subconjuntos de F_p^* (Burnside)."""
p = 19


def fixed_by(c, t):
    """Subconjuntos t que fija la multiplicacion por c: uniones de ciclos."""
    seen, cycles = set(), []
    for e in range(1, p):
        if e in seen:
            continue
        x, L = e, 0
        while x not in seen:
            seen.add(x)
            x = (x * c) % p
            L += 1
        cycles.append(L)
    dp = [0] * (t + 1)
    dp[0] = 1
    for L in cycles:
        for s in range(t, L - 1, -1):
            dp[s] += dp[s - L]
    return dp[t]


for t in (13, 14, 15):
    total = sum(fixed_by(c, t) for c in range(1, p))
    assert total % (p - 1) == 0
    print(f"t={t}: sum_c Fix(c) = {total}, orbitas = {total}/{p-1} = {total // (p - 1)}")
