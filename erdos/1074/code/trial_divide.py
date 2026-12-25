import sys
k=int(sys.argv[1])
# compute k!+1 mod small primes via incremental? We'll compute n=k!+1 as int (big) once.
import math
n=math.factorial(k)+1
# trial divide by primes up to bound
bound=int(sys.argv[2]) if len(sys.argv)>2 else 100000
# simple sieve
sieve=bytearray([1])*(bound+1)
# generate primes
primes=[]
iscomp=bytearray(bound+1)
for i in range(2,bound+1):
    if not iscomp[i]:
        primes.append(i)
        for j in range(i*i,bound+1,i):
            iscomp[j]=1
factors=[]
m=n
for p in primes:
    if p*p>m:
        break
    if m%p==0:
        # divide
        while m%p==0:
            m//=p
        factors.append(p)
        print("FOUND factor", p, "p%k=", p%k, flush=True)
        if p%k!=1:
            print("EHS witness candidate:", p, flush=True)
print("remaining cofactor bits:", m.bit_length(), flush=True)
print("factors found:", factors, flush=True)
