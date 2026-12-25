import subprocess, sys
from fractions import Fraction

NMAX = 85
PRIMES = [p for p in range(2, NMAX+1) if all(p % d for d in range(2, int(p**0.5)+1))]
# valuation table vp[pidx][x]
VP = {}
for p in PRIMES:
    arr = [0]*(NMAX+1)
    for x in range(1, NMAX+1):
        y = x
        while y % p == 0:
            arr[x] += 1
            y //= p
    VP[p] = arr

def prefilter(a, B):
    """Remove denominators that cannot occur in any solution 1/a = sum_{b in S} 1/b
    using the p-adic unique-largest-valuation obstruction, iterated to a fixpoint."""
    cur = sorted(set(B))
    changed = True
    while changed:
        changed = False
        for b in list(cur):
            for p in PRIMES:
                vb = VP[p][b]
                if vb <= VP[p][a]:
                    continue
                ar = VP[p]
                # unique maximum valuation among cur (and > valuation of a)
                if all(ar[x] < vb for x in cur if x != b):
                    cur.remove(b)
                    changed = True
                    break
    return cur

def kmax_for(a, B):
    # maximum k for which sum of k smallest reciprocals (largest denominators) <= 1/a
    s = Fraction(0)
    k = 0
    for b in sorted(B, reverse=True):
        s += Fraction(1, b)
        if s > Fraction(1, a):
            break
        k += 1
    return k

def sep_mitm_check(a, B, kmin=9, kmax=None):
    """Call sep_mitm, return list of violation tuples (a, b1,...,bk) found (at most 1)."""
    B = sorted(B)
    if kmax is None:
        kmax = kmax_for(a, B)
    if kmax < kmin or len(B) < kmin:
        return []
    args = ['nice','-n','10','./sep_mitm',str(a),str(kmin),str(kmax)] + [str(x) for x in B]
    out = subprocess.run(args, capture_output=True, text=True, timeout=1800)
    viols = []
    for line in out.stdout.splitlines():
        if line.strip():
            t = tuple(map(int, line.split()))
            # exact check
            if len(set(t)) != len(t) or t[0] >= min(t[1:]):
                raise RuntimeError(f'bad tuple {t}')
            if sum(Fraction(1,b) for b in t[1:]) != Fraction(1,t[0]):
                raise RuntimeError(f'non genuine violation {t}')
            viols.append(t)
    return viols

def separate(A, N, kmin=9, stop_first=False):
    """Find k>=kmin violations in A (with a <= N/kmin). Returns list of tuples."""
    viols = []
    A = sorted(A)
    for a in A:
        if a > N // kmin:
            break
        B = [b for b in A if b > a]
        Bf = prefilter(a, B)
        if len(Bf) < kmin:
            continue
        km = kmax_for(a, Bf)
        if km < kmin:
            continue
        vs = sep_mitm_check(a, Bf, kmin, km)
        if vs:
            viols.extend(vs)
            if stop_first:
                return viols
    return viols
