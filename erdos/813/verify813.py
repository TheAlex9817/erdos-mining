import itertools, sys

def check(n, E, k):
    E = set(E)
    for S in itertools.combinations(range(n),4):
        if all((min(a,b),max(a,b)) in E for a,b in itertools.combinations(S,2)): return ('K4',S)
    for S in itertools.combinations(range(n),k):
        ok = False
        for T in itertools.combinations(S,3):
            if all((min(a,b),max(a,b)) in E for a,b in itertools.combinations(T,2)): ok=True; break
        if not ok: return ('k-set',S)
    return None

def brute(n,k):
    pairs = list(itertools.combinations(range(n),2))
    cnt = 0
    for mask in range(1<<len(pairs)):
        E = [pairs[i] for i in range(len(pairs)) if mask>>i&1]
        if check(n,E,k) is None: cnt += 1
    return cnt

# verify a solution line
def parse(line,n):
    body = line.split(':',1)[1].strip()
    if not body: return []
    return [tuple(map(int,e.split('-'))) for e in body.split()]

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'brute':
        n,k = int(sys.argv[2]), int(sys.argv[3])
        print('brute', n, k, brute(n,k))
    elif cmd == 'lines':
        n,k = int(sys.argv[2]), int(sys.argv[3])
        bad = 0; tot = 0
        for line in sys.stdin:
            if not line.startswith('SOL'): continue
            E = parse(line,n); tot += 1
            r = check(n,E,k)
            if r: bad += 1; print('BAD', r, line.strip())
        print('checked', tot, 'bad', bad)
