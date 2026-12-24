#!/usr/bin/env python3
"""Descriptive statistics of an exact h(n)=3 census."""
import sys

res = sys.argv[1]
good = [int(l) for l in open(res + "/good_n.txt")]
N = int([l.split()[1] for l in open(res + "/summary.txt") if l.startswith("N ")][0])
status = bytearray(open(res + "/status.bin", "rb").read())
gs = set(good)
# longest run of consecutive good and consecutive bad n
max_g = cur_g = max_b = cur_b = 0
best_g = best_b = (0, 0)
for n in range(1, N + 1):
    if status[n - 1] == 1:
        cur_g += 1; cur_b = 0
        if cur_g > max_g: max_g = cur_g; best_g = (n - cur_g + 1, n)
    else:
        cur_b += 1; cur_g = 0
        if cur_b > max_b: max_b = cur_b; best_b = (n - cur_b + 1, n)
# maximal gaps between successive good n
gaps = [good[i + 1] - good[i] for i in range(len(good) - 1)]
maxgap = max(gaps)
where = gaps.index(maxgap)
# density in decades
print("N=%d good=%d density=%.6f" % (N, len(good), len(good) / N))
new = [x for x in good if x > 24898]
print("new terms beyond OEIS a(10000)=24898: %d (first=%s, last=%s)" % (len(new), new[0], new[-1]))
for p in (10, 100, 1000, 10000, 20000, 24898, 50000, 100000, 200000, 300000, 400000, 500000):
    if p <= N:
        c = sum(1 for x in good if x <= p)
        print("  density[1..%d] = %d/%d = %.6f" % (p, c, p, c / p))
print("longest consecutive good run: %d at n=%d..%d" % (max_g, best_g[0], best_g[1]))
print("longest consecutive bad run:  %d at n=%d..%d" % (max_b, best_b[0], best_b[1]))
print("largest gap between good n:   %d at %d -> %d" % (maxgap, good[where], good[where + 1]))
mins = [int(l) for l in open(res + "/minimal_bad_divisors.txt")]
print("minimal bad divisors <= N: %d; largest=%d" % (len(mins), mins[-1]))
