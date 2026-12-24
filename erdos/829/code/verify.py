import sys
def brute(X):
    from collections import Counter
    K=1
    while (K+1)**3 <= X: K+=1
    c=Counter()
    for a in range(1,K+1):
        for b in range(1,a+1):
            s=a**3+b**3
            if s<=X:
                c[s]+=1
    return c,K
X=int(sys.argv[1]) if len(sys.argv)>1 else 5000
c,K=brute(X)
maxf=max(c.values())
maxns=[n for n,f in c.items() if f==maxf]
print("X",X,"K",K,"distinct",len(c),"max",maxf,"nummax",len(maxns))
print("maxns", sorted(maxns)[:20])
# verify witnesses for a few max
for n in sorted(maxns)[:5]:
    ps=[]
    for a in range(1,K+1):
        for b in range(1,a+1):
            if a**3+b**3==n: ps.append((a,b))
    assert len(ps)==maxf
    for a,b in ps:
        assert a**3+b**3==n
print("witness identities OK")
# compare histogram
from collections import Counter
h=Counter(c.values())
print("hist", dict(sorted(h.items())))
