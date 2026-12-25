import re, os, json, http.client, time, sys
base='https://math.mit.edu/~primegaps/tuples/'
s=open('/tmp/opencode/855/tuples_dir.html',encoding='utf-8',errors='replace').read()
rows=re.findall(r'<a href="([^"]+)"[^>]*>([^<]+)</a>\s*</td><td[^>]*>([^<]*)</td><td[^>]*>([^<]*)</td>',s)
best={}
for href,name,date,size in rows:
    m=re.match(r'admissible_(\d+)_(\d+)\.txt$',name)
    if m and 343<=int(m.group(1))<=1246:
        k=int(m.group(1)); d=int(m.group(2))
        if k not in best or d<best[k][0]: best[k]=(d,name)
os.makedirs('/tmp/opencode/855/tuples',exist_ok=True)
missing=[]
t0=time.time()
conn=None
for k in range(343,1247):
    d,name=best[k]
    path='/tmp/opencode/855/tuples/'+name
    if os.path.exists(path) and os.path.getsize(path)>0:
        continue
    data=None
    for attempt in range(5):
        try:
            if conn is None:
                conn=http.client.HTTPSConnection('math.mit.edu',timeout=20)
            conn.request('GET','/~primegaps/tuples/'+name)
            resp=conn.getresponse()
            body=resp.read()
            if resp.status==200:
                data=body; break
            else:
                conn.close(); conn=None
        except Exception as e:
            try: conn.close()
            except: pass
            conn=None
        time.sleep(0.5)
    if data is None:
        missing.append(k); print('MISSING',k,name,flush=True); continue
    open(path,'wb').write(data)
    if k%100==0 or k<350:
        print('downloaded',k,name,len(data),'elapsed',round(time.time()-t0,1),flush=True)
print('DONE missing',len(missing),'time',round(time.time()-t0,1),flush=True)
json.dump({str(k):list(best[k]) for k in best}, open('/tmp/opencode/855/best_index.json','w'))
