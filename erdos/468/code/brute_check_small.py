import sys
T=int(sys.argv[1]); W=int(sys.argv[2]); path=sys.argv[3]
N=T+W
# spf sieve
spf=list(range(N+1))
i=2
while i*i<=N:
    if spf[i]==i:
        for j in range(i*i,N+1,i):
            if spf[j]==j: spf[j]=i
    i+=1
maxs=20*N+100
seen=bytearray(maxs+1)
vals=bytearray(W)
for n in range(2,N+1):
    # factor
    x=n; divs=[1]
    while x>1:
        p=spf[x]; e=0; pe=1
        while x%p==0: x//=p; e+=1
        old=divs[:]
        for k in range(1,e+1):
            pe*=p
            divs += [d*pe for d in old]
    divs.sort()
    s=0; deb=0
    for d in divs[1:]:
        s+=d
        if not seen[s]:
            seen[s]=1; deb+=1
    if n>T:
        if deb>255: raise SystemExit("overflow")
        vals[n-T-1]=deb
ref=open(path,'rb').read()
print("brute interval sum",sum(vals),"zeros",vals.count(0),"max",max(vals))
if ref==bytes(vals):
    print("MATCH a_values.bin byte-for-byte")
else:
    diff=[i for i in range(W) if ref[i]!=vals[i]]
    print("MISMATCH count",len(diff),"first",[(T+1+i, ref[i], vals[i]) for i in diff[:10]])
    raise SystemExit(1)
