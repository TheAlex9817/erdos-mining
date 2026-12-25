import time, sys, json
N=int(sys.argv[1]) if len(sys.argv)>1 else 1000000
t=time.time()
phi=list(range(N+1))
for i in range(2,N+1):
    if phi[i]==i:
        for j in range(i,N+1,i):
            phi[j]-=phi[j]//i
print("sieve_done", round(time.time()-t,3), file=sys.stderr)
pos={}
r=1
run=[0]*(N+2)
for l in range(1,N+1):
    if r<l:
        r=l; pos.clear()
    while r<=N and phi[r] not in pos:
        pos[phi[r]]=r; r+=1
    run[l]=r-l
    if phi[l] in pos and pos[phi[l]]==l:
        del pos[phi[l]]
print("scan_done", round(time.time()-t,3), file=sys.stderr)
maxrun=max(run[1:])
out={}
ptr=1
for n in range(1,maxrun+1):
    while ptr<=N and run[ptr]<n:
        ptr+=1
    out[n]=ptr if ptr<=N else None
print(json.dumps(out))
