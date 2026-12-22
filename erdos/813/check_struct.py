import itertools, sys

def prop(n, E):
    adj = [set() for _ in range(n)]
    for a,b in E: adj[a].add(b); adj[b].add(a)
    for S in itertools.combinations(range(n),4):
        if all((min(a,b),max(a,b)) in E for a,b in itertools.combinations(S,2)): return False,'K4'
    for S in itertools.combinations(range(n),7):
        ok = False
        for T in itertools.combinations(S,3):
            if all((min(a,b),max(a,b)) in E for a,b in itertools.combinations(T,2)): ok=True; break
        if not ok: return False,('7set',S)
    return True,None

def cayley(elems, inv, S):
    # elems: list of group elements, op as function; S subset of indices, inverse-closed
    E=set()
    for i in range(len(elems)):
        for j in S:
            k = elems.index(op(elems[i], elems[j]))
            if i!=k: E.add((min(i,k),max(i,k)))
    return E

n=18
cands=[]
# circulant Z_18
for mask in range(1<<9):
    S=[d for d in range(1,10) if mask>>(d-1)&1]
    E=set()
    for a in range(18):
        for d in S:
            b=(a+d)%18
            E.add((min(a,b),max(a,b)))
    cands.append(('C18'+str(S),E))

# Z3 x Z6
G=[(a,b) for a in range(3) for b in range(6)]
def op3(x,y): return ((x[0]+y[0])%3,(x[1]+y[1])%6)
nonid=[g for g in G if g!=(0,0)]
pairs=[]; seen=set()
for g in nonid:
    if g in seen: continue
    ig=((-g[0])%3,(-g[1])%6)
    if ig==g: pairs.append([g])
    else: pairs.append([g,ig])
    seen.add(g); seen.add(ig)
print('Z3xZ6 pairs',len(pairs))
for mask in range(1<<len(pairs)):
    S=[g for i,p in enumerate(pairs) if mask>>i&1 for g in p]
    E=set()
    for i in range(18):
        for g in S:
            k=G.index(op3(G[i],g))
            if i!=k: E.add((min(i,k),max(i,k)))
    cands.append(('Z3xZ6'+str(mask),E))

# Z2 x Z9
G2=[(a,b) for a in range(2) for b in range(9)]
def op2(x,y): return ((x[0]+y[0])%2,(x[1]+y[1])%9)
nonid2=[g for g in G2 if g!=(0,0)]
pairs2=[]; seen=set()
for g in nonid2:
    if g in seen: continue
    ig=((-g[0])%2,(-g[1])%9)
    if ig==g: pairs2.append([g])
    else: pairs2.append([g,ig])
    seen.add(g); seen.add(ig)
print('Z2xZ9 pairs',len(pairs2))
for mask in range(1<<len(pairs2)):
    S=[g for i,p in enumerate(pairs2) if mask>>i&1 for g in p]
    E=set()
    for i in range(18):
        for g in S:
            k=G2.index(op2(G2[i],g))
            if i!=k: E.add((min(i,k),max(i,k)))
    cands.append(('Z2xZ9_'+str(mask),E))

# D9: r^i s^j, r^9=s^2=1, s r s = r^-1
D=[(i,j) for i in range(9) for j in range(2)]
def opD(x,y):
    i,j=x; k,l=y
    if l==0: return ((i+k)%9,j)
    return ((i-k)%9,(j+l)%2)
nonidD=[g for g in D if g!=(0,0)]
pairsD=[]; seen=set()
for g in nonidD:
    if g in seen: continue
    ig=( (-g[0])%9, g[1] )
    if ig==g: pairsD.append([g])
    else: pairsD.append([g,ig])
    seen.add(g); seen.add(ig)
print('D9 pairs',len(pairsD))
for mask in range(1<<len(pairsD)):
    S=[g for i,p in enumerate(pairsD) if mask>>i&1 for g in p]
    E=set()
    for i in range(18):
        for g in S:
            k=D.index(opD(D[i],g))
            if i!=k: E.add((min(i,k),max(i,k)))
    cands.append(('D9_'+str(mask),E))

found=0
for name,E in cands:
    ok,why=prop(18,E)
    if ok:
        print('WITNESS',name,sorted(E)); found+=1
print('total candidates',len(cands),'witnesses',found)
