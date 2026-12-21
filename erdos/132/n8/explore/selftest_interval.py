#!/usr/bin/env python3
"""Soundness tests for the fixed-point interval arithmetic in bb132.

For random rational intervals [a,b] (endpoints snapped to the grid lo/D, hi/D)
and random rational points inside them, the exact rational value of the
operation must lie inside the computed interval.
"""
import random
from fractions import Fraction as F
from bb132 import D, ild, isb, iml, isq, isq_rt, ihalf

def snap_lo(x): return (x.numerator * D) // x.denominator
def snap_hi(x): return -((-(x.numerator * D)) // x.denominator)

def rand_iv(lo=-2, hi=2):
    a = F(random.randint(lo*8, hi*8), 8)
    b = F(random.randint(lo*8, hi*8), 8)
    if a > b: a, b = b, a
    return (snap_lo(a), snap_hi(b))

def inside(iv, x):
    return F(iv[0], D) <= x <= F(iv[1], D)

def point_in(iv):
    return F(random.randint(iv[0], iv[1]), D)

random.seed(11)
bad = 0
for trial in range(20000):
    A = rand_iv(); B = rand_iv()
    x = point_in(A); y = point_in(B)
    for f, g in ((ild, lambda a,b: a+b), (isb, lambda a,b: a-b), (iml, lambda a,b: a*b)):
        iv = f(A, B)
        if not inside(iv, g(x, y)):
            bad += 1
            print("FAIL", f.__name__, A, B, x, y, iv)
            break
    ivs = isq(A)
    if not inside(ivs, x*x):
        bad += 1; print("FAIL sq", A, x, ivs)
    if A[0] >= 0:
        ivr = isq_rt(A)
        import math
        # exact sqrt may be irrational: check bounds: lo^2 <= x and hi^2 >= x
        if not (F(ivr[0],D)**2 <= x <= F(ivr[1],D)**2):
            bad += 1; print("FAIL sqrt", A, x, ivr)
    ivh = ihalf(A)
    if not inside(ivh, x/2):
        bad += 1; print("FAIL half", A, x, ivh)
print("interval tests done, failures:", bad)
