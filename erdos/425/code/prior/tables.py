"""Compares the outputs of the programs with the table of F_4 (data/witnesses_F4.txt, checked by check_witnesses.py) and with published tables,
and lists the values of r for which F_r(n) = F_4(n). Usage: tables.py 40_brute.txt 50_chain.txt 60_families.txt 70_third.txt"""
import os, re, sys
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
F = {int(l.split()[0]): int(l.split()[1]) for l in open(os.path.join(D, 'witnesses_F4.txt')) if l[0] != '#'}
bad = 0
def say(ok, t):
    global bad; bad += not ok; print('ok  ' if ok else 'FAIL', t)
# OEIS A401472 = g(n), A400464 = F_2(n) (both S. Manyama), and F_3(n), n <= 97, by jartox11 (submission fq6are). Copied on 24 December 2026.
g = [int(x) for x in '0 1 2 3 4 4 5 5 6 6 7 7 8 8 8 9 10 10 11 11 11 11 12 12 13 13 13 13 14 14 15 16 16 16 16 16 17 17 17 17 18 18 19'.split()]
F2 = [int(x) for x in '1 2 3 4 5 5 6 6 7 7 8 9 10 10 10 11 12 12 13 13 13 14 15 15 16 16 16 16 17 17 18 19 19 19 20 20 21 21 21 21 22 23 24 24 24 24 25 25 26 26 26 27 28 28 28 29 29 29 30 30 31 31 31'.split()]
F3 = [int(x) for x in ('1 2 3 4 5 5 6 6 7 7 8 8 9 9 9 10 11 11 12 12 12 12 13 13 14 14 14 14 15 16 17 17 17 17 17 17 18 18 18 19 20 20 21 21 21 21 22 22 23 23 23 23 24 24 '
      '25 25 25 25 26 26 27 27 27 27 27 27 28 29 29 29 30 30 31 31 31 31 31 31 32 32 33 33 34 34 34 34 34 34 35 35 35 35 35 35 36 36 37').split()]
B, C, M, T = (open(f).read() for f in sys.argv[1:5])
b = {int(x): int(y) for x, y in re.findall(r'^(\d+) (\d+)$', B, re.M)}; c = {int(x): int(y) for x, y in re.findall(r'^(\d+) (\d+) :', C, re.M)}
m = {int(x): int(y) for x, y in re.findall(r'^families F4\((\d+)\) = (\d+)$', M, re.M)}; t = {int(x): int(y) for x, y in re.findall(r'^third    F4\((\d+)\) <= (\d+)$', T, re.M)}
for name, v in (('brute.cpp (definition)', b), ('chain.cpp (program 1)', c), ('families.cpp (program 2)', m), ('third.cpp (program 3)', t)):
    say(bool(v) and all(F[n] == x for n, x in v.items()), f'{name}: equal to the table of F_4 at {len(v)} values, n = {min(v, default=0)}..{max(v, default=0)}')
L = [(int(x), int(y)) for x, y in re.findall(r'^third    LARGER SET: F4\((\d+)\) > (\d+)$', T, re.M)]
say(L == [(32, 16), (49, 21)], f'controls: with the bound lowered by 1, third.cpp finds a larger set at (n, bound) = {L}')
ends = [n for n in range(7, 84) if F[n + 1] > F[n]]; top = max(t, default=0)
say(all(n in t for n in ends if n <= top), f'program 3 covers every n in 7..{top} with F_4(n+1) > F_4(n), so F_4(n) for all n <= {top}')
R = {int(x): [int(z) for z in y.split()] for x, y in re.findall(r'^r=(\d+): ([\d ]+)$', B, re.M)}
say(R[2] == F2[:len(R[2])] and R[3] == F3[:len(R[3])], f'brute_r.cpp: r = 2, n <= {len(R[2])} equal to A400464; r = 3, n <= {len(R[3])} equal to fq6are')
ok = tot = 0
for r in R:
    for n in range(9, len(R[r]) + 1):
        if 4 <= r <= F[n] - 3: tot += 1; ok += R[r][n - 1] == F[n]
say(ok == tot > 0, f'F_r(n) = F_4(n) for 4 <= r <= F_4(n) - 3 in {ok} of {tot} cases by brute_r.cpp (r <= {max(R)}, 9 <= n <= {max(map(len, R.values()))})')
N = min(map(len, R.values())); S = {r: [n if r == 1 else R[r][n - 1] for n in range(1, N + 1)] for r in [1] + list(R)}; ok = tot = 0
for n in range(2, N + 1):
    for k in range(2, n + 1):
        for r in range(1, k):
            if r in S and k - r in S: tot += 1; ok += (S[r][n - 1] >= k) == (S[k - r][n - 1] >= k)
say(ok == tot > 0, f'duality, F_r(n) >= m <=> F_(m-r)(n) >= m, in {ok} of {tot} cases with n <= {N}')
say(all(F[n] == g[n - 1] + 1 for n in range(1, 44)), 'F_4(n) = A401472(n) + 1 for n = 1..43 (all its terms)')
def runs(L):
    o = []
    for x in L:
        if o and o[-1][1] == x - 1: o[-1][1] = x
        else: o.append([x, x])
    return ', '.join(f'{a}-{z}' if a < z else str(a) for a, z in o)
say(all(F2[n - 1] >= F[n] and F3[n - 1] >= F[n] for n in range(9, 64)), f'9 <= n <= 63: F_3(n) = F_4(n) exactly for n = {runs([n for n in range(9, 64) if F3[n-1] == F[n]])}; F_2(n) = F_4(n) exactly for n = {runs([n for n in range(9, 64) if F2[n-1] == F[n]])}')
x = re.search(r'third_g  N=64: (\d+) .* 26 elements .* in (\d+)$', T, re.M); say(bool(x) and int(x[1]) > 0 and x[2] == '0', f'third_g.cpp: none of the {x[1] if x else "?"} normalized sets for F_4(64) = 26 has distinct subset products, so g(64) <= 24')
pp = lambda n: sum(1 for q in range(2, n + 1) if len([p for p in range(2, q + 1) if q % p == 0 and all(p % d for d in range(2, p))]) == 1)
say(all(F[n] == pp(n) - 1 for n in range(32, 84)), 'observation: F_4(n) = (number of prime powers p^k <= n, k >= 1) - 1 for 32 <= n <= 83')
print('tables: all equal' if not bad else 'tables: FAIL'); sys.exit(bool(bad))
