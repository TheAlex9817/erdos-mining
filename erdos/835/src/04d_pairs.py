import sys, collections
sys.path.insert(0, 'src')
from common import Family
fam = Family(12, 6)
B = len(fam.masks)
FULL = (1 << B) - 1
copies = []
for line in open('out/w12_copies.txt'):
    m = 0
    for s in line.strip().split(','):
        m |= 1 << fam.rank[int(s)]
    copies.append(m)
D = len(copies)
contain = [0] * B
for i, c in enumerate(copies):
    x = c
    while x:
        low = x & -x
        contain[low.bit_length() - 1] |= 1 << i
        x ^= low
ALL = (1 << D) - 1
conflict = []
for c in copies:
    r = 0; x = c
    while x:
        low = x & -x
        r |= contain[low.bit_length() - 1]
        x ^= low
    conflict.append(r)

alive1 = ALL & ~conflict[0]
disp = [c for c in range(D) if alive1 >> c & 1]
print("copies disjoint from W_1:", len(disp))
hist_alive2 = collections.Counter()
hist_anchor = collections.Counter()
for c in disp:
    alive2 = alive1 & ~conflict[c]
    remaining = FULL & ~copies[0] & ~copies[c]
    e = (remaining & -remaining).bit_length() - 1
    hist_alive2[alive2.bit_count()] += 1
    hist_anchor[(alive2 & contain[e]).bit_count()] += 1
print("alive-2 sizes histogram:", sorted(hist_alive2.items()))
print("anchor-candidates histogram:", sorted(hist_anchor.items()))
