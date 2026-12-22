import sys
from verify_h18 import build, stats
args = sys.argv[1:]
for i in range(0, len(args), 2):
    n = int(args[i]); path = args[i+1]
    line = open(path).read().strip()
    e = line.split(':', 1)[1].split()
    a = build(e, n)
    print(path, 'n=', n, stats(a, n))
