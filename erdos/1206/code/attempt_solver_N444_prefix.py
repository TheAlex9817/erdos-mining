import sys,json,time,collections,numpy as np,highspy
N=int(sys.argv[1]); tl=float(sys.argv[2]) if len(sys.argv)>2 else 240
M=N
d=collections.defaultdict(list)
for a in range(1,M+1):
    for b in range(a+1,M+1): d[a**3+b**3].append((a,b))
q=[]
for v in d.values():
    for i in range(len(v)):
        for j in range(i): q.append(tuple(sorted(v[i]+v[j])))
q.sort(key=lambda t:t[3]); E=[x for x in q if x[3]<=N]
V=sorted({v for x in E for v in x}); ix={v:i for i,v in enumerate(V)}
h=highspy.Highs(); h.setOptionValue('output_flag',False); h.setOptionValue('threads',2); h.setOptionValue('time_limit',tl); h.setOptionValue('mip_abs_gap',0.99); h.setOptionValue('mip_rel_gap',0.0)
for v in V: h.addVar(0,1)
for i in range(len(V)): h.changeColCost(i,1.0); h.changeColIntegrality(i,highspy.HighsVarType.kInteger)
for e in E:
    c=[ix[v] for v in e]; h.addRow(1,highspy.kHighsInf,len(c),np.array(c),np.ones(len(c)))
# T from baseline + exact values 440..443 (only valid if baseline/exact trusted)
tab=json.load(open('/tmp/opencode/1206/refs/backlands/erdos-1206-exact-to-439-main/table.json'))
T=[0]+tab['tau']+[89,89,89,89]
nrow=0
for k in range(1,9):
    for MM in range(2,min(N//k,len(T)-1,N-1)+1):
        if T[MM]>T[MM-1] and T[MM]>1:
            c=[ix[k*j] for j in range(1,MM+1) if k*j in ix]
            if c:
                h.addRow(T[MM],highspy.kHighsInf,len(c),np.array(c),np.ones(len(c))); nrow+=1
t=time.time(); h.run(); I=h.getInfo(); x=h.getSolution().col_value
D=sorted(v for i,v in enumerate(V) if x[i]>0.5)
u=int(round(I.objective_function_value)); l=int(np.ceil(I.mip_dual_bound-1e-6))
st=h.modelStatusToString(h.getModelStatus())
ok=all(set(D)&set(e) for e in E)
print('N',N,'prefix_rows',nrow,st,'obj',u,'dual',l,'nodes',I.mip_node_count,'|D|',len(D),'hits',ok,'time',round(time.time()-t,2),flush=True)
if ok: json.dump(D,open('/tmp/opencode/1206/work/D%d_prefix.json'%N,'w'))
