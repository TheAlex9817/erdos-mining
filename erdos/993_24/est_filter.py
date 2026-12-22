from math import comb
M = 24
N = M
f = []
prev = [0]*(N+1); prev[1] = 1
f.append(prev)
for h in range(1, N):
    c = [0]*(N+1); c[0] = 1
    for n in range(1, N+1):
        if prev[n] == 0: continue
        nc = [0]*(N+1)
        for i in range(N+1):
            if not c[i]: continue
            j = 0
            while i + j*n <= N:
                mult = comb(prev[n]+j-1, j) if j else 1
                nc[i+j*n] += c[i]*mult
                j += 1
        c = nc
    cur = [0]*(N+1)
    for s in range(1, N+1): cur[s] = c[s-1]
    f.append(cur)
    prev = cur
tot = 0
for s in range(1, M):
    H = M-1-s
    if H < 0:
        c = 0
    else:
        c = f[min(H, s-1, len(f)-1)][s]
    tot += c
    print("size %2d  keep %12d  (all %12d)" % (s, c, f[s-1][s] if s-1 < len(f) else 0))
print("filtered pool trees:", tot)
