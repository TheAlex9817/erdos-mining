import sys, itertools
p = int(sys.argv[1]); t_exp = int(sys.argv[2]); fn = sys.argv[3]
seen_sets = set(); count = 0
for line in open(fn):
    if not line.startswith('OK '): continue
    # OK p=17 t=13 A=... ORD=... nodes=...
    head, rest = line.split('ORD=')
    toks = head.split()
    p_ = int(toks[1].split('=')[1]); t_ = int(toks[2].split('=')[1])
    A = [int(x) for x in toks[3].split('=')[1:][0].split()] if False else [int(x) for x in head.split('A=')[1].split()]
    ORD = [int(x) for x in rest.split('nodes=')[0].split()]
    if p_ != p or t_ != t_exp: continue
    assert len(A) == t_ and len(set(A)) == t_ and all(1 <= a < p for a in A)
    assert sorted(A) == sorted(ORD), (A, ORD)
    sums = []; s = 0
    for a in ORD:
        s = (s + a) % p
        sums.append(s)
    assert len(set(sums)) == t_, ('repeat', A, ORD, sums)
    key = tuple(sorted(A))
    assert key not in seen_sets, ('duplicate A', key)
    seen_sets.add(key); count += 1
all_sets = set(itertools.combinations(range(1, p), t_exp))
assert seen_sets == all_sets, ('incomplete', len(seen_sets), len(all_sets), sorted(all_sets - seen_sets)[:5])
print(f'VERIFIED p={p} t={t_exp}: {count} sets, every A has a valid ordering, certificate complete')
