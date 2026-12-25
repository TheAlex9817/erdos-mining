"""Independent squarefree verification for Erdos #675 / OEIS A401757.

Uses deterministic trial division only. No external dependencies.
"""
K1 = 3609452700
K2 = 4108797000
PLATEAU1_END = 241
PLATEAU2_END = 288


def is_squarefree(n):
    if n < 1:
        return False
    x = n
    if x % 4 == 0:
        return False
    if x % 2 == 0:
        x //= 2
    p = 3
    while p * p <= x:
        if x % p == 0:
            x //= p
            if x % p == 0:
                return False
        p += 2
    return True


def check_k(k, nmax):
    return [j for j in range(1, nmax + 1)
            if is_squarefree(j) != is_squarefree(j + k)]


if __name__ == "__main__":
    m1 = check_k(K1, PLATEAU1_END)
    print("K1=%d mismatches 1..%d: %d" % (K1, PLATEAU1_END, len(m1)))
    assert m1 == [], m1[:5]
    m1_next = check_k(K1, PLATEAU1_END + 1)
    print("K1=%d mismatches 1..%d: %s" % (K1, PLATEAU1_END + 1, m1_next))
    assert m1_next == [PLATEAU1_END + 1], m1_next

    m2 = check_k(K2, PLATEAU2_END)
    print("K2=%d mismatches 1..%d: %d" % (K2, PLATEAU2_END, len(m2)))
    assert m2 == [], m2[:5]
    m2_next = check_k(K2, PLATEAU2_END + 1)
    print("K2=%d mismatches 1..%d: %s" % (K2, PLATEAU2_END + 1, m2_next))
    assert m2_next == [PLATEAU2_END + 1], m2_next
    print("OK")
