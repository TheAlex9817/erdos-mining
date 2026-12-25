# Erdos 425(ii), finite values. F_r(n) = largest A in {1..n} whose products of r distinct elements are all distinct. Python 3.8+, no packages.
from itertools import combinations
from math import prod

def good(A, r):                                           # the definition
    P = [prod(c) for c in combinations(A, r)]
    return len(P) == len(set(P))

def table(r, N):                                          # F_r(1), ..., F_r(N) by exhaustive search; F_r(n) is F_r(n-1) or F_r(n-1) + 1
    F = [0]
    def search(x, need, Q):                               # Q[j] = products of j elements chosen so far, all > x
        if need == 0: return True
        if (F[x] if x < len(F) else x) < need: return False
        new = [x*p for p in Q[r - 1]]
        if len(set(new)) == len(new) and not Q[r].intersection(new):
            R = [Q[0]] + [Q[j] + [x*p for p in Q[j - 1]] for j in range(1, r)] + [Q[r].union(new)]
            if search(x - 1, need - 1, R): return True
        return search(x - 1, need, Q)
    for n in range(1, N + 1): F.append(F[-1] + search(n, F[-1] + 1, [[1]] + [[] for _ in range(1, r)] + [set()]))
    return F[1:]

primes = [p for p in range(2, 84) if all(p % q for q in range(2, p))]
f4 = [1 + sum(p <= n for p in primes) + sum(m <= n for m in (4, 9, 16, 25, 32, 49, 64, 81)) for n in range(1, 84)]   # the claimed table
print('claimed F_4(n), n = 1..83:', *f4)

# Lower bounds: these sets, plus the primes between n0 and n. The 1 is left out in the first six; without it all SUBSET products are distinct.
W = {4: [2, 3, 4], 9: [2, 3, 4, 5, 7, 9], 16: [5, 7, 9, 11, 12, 13, 14, 15, 16], 25: [7, 9, 11, 13, 15, 16, 17, 19, 20, 21, 22, 23, 25],
     32: [5, 7, 11, 13, 14, 17, 19, 21, 23, 24, 25, 27, 29, 30, 31, 32],
     49: [7, 11, 13, 17, 19, 23, 25, 26, 27, 29, 31, 35, 36, 37, 39, 41, 42, 43, 47, 48, 49],
     64: [8, 11, 13, 15, 17, 19, 23, 26, 29, 31, 37, 41, 43, 47, 49, 50, 52, 53, 54, 55, 56, 59, 61, 63, 64],
     81: [8, 9, 13, 15, 17, 19, 23, 25, 26, 29, 31, 33, 37, 41, 43, 47, 49, 52, 53, 59, 61, 63, 64, 67, 71, 73, 77, 79, 80, 81]}
def subset_products_distinct(B):
    for q in primes:                                      # if q divides only one b in B, the exponent of q tells if b is used: drop b
        m = [b for b in B if b % q == 0]
        if len(m) == 1: return subset_products_distinct([b for b in B if b != m[0]])
    s = {1}
    for b in B:
        t = {b*p for p in s}
        if s & t: return False
        s |= t
    return True
ok4 = okg = True; not_g = []
for n in range(4, 84):
    n0 = max(k for k in W if k <= n); B = W[n0] + [p for p in primes if n0 < p <= n]
    ok4 = ok4 and len(B) + 1 == f4[n - 1] and good([1] + B, 4)
    if not subset_products_distinct(B): not_g.append(n)
print('sets of these sizes with distinct 4-products for n = 4..83:', ok4, '| without the 1, all subset products distinct for n = 4..63:', min(not_g) > 63)

E = [3, 5, 8, 9, 10, 12]
print(E, 'good for r = 4:', good(E, 4), '| good for r = 2:', good(E, 2), '| 3*10*12 =', 3*10*12, '= 5*8*9 =', 5*8*9)
t = table(4, 27); print('exhaustive search, F_4(1..27):', *t, '| equal to the claimed table:', t == f4[:27])
T = {r: table(r, 16) for r in range(2, 17)}
for n in (9, 11, 13, 16):
    print(f'n = {n}: F_4 = {T[4][n-1]}; F_r for r = 2..{n}:', *[T[r][n-1] for r in range(2, n + 1)], f'| F_r = F_4 for 4 <= r <= {T[4][n-1]-3}:', all(T[r][n-1] == T[4][n-1] for r in range(4, T[4][n-1] - 2)))
