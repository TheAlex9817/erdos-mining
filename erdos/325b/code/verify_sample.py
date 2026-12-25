import random, sys
k=int(sys.argv[1])
nums=[int(x) for x in open(sys.argv[2])]
# verify every provided sample has a representation
def find_repr(n,k):
    maxc=0
    while (maxc+1)**k <= n: maxc+=1
    pw=[i**k for i in range(maxc+1)]
    for a in range(maxc+1):
        for b in range(a,maxc+1):
            s2=pw[a]+pw[b]
            if s2>n: break
            # c
            rem=n-s2
            # find c>=b with pw[c]==rem
            # binary-ish linear
            for c in range(b,maxc+1):
                val=s2+pw[c]
                if val>n: break
                if val==n:
                    return a,b,c
    return None
# test first 20 and last 20 and 20 random
samples = nums[:20]+nums[-20:]+random.sample(nums,20)
bad=0
for n in samples:
    r=find_repr(n,k)
    if r is None:
        print("FAIL no repr", n); bad+=1
    else:
        a,b,c=r
        if a**k+b**k+c**k != n:
            print("FAIL math", n, r); bad+=1
print(f"checked {len(samples)} samples, bad={bad}")
