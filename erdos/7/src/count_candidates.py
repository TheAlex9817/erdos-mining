#!/usr/bin/env python3
"""Count distinct-odd modulus sets with max <= M and sum 1/m >= 1 (exact).

Sums are kept as integers scaled by D = lcm(3,5,...,M), so no rounding.
Also counts how many have size <= K when K is given.
"""
import sys
from math import gcd


def count(M, K=None):
    mods = list(range(3, M + 1, 2))
    n = len(mods)
    D = 1
    for m in mods:
        D = D // gcd(D, m) * m
    w = [D // m for m in mods]
    N = 1 << n
    sums = [0] * N
    total = 0
    total_K = 0
    for mask in range(1, N):
        lb = mask & -mask
        i = lb.bit_length() - 1
        s = sums[mask ^ lb] + w[i]
        sums[mask] = s
        if s >= D:
            total += 1
            if K is None or mask.bit_count() <= K:
                total_K += 1
    return {'M': M, 'K': K, 'odd_moduli': n, 'D': D,
            'sets_sum_ge_1': total,
            'sets_sum_ge_1_and_size_le_K': (total_K if K is not None else None)}


if __name__ == '__main__':
    M = int(sys.argv[1])
    K = int(sys.argv[2]) if len(sys.argv) > 2 else None
    import json
    print(json.dumps(count(M, K), indent=2))
