import sys
from verify_h18 import build, stats
n = int(sys.argv[1])
for path in sys.argv[2:]:
    for line in open(path):
        line = line.strip()
        if line.startswith('SOL'):
            e = line.split(':', 1)[1].split()
            a = build(e, n)
            s = stats(a, n)
            verdict = 'VALID-K5-FREE' if (s['bad7'] == 0 and not s['K5']) else ('P_OK-BUT-HAS-K5' if s['bad7'] == 0 else 'INVALID-P')
            print(path, 'n=', n, s, verdict)
