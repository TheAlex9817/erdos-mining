"""Control for the k=6 search machinery: exact maximum number of pairwise
disjoint copies of W_12 (reuses the complete copy list of 02_w12_all.py).
Shows the search engine CAN extend a family while extensions exist."""
import sys
sys.path.insert(0, 'src')
from common import Family
fam = Family(12, 6)
B = len(fam.masks)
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

best = [0, None]
def dfs(alive, chosen):
    if len(chosen) > best[0]:
        best[0] = len(chosen); best[1] = list(chosen)
    x = alive
    while x:
        low = x & -x
        c = low.bit_length() - 1
        x ^= low
        dfs(alive & ~conflict[c], chosen + [c])
# symmetry: WLOG the family contains copy 0
dfs(ALL & ~conflict[0], [0])
print("maximum pairwise disjoint copies of W_12:", best[0], "example:", best[1])
