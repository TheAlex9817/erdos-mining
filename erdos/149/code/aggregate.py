import glob, sys
name = sys.argv[1]
ng=0; ne=0; hu={}; ho={}; hc={}
files = glob.glob('runs/%s/part*.err' % name)
for f in files:
    for line in open(f):
        if line.startswith('graphs='):
            parts=line.split()
            ng+=int(parts[0].split('=')[1]); ne+=int(parts[1].split('=')[1])
        elif line.startswith('greedy_ub histogram:'):
            for t in line.split(':',1)[1].split():
                k,v=t.split(':'); hu[int(k)]=hu.get(int(k),0)+int(v)
        elif line.startswith('omega histogram:'):
            for t in line.split(':',1)[1].split():
                k,v=t.split(':'); ho[int(k)]=ho.get(int(k),0)+int(v)
        elif line.startswith('exact chi histogram:'):
            for t in line.split(':',1)[1].split():
                k,v=t.split(':'); hc[int(k)]=hc.get(int(k),0)+int(v)
print('parts=%d graphs=%d exact_calls=%d' % (len(files), ng, ne))
print('greedy_ub histogram:', ' '.join('%d:%d'%(k,hu[k]) for k in sorted(hu)))
print('omega histogram:', ' '.join('%d:%d'%(k,ho[k]) for k in sorted(ho)))
print('exact chi histogram:', ' '.join('%d:%d'%(k,hc[k]) for k in sorted(hc)))
print('max exact chi:', max(hc) if hc else None)
print('max omega:', max(ho) if ho else None)
