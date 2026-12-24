#!/usr/bin/env python3
import sys

def greedy_int(n):
    R = n
    M = n
    a0 = n+1
    chosen = [a0]
    R <<= (a0 - M)
    M = a0
    R -= a0
    prev = a0
    while R != 0:
        a = prev + 1
        while True:
            if a > M:
                R <<= (a - M)
                M = a
                if a <= R:
                    break
                a += 1
                continue
            term_scaled = a << (M - a)
            if term_scaled <= R:
                break
            a += 1
        chosen.append(a)
        if a > M:
            R <<= (a - M)
            M = a
            R -= a
        else:
            R -= a << (M - a)
        prev = a
    return chosen

if __name__ == "__main__":
    n=int(sys.argv[1])
    w=greedy_int(n)
    print(n, len(w), w[0], w[-1])
PY