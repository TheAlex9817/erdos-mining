import sys, itertools
p = int(sys.argv[1]); t_exp = int(sys.argv[2]); fn = sys.argv[3]
orbit = int(sys.argv[4]) if len(sys.argv) > 4 else 0
seen = set(); count = 0
for line in open(fn):
    if not line.startswith('OK '): continue
    head, rest = line.split('ORD=')
    toks = head.split()
    p_ = int(toks[1].split('=')[1]); t_ = int(toks[2].split('=')[1])
    if p_ != p or t_ != t_exp: continue
    A = [int(x) for x in head.split('A=')[1].split()]
    ORD = [int(x) for x in rest.split('nodes=')[0].split()]
    assert len(A) == t_ and len(set(A)) == t_ and all(1 <= a < p for a in A)
    assert sorted(A) == sorted(ORD), (A, ORD)
    s = 0; sums = []
    for a in ORD:
        s = (s + a) % p; sums.append(s)
    assert len(set(sums)) == t_, ('repeat', A, ORD)
    key = tuple(sorted(A)); assert key not in seen, ('duplicate', key)
    seen.add(key); count += 1
all_sets = set(itertools.combinations(range(1, p), t_exp))
if orbit:
    def canon(A):
        base = tuple(sorted(A))
        for c in range(2, p):
            cur = tuple(sorted((c * x) % p for x in A))
            if cur < base: base = cur
        return base
    target = {canon(A) for A in all_sets}
    assert seen == target, ('orbit mismatch', len(seen), len(target))
    print(f'VERIFIED ORBITS p={p} t={t_exp}: {count} representantes con ordenacion valida; cubierta completa de {len(target)} orbitas de {len(all_sets)} conjuntos')
else:
    assert seen == all_sets, ('incomplete', len(seen), len(all_sets))
    print(f'VERIFIED p={p} t={t_exp}: {count} conjuntos')
