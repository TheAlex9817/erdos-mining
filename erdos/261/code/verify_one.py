#!/usr/bin/env python3
import sys
from fractions import Fraction

def verify(n, a_list):
    if len(a_list) < 2:
        return False, "t<2"
    if len(set(a_list)) != len(a_list):
        return False, "not distinct"
    if any(a < 1 for a in a_list):
        return False, "a_i<1"
    M = max(a_list + [n])
    lhs = n * (1 << (M - n))
    rhs = sum(a * (1 << (M - a)) for a in a_list)
    return lhs == rhs, "ok" if lhs==rhs else "mismatch"

if __name__=="__main__":
    # read line "n\tcomma"
    line=sys.stdin.readline().strip()
    n_str, a_str = line.split("\t")
    n=int(n_str)
    a=[int(x) for x in a_str.split(",")]
    ok,msg=verify(n,a)
    print(n, ok, msg, "t=",len(a), "max=",max(a))
PY