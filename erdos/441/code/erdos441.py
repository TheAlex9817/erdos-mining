"""Erdős #441 helpers: g(N) exact via branch-and-bound on precomputed compatible pairs.

Usage:
  python3 code/erdos441.py N            # print g(N)
  python3 code/erdos441.py N --witness  # print g(N) and a witness set
"""
import pickle, sys, os, math

HERE = os.path.dirname(os.path.abspath(__file__))
PAIRS_PATH = os.path.join(HERE, "pairs_10000.pkl")

def load_pairs(path=PAIRS_PATH):
    with open(path, "rb") as f:
        maxN, edges = pickle.load(f)
    return maxN, edges

def build_adj(N, edges):
    adj = [0] * (N + 1)
    for (a, b, l) in edges:
        if l <= N and a <= N and b <= N:
            adj[a] |= (1 << (b - 1))
            adj[b] |= (1 << (a - 1))
    return adj

def g(N, edges):
    adj = build_adj(N, edges)
    ALL = (1 << N) - 1
    best = [0]
    sys.setrecursionlimit(100000)
    def expand(Rsize, P, X):
        if P == 0 and X == 0:
            if Rsize > best[0]:
                best[0] = Rsize
            return
        if Rsize + P.bit_count() <= best[0]:
            return
        union = P | X
        p = (union & -union).bit_length()
        nbr_p = adj[p] if p <= N else 0
        cand = P & ~nbr_p
        while cand:
            lsb = cand & -cand
            cand ^= lsb
            v = lsb.bit_length()
            newP = P & adj[v]
            newR = Rsize + 1
            if newR + newP.bit_count() > best[0]:
                expand(newR, newP, X & adj[v])
            P &= ~lsb
            X |= lsb
            if Rsize + P.bit_count() <= best[0]:
                break
    expand(0, ALL, 0)
    return best[0]

def max_clique(N, edges):
    adj = build_adj(N, edges)
    ALL = (1 << N) - 1
    best = [0]
    bestset = [[]]
    sys.setrecursionlimit(100000)
    def expand(R, P, X):
        if P == 0 and X == 0:
            if len(R) > best[0]:
                best[0] = len(R)
                bestset[0] = list(R)
            return
        if len(R) + P.bit_count() <= best[0]:
            return
        union = P | X
        p = (union & -union).bit_length()
        nbr_p = adj[p] if p <= N else 0
        cand = P & ~nbr_p
        while cand:
            lsb = cand & -cand
            cand ^= lsb
            v = lsb.bit_length()
            R.append(v)
            newP = P & adj[v]
            if len(R) + newP.bit_count() > best[0]:
                expand(R, newP, X & adj[v])
            R.pop()
            P &= ~lsb
            X |= lsb
            if len(R) + P.bit_count() <= best[0]:
                break
    expand([], ALL, 0)
    return best[0], sorted(bestset[0])

def construction_size(N):
    small = 0
    k = 1
    while 2 * k * k <= N:
        small += 1
        k += 1
    lo = math.ceil(math.sqrt(N / 2.0))
    hi = math.floor(math.sqrt(2.0 * N))
    if lo % 2:
        lo += 1
    if hi % 2:
        hi -= 1
    mid = 0
    if lo <= hi:
        mid = (hi - lo) // 2 + 1
    overlap = 0
    for m in range(lo, hi + 1, 2):
        if 2 * m * m <= N:
            overlap += 1
    return small + mid - overlap

def lcm(a, b):
    return a * b // math.gcd(a, b)

if __name__ == "__main__":
    maxN, edges = load_pairs()
    N = int(sys.argv[1])
    if N > maxN:
        print(f"N={N} exceeds precomputed max {maxN}", file=sys.stderr)
        sys.exit(1)
    if "--witness" in sys.argv:
        sz, S = max_clique(N, edges)
        print(sz)
        print(" ".join(map(str, S)))
    else:
        print(g(N, edges))
