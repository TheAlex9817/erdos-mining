import sys, time, bisect

def primes_upto(n):
    sieve=bytearray([1])*(n+1)
    sieve[0]=sieve[1]=0
    for i in range(2,int(n**0.5)+1):
        if sieve[i]:
            for j in range(i*i,n+1,i): sieve[j]=0
    return [p for p in range(2,n+1) if sieve[p]]

def crt_combine(r1,m1,r2,m2):
    # returns r mod m1*m2
    # solve r ≡ r1 mod m1, r ≡ r2 mod m2
    # m1,m2 coprime
    # t = (r2-r1)*inv(m1,m2) mod m2
    g,x,_=ext_gcd(m1,m2)
    # x = inv(m1) mod m2
    t=((r2-r1)*x)%m2
    return r1 + m1*t, m1*m2

def ext_gcd(a,b):
    if b==0: return (a,1,0)
    g,x1,y1=ext_gcd(b,a%b)
    return (g, y1, x1 - (a//b)*y1)

def modinv(a,m):
    g,x,_=ext_gcd(a%m,m)
    assert g==1
    return x%m

def compute(Q):
    t0=time.time()
    ps=primes_upto(Q)
    primes=[p for p in ps if p>=7 and p<Q]  # primes in (k,Q) for k=6
    m=len(primes)
    s=m//2
    A=primes[:s]
    B=primes[s:]
    PA=1
    for p in A: PA*=p
    PB=1
    for p in B: PB*=p
    invA=modinv(PA,PB)
    # idempotents E for B: E_j = (PB/p_j)*inv(PB/p_j mod p_j) mod PB? 
    # We need r_B = sum (-i_j)*E_j mod PB where E_j is 1 mod p_j, 0 mod others.
    # E_j = (PB//p_j) * inv(PB//p_j, p_j) mod PB
    EB=[]
    for p in B:
        a=PB//p
        inv=modinv(a%p, p)
        EB.append((a*inv)%PB)
    EA=[]
    for p in A:
        a=PA//p
        inv=modinv(a%p, p)
        EA.append((a*inv)%PA)
    total_B=6**len(B)
    # enumerate B
    print("enumerating B", len(B), total_B, flush=True)
    us=[0]*total_B
    rs=[0]*total_B
    digits=[0]*len(B)
    # initial r: all i=1 => -1 each
    r=0
    for j in range(len(B)):
        r=(r - EB[j])%PB
    # store
    idx=0
    us[0]=(r*invA)%PB
    rs[0]=r
    # iterate
    for n in range(1,total_B):
        # increment mixed radix
        pos=len(B)-1
        while pos>=0 and digits[pos]==5:
            r=(r + 5*EB[pos])%PB
            digits[pos]=0
            pos-=1
        if pos<0:
            break
        r=(r - EB[pos])%PB
        digits[pos]+=1
        us[n]=(r*invA)%PB
        rs[n]=r
    print("B done", time.time()-t0, flush=True)
    # sort us, permute rs
    order=sorted(range(total_B), key=lambda i: us[i])
    us_s=[us[i] for i in order]
    rs_s=[rs[i] for i in order]
    # free
    del us, rs, order
    print("sorted", time.time()-t0, flush=True)
    # enumerate A
    total_A=6**len(A)
    digitsA=[0]*len(A)
    rA=0
    for j in range(len(A)):
        rA=(rA - EA[j])%PA
    best_n=None
    best_rA=None
    best_rB=None
    best_tA=None
    # helper to get bisect successor
    for n in range(total_A):
        uA=(rA*invA)%PB
        i=bisect.bisect_left(us_s, uA)
        if i==len(us_s):
            i=0
        uB=us_s[i]
        rB=rs_s[i]
        t=(uB-uA)%PB
        nn=rA + PA*t
        if nn==0:
            nn=PA*PB
        if best_n is None or nn<best_n:
            best_n=nn
            best_rA=rA
            best_rB=rB
        # increment A
        pos=len(A)-1
        while pos>=0 and digitsA[pos]==5:
            rA=(rA + 5*EA[pos])%PA
            digitsA[pos]=0
            pos-=1
        if pos<0:
            break
        rA=(rA - EA[pos])%PA
        digitsA[pos]+=1
    print("A done", time.time()-t0, flush=True)
    M=best_n
    P=PA*PB
    # q(M,6)
    def q_of(n,k):
        # least prime not dividing product n+1..n+k
        # check primes increasing
        x=n+1
        # generate primes enough
        # q likely <= some bound; check primes up to Q+100
        for p in primes_upto(Q+200):
            divides=False
            for i in range(1,k+1):
                if (n+i)%p==0:
                    divides=True; break
            if not divides:
                return p
        return None
    qM=q_of(M,6)
    qPrev=q_of(M-1,6)
    print("Q",Q,"M",M,"q(M,6)",qM,"q(M-1,6)",qPrev, flush=True)
    print("elapsed", time.time()-t0, flush=True)
    return M,qM,qPrev

if __name__=='__main__':
    Q=int(sys.argv[1])
    compute(Q)
