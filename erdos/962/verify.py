#!/usr/bin/env python3
"""Independent verification for the Erdos #962 / OEIS A327909 extension package.

Checks:
  * live-source snapshots and their SHA-256 manifest;
  * OEIS b-file vs backlands420 data (n<=1600 match; n<=2200 plateau starts);
  * anchor X0 = A(2200) = 1575356265925, X0-1 is 2200-smooth and the run at X0;
  * our claimed extension file results/a327909_extension.txt:
      - contiguous values, nondecreasing, plateau structure;
      - exact trial-division certificates that each claimed run exists
        (every x in [s, s+n-1] has a prime factor > n);
      - boundary s-1 is n-smooth for each plateau start;
  * independent gap scans (logs/independent_gap_verify.log) for each plateau
    start above X0, with a different smoothness algorithm (double logs);
  * unit validation of the independent gap verifier on a known small plateau;
  * file-size and package hygiene checks.
"""
import os, re, sys, json, hashlib, subprocess

ROOT = os.path.dirname(os.path.abspath(__file__))
def P(*parts): return os.path.join(ROOT, *parts)
def die(msg): print("FAIL:", msg); sys.exit(1)
def check(cond,msg):
    if not cond: die(msg)
    print("check:", msg)

# ---------- primes and factor helpers ----------
def sieve(n):
    isp=bytearray(b'\x01')*(n+1)
    if n>=0: isp[0]=0
    if n>=1: isp[1]=0
    for i in range(2,int(n**0.5)+1):
        if isp[i]:
            isp[i*i:n+1:i]=b'\x00'*(((n-i*i)//i)+1)
    return [i for i in range(2,n+1) if isp[i]]

PRIMES = sieve(4000)

def residual_after(x, t):
    y=x
    for p in PRIMES:
        if p>t: break
        while y%p==0: y//=p
    return y

def is_smooth(x,t):
    return residual_after(x,t)==1

def has_prime_gt(x,t):
    return residual_after(x,t)>1

def gpf_capped(x,t):
    """Return largest prime factor if <=t, else t+1 (meaning >t)."""
    y=x; g=1
    for p in PRIMES:
        if p>t: break
        if y%p==0:
            g=p
            while y%p==0: y//=p
    if y>1: return t+1
    return g

# ---------- source manifests ----------
def check_sources():
    fm=[]
    for line in open(P('logs','fetch_manifest.txt')):
        line=line.strip()
        if not line: continue
        h, name = line.split(None,1)
        fm.append((h,name))
    check(len(fm)>=9, f"fetch manifest has {len(fm)} files")
    for h,name in fm:
        path=P('logs','fetch',name)
        check(os.path.isfile(path), f"snapshot exists: {name}")
        got=hashlib.sha256(open(path,'rb').read()).hexdigest()
        check(got==h, f"snapshot sha256 matches: {name}")
    # mathmining evidence
    s=open(P('logs','fetch','mathmining.html'),encoding='utf-8').read()
    m=re.search(r'const RAW=`(.*?)`',s,re.S); check(m is not None, "mathmining RAW found")
    rows=m.group(1).strip().splitlines()
    check(len(rows)>1500, f"mathmining RAW rows parsed: {len(rows)}")
    r962=[r for r in rows if len(r.split('|'))>2 and r.split('|')[1]=='962']
    check(any(r.startswith('zh7pfa|962|') and 'backlands420' in r and 'PARTIAL' in r for r in r962),
          "mathmining RAW lists backlands420 PARTIAL on 962 (zh7pfa)")
    check(not any('thealex9817' in r for r in r962), "no thealex9817 row on 962 before this package")
    m2=re.search(r'const NOORIG=(\{.*?\});',s,re.S); check(m2 is not None, "mathmining NOORIG found")
    no=json.loads(m2.group(1))
    check('zh7pfa' not in no, "zh7pfa is not in NOORIG")
    check(re.search(r'"962":\["open","number theory"\]',s) is not None, "embedded status 962 open")
    # OEIS / backlands data
    bf={}
    for line in open(P('logs','fetch','b327909.txt')):
        p=line.split()
        if len(p)==2: bf[int(p[0])]=int(p[1])
    check(len(bf)==1600 and bf[1600]==344421234376, "OEIS b-file has 1600 terms, a(1600)=344421234376")
    bd={}
    for line in open(P('logs','fetch','backlands_a327909_1_2200.txt')):
        p=line.split()
        if len(p)==2: bd[int(p[0])]=int(p[1])
    check(len(bd)==2200, "backlands data has 2200 terms")
    check(all(bd[i]==bf[i] for i in bf), "backlands data matches OEIS b-file on 1..1600")
    check(all(bd[i]<=bd[i+1] for i in range(1,2200)), "backlands A(n) nondecreasing")
    def plateaus(vals, lo, hi):
        out=[]; prev=None
        for n in range(lo,hi+1):
            v=vals[n]
            if v!=prev:
                out.append((n,v)); prev=v
        return out
    pl=plateaus(bd,1601,2200)
    exp=[(1601,418346872165),(1613,445969722294),(1637,453273051862),
         (1709,652614218763),(1747,712311265810),(1859,783274569646),
         (1885,949555592339),(1946,1102542152500),(1997,1550254764943),
         (2003,1575356265925)]
    check(pl==exp, "backlands plateau starts for 1601..2200 match its README")
    return bf, bd

X0=1575356265925

def check_anchor(bd):
    check(bd[2200]==X0, "anchor X0 = A(2200) = 1575356265925")
    check(is_smooth(X0-1,2200), "X0-1 is 2200-smooth")
    check(has_prime_gt(X0,2200), "X0 has a prime factor > 2200")
    # exact run length at X0 for threshold 2200
    L=0
    while has_prime_gt(X0+L,2200):
        L+=1
        if L>3000: break
    check(L==2203, f"run at X0 under threshold 2200 has length exactly 2203 (got {L})")
    for k in (2201,2202,2203):
        ok=True
        for i in range(k):
            if not has_prime_gt(X0+i,k):
                ok=False; break
        check(ok, f"certificate: run at X0 length {k} all gpf>{k}")

def check_extension():
    fn=P('results','a327909_extension.txt')
    check(os.path.isfile(fn), "results/a327909_extension.txt exists")
    pairs=[]
    for line in open(fn):
        line=line.strip()
        if not line or line.startswith('#'): continue
        a,b=line.split()
        pairs.append((int(a),int(b)))
    check(len(pairs)>0, "extension file nonempty")
    ns=[n for n,_ in pairs]
    check(ns==list(range(ns[0],ns[-1]+1)), "extension n values are contiguous")
    check(ns[0]==2201, "extension starts at n=2201")
    # must include 2201..2203 = X0
    vals={n:v for n,v in pairs}
    for n in (2201,2202,2203):
        check(n in vals and vals[n]==X0, f"A({n})=X0")
    check(all(vals[n]<=vals[n+1] for n in range(ns[0],ns[-1])), "extension A(n) nondecreasing")
    check(all(vals[n]>=X0 for n in ns), "all extension A(n)>=X0")
    # plateaus
    pl=[]; prev=None
    for n in ns:
        if vals[n]!=prev:
            pl.append([n,vals[n]]); prev=vals[n]
    # determine nhi for each plateau
    ranges=[]
    for idx,(nlo,s) in enumerate(pl):
        nhi = (pl[idx+1][0]-1) if idx+1<len(pl) else ns[-1]
        ranges.append((nlo,nhi,s))
    # certificate for each plateau
    print(f"extension n range {ns[0]}..{ns[-1]}, {len(ranges)} plateau(s): {ranges}")
    for nlo,nhi,s in ranges:
        # boundary smoothness
        check(is_smooth(s-1,nlo), f"plateau {nlo}..{nhi} s={s}: s-1 is {nlo}-smooth")
        # run certificate: compute capped gpf for numbers s..s+nhi-1
        prefmin=10**9
        ok_all=True
        for i in range(nhi):
            x=s+i
            g=gpf_capped(x,nhi)
            if g<prefmin: prefmin=g
            n=i+1
            if nlo<=n<=nhi and not (prefmin>n):
                ok_all=False; break
        check(ok_all, f"run certificate plateau {nlo}..{nhi} at s={s}: every claimed n has prefix min gpf>n")
    # independent gap scan log
    logfn=P('logs','independent_gap_verify.log')
    check(os.path.isfile(logfn), "logs/independent_gap_verify.log exists")
    text=open(logfn).read()
    ok_lines=[]
    for m in re.finditer(r'^OK L=(\d+) R=(\d+) K=(\d+) barriers=(\d+) maxgap=(\d+) last=(\d+)', text, re.M):
        ok_lines.append(tuple(int(g) for g in m.groups()))
    # also unit validation line does not need match plateau; identify by K=260
    for idx,(nlo,nhi,s) in enumerate(ranges):
        if s==X0 and nlo<=2203:
            # 2201..2203 minimality follows from A(2200)=X0 and monotonicity in k
            continue
        prev_start = X0 if idx==0 else ranges[idx-1][2]
        # note: if first plateau is at X0 range 2201..2203, then next plateau idx>0 prev_start is ranges[idx-1][2]=X0
        matches=[t for t in ok_lines if t[0]==prev_start and t[1]==s and t[2]==nlo]
        check(len(matches)>=1, f"independent gap OK line for plateau nlo={nlo} interval [{prev_start},{s})")
        L,R,K,bar,maxgap,last=matches[0]
        check(maxgap<K, f"independent gap maxgap {maxgap} < K={K}")
        check(last==R-1, f"independent gap last barrier {last}=R-1")
    return pairs, ranges

def check_unit_gapverify():
    """Re-run independent gap verifier on a tiny known plateau (validates binary/logic)."""
    binp=os.path.join('/tmp/opencode/962','verify_independent')
    if not os.path.exists(binp):
        # compile into scratch if missing
        os.makedirs('/tmp/opencode/962',exist_ok=True)
        r=subprocess.run(['g++','-O3','-march=native','-std=c++17','-o',binp,P('code','verify_independent.cpp')],
                         capture_output=True,text=True)
        check(r.returncode==0, "compile verify_independent.cpp")
    r=subprocess.run(['nice','-n','10',binp,'24525225','31183251','260'],
                     capture_output=True,text=True)
    check(r.returncode==0 and r.stdout.startswith('OK '), "independent gap verifier unit validation (known plateau A(260)=31183251)")
    print(r.stdout.strip())

def check_hygiene():
    total=0; largest=(0,'')
    for dp,dn,fn in os.walk(ROOT):
        for f in fn:
            p=os.path.join(dp,f)
            sz=os.path.getsize(p); total+=sz
            if sz>largest[0]: largest=(sz,p)
    check(largest[0] < 100*1024*1024, f"largest file {largest[0]} bytes <100MB: {largest[1]}")
    print(f"total package files bytes={total}, largest={largest[0]} ({os.path.relpath(largest[1],ROOT)})")
    # manifest check if present and requested via env
    if os.environ.get('CHECK_MANIFEST')=='1':
        r=subprocess.run(['sha256sum','-c','manifest.sha256'],cwd=ROOT,capture_output=True,text=True)
        check(r.returncode==0, "sha256sum -c manifest.sha256")

def main():
    bf,bd=check_sources()
    check_anchor(bd)
    pairs,ranges=check_extension()
    check_unit_gapverify()
    check_hygiene()
    print("VERIFY: OK")
    print(f"extension: n={pairs[0][0]}..{pairs[-1][0]}, {len(ranges)} plateau(s)")
    for nlo,nhi,s in ranges:
        print(f"  A({nlo}..{nhi}) = {s}")

if __name__=='__main__':
    main()
