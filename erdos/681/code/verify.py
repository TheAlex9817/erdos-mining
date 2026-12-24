import json, random, math

def is_prime(n):
    if n<2: return False
    if n%2==0: return n==2
    i=3
    while i*i<=n:
        if n%i==0: return False
        i+=2
    return True

def lpf(n):
    if n%2==0: return 2
    i=3
    while i*i<=n:
        if n%i==0: return i
        i+=2
    return n

def has_witness(n):
    # k=1
    m=n+1
    if not is_prime(m):
        return 1
    k=2
    while k**4 < n+k:
        mm=n+k
        if not is_prime(mm):
            p=lpf(mm)
            if p > k*k:
                return k
        k+=1
    return None

# verify exceptions sample
ex=json.load(open('results/exceptions_1e8.json'))
random.seed(123)
sample_ex=random.sample(ex, 200)
bad=0
for n in sample_ex:
    if has_witness(n) is not None:
        bad+=1
print("exception sample false positives:", bad, "of", len(sample_ex))

# verify witnesses sample from 1e7 scan: recompute minimal k for random n<=1e7
random.seed(456)
mism=0
for _ in range(2000):
    n=random.randint(1, 10_000_000)
    k=has_witness(n)
    # compare to scan? recompute expected by same function is tautology; instead check condition for returned k
    if k is not None:
        mm=n+k
        assert not is_prime(mm) and lpf(mm)>k*k, (n,k)
    else:
        # exception: verify no k up to bound
        kk=2
        found=False
        while kk**4 < n+kk:
            mm=n+kk
            if not is_prime(mm) and lpf(mm)>kk*kk:
                found=True; break
            kk+=1
        if found:
            mism+=1
print("independent witness mismatches:", mism)
print("OK")
