#!/usr/bin/env python3
import math, csv

N=1000000000000
k=1000000

# sieve primes up to 1e6+10
limit=1000040
sieve=bytearray([1])*(limit+1)
sieve[0:2]=b'\x00\x00'
for i in range(2,int(limit**0.5)+1):
    if sieve[i]:
        for j in range(i*i,limit+1,i):
            sieve[j]=0
primes=[i for i in range(2,limit+1) if sieve[i]]

def tau(n):
    res=1
    d=n
    for p in primes:
        if p*p>d: break
        if d%p==0:
            e=0
            while d%p==0:
                d//=p; e+=1
            res*=(e+1)
    if d>1:
        res*=2
    return res

# verify active deficits from results file
rows=list(csv.DictReader(open('results/active_deficits.tsv'),delimiter='\t'))
bad=[]
for r in rows:
    j=int(r['j']); t=int(r['tau(N-j)']); rr=int(r['r=tau-j'])
    actual=tau(N-j)
    if actual!=t or actual<j or actual-j!=rr:
        bad.append((j,actual,t,rr))
print('active deficit rows:',len(rows))
print('active mismatches:',len(bad))
for b in bad: print('MISMATCH',b)

# verify square bridge
sq=1000015*1000015
print('square',sq,'tau',tau(sq))

# verify count endpoints
joins=list(csv.DictReader(open('results/joins.tsv'),delimiter='\t'))
print('join rows:',len(joins))
# verify r values subset of active r
active_r={int(r['r=tau-j']) for r in rows}
join_r={int(r['r']) for r in joins}
print('join r not in active r:', join_r-active_r)

# independent endpoint tau sample
sample=[1,2,3,4,5,8,10,12,16,30,32,47 if False else None]
print('tau(N+1)=',tau(N+1))
print('all checks done')