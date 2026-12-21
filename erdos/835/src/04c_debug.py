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
def conflict(c):
    r = 0; x = c
    while x:
        low = x & -x
        r |= contain[low.bit_length() - 1]
        x ^= low
    return r
c0 = copies[0]
print("copies[0] block count:", c0.bit_count())
print("contain block 0 count:", contain[0].bit_count())
conf = conflict(c0)
print("conflict(0) has bit 0:", (conf >> 0) & 1)
alive = ALL & ~conf
print("alive after W1:", alive.bit_count())
print("lowest alive index:", (alive & -alive).bit_length() - 1)
