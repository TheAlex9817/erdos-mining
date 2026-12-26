#!/usr/bin/env python3
import array, subprocess, os, sys, json

BASE=os.path.dirname(os.path.abspath(__file__))
BIN=os.path.join(BASE,'results','g_1e7.bin')
N=10000000
M=60000000

def fail(msg):
    print("FAIL:",msg); sys.exit(1)

# 1. binary size
sz=os.path.getsize(BIN)
if sz!=(N+1)*2: fail(f"binary size {sz} != {(N+1)*2}")
data=open(BIN,'rb').read()
g=array.array('H'); g.frombytes(data)
if len(g)!=N+1: fail("array length")

# 2. OEIS prefix 1..10000
oeis_path=os.path.join(BASE,'logs','sources','oeis_A014197_bfile_2026-12-26.txt')
if not os.path.exists(oeis_path):
    oeis_path='/tmp/opencode/821/oeis_A014197_bfile.txt'
mism=0
with open(oeis_path) as f:
    for line in f:
        line=line.strip()
        if not line: continue
        n,v=line.split()
        n=int(n); v=int(v)
        if 1<=n<=10000:
            if g[n]!=v:
                mism+=1
                if mism<=5: print("OEIS mismatch",n,g[n],v)
if mism: fail(f"OEIS mismatches {mism}")
print("OEIS prefix 1..10000: OK")

# 3. 1e6 text file matches binary prefix
p1=os.path.join(BASE,'results','g_1e6.txt')
bad=0
with open(p1) as f:
    for i,line in enumerate(f, start=1):
        if i>1000000: break
        n,v=line.split()
        if int(n)!=i or int(v)!=g[i]:
            bad+=1
            if bad<=5: print("1e6 mismatch",i,n,v,g[i])
            if bad>10: break
if bad: fail(f"1e6 text mismatches {bad}")
print("1e6 text prefix: OK")

# 4. records file consistency (running maxima)
rec_path=os.path.join(BASE,'results','records_1e7.txt')
recs=[]
with open(rec_path) as f:
    for line in f:
        parts=line.split()
        if len(parts)<2: continue
        recs.append((int(parts[0]),int(parts[1])))
cur=-1
for n,v in recs:
    if not (v>cur): fail(f"record not strictly increasing at {n}")
    if g[n]!=v: fail(f"record value mismatch at {n}: {g[n]} vs {v}")
    cur=v
# efficient scan of running maxima
exp=[]
cur=0
for n in range(0,N+1):
    if g[n]>cur:
        cur=g[n]; exp.append(n)
if [r[0] for r in recs]!=exp:
    fail("records list does not match running maxima")
print(f"records: OK ({len(recs)} records)")

# 5. argmax / summary
argmax=max(range(N+1), key=lambda n:g[n])
maxval=g[argmax]
print("argmax",argmax,maxval)
summary_path=os.path.join(BASE,'results','summary_1e7.json')
if os.path.exists(summary_path):
    s=json.load(open(summary_path))
    if s['argmax_n']!=argmax or s['argmax_value']!=maxval:
        fail("summary argmax mismatch")
print("summary: OK")

# 6. independent verifier (linear sieve)
src=os.path.join(BASE,'code','verify_sieve.c')
binv='/tmp/opencode/821/verify_sieve'
if not os.path.exists(binv) or os.path.getmtime(binv)<os.path.getmtime(src):
    subprocess.run(['gcc','-O2','-o',binv,src],check=True)
r=subprocess.run([binv,'--M',str(M),'--N',str(N),'--gpath',BIN],capture_output=True,text=True)
print(r.stderr.strip())
if r.returncode!=0:
    fail("independent verifier failed")
print("Independent linear-sieve verifier: OK (0 mismatches)")

# 7. negative control
tmp='/tmp/opencode/821/g_tampered.bin'
d=bytearray(data); d[100]^=1
open(tmp,'wb').write(d)
r2=subprocess.run([binv,'--M',str(M),'--N',str(N),'--gpath',tmp],capture_output=True,text=True)
if r2.returncode==0:
    fail("negative control: tampered binary not detected")
print("Negative control (tampered binary detected): OK")
print("ALL CHECKS PASSED")
