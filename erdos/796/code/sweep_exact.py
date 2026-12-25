import subprocess, json, sys, time, os
lo=int(sys.argv[1]); hi=int(sys.argv[2]); tl=float(sys.argv[3]); out=sys.argv[4]
res={}
if os.path.exists(out): res=json.load(open(out))
for n in range(lo,hi+1):
    if str(n) in res: continue
    t0=time.time()
    try:
        p=subprocess.run(['python3.14','-u','/tmp/opencode/796/exact_orig_one.py',str(n)],
            capture_output=True,text=True,timeout=tl,
            env={**os.environ,'PYTHONPATH':'/tmp/opencode/796/pylib:/tmp/opencode/796'})
        if p.returncode==0 and p.stdout.strip():
            r=json.loads(p.stdout.strip().splitlines()[-1])
            res[str(n)]=r; print(n,'OK a=',r['a'],'time',r['time'],flush=True)
        else:
            print(n,'ERR',p.stderr[-100:],flush=True); break
    except subprocess.TimeoutExpired:
        print(n,'TIMEOUT',flush=True); break
    json.dump(res,open(out,'w'),indent=0)
print('DONE',flush=True)
