import sys
def run(k, X):
    s=set()
    maxc=0
    while (maxc+1)**k <= X:
        maxc+=1
    pw=[i**k for i in range(maxc+1)]
    for a in range(maxc+1):
        for b in range(a, maxc+1):
            s2=pw[a]+pw[b]
            if s2>X: break
            for c in range(b, maxc+1):
                val=s2+pw[c]
                if val>X: break
                s.add(val)
    cnt=sum(1 for v in s if v<=X)
    # checkpoints
    for Xj in [1,10,100,1000,10000,100000,1000000]:
        if Xj<=X:
            print(f"k={k} X={Xj} count={sum(1 for v in s if v<=Xj)}")
    print(f"k={k} X={X} distinct={len(s)}")
if __name__=="__main__":
    k=int(sys.argv[1]); X=int(sys.argv[2])
    run(k,X)
