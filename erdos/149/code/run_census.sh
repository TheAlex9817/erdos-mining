#!/bin/bash
# usage: run_census.sh NAME N RES METHOD EXTRA
# geng class is passed via GENGFILE env or default -c -D4
set -u
NAME=$1; N=$2; RES=$3; METHOD=$4; shift 4
mkdir -p runs/$NAME
START=$(date -u +%FT%TZ)
for r in $(seq 0 $((RES-1))); do
  ( geng -q $GENGFILE $N $r/$RES | ./sqcensus --method $METHOD --min-report 16 "$@" > runs/$NAME/part$r.out 2> runs/$NAME/part$r.err ) &
done
wait
echo "start=$START end=$(date -u +%FT%TZ)" > runs/$NAME/runinfo.txt
cat runs/$NAME/part*.err | awk '/graphs=/{g+=$1} END{}' > /dev/null
python3 - <<'PY' > runs/$NAME/summary.txt
import glob, re
ng=0; ne=0; hu={}; ho={}; hc={}
for f in glob.glob('runs/%s/part*.err' % '$NAME'):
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
print('graphs=%d exact_calls=%d' % (ng,ne))
print('greedy_ub histogram:', ' '.join('%d:%d'%(k,hu[k]) for k in sorted(hu)))
print('omega histogram:', ' '.join('%d:%d'%(k,ho[k]) for k in sorted(ho)))
print('exact chi histogram:', ' '.join('%d:%d'%(k,hc[k]) for k in sorted(hc)))
print('max exact chi:', max(hc) if hc else None)
print('max omega:', max(ho) if ho else None)
PY
cat runs/$NAME/summary.txt
