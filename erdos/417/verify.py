#!/usr/bin/env python3
import subprocess, os, sys

ROOT="/home/alexis/Documentos/git/General/erdos/417"
BIN=os.path.join(ROOT,"code","compute")

def brute(N,M):
    phi=list(range(M+1))
    for i in range(2,M+1):
        if phi[i]==i:
            for j in range(i,M+1,i):
                phi[j]-=phi[j]//i
    vp=len(set(phi[1:N+1]))
    V=len({phi[m] for m in range(1,M+1) if phi[m]<=N})
    return vp,V

# Known OEIS values
assert brute(10000,30000)[0]==2160
assert brute(10000,30000)[1]==2374
vp,V=brute(100000,300000)
assert (vp,V)==(18412,20254), (vp,V)

# Recompute independent small N with C++ and compare
out=subprocess.check_output([BIN,"100000","300000"],text=True)
lines=[l for l in out.splitlines() if l.startswith("100000,")]
assert lines and lines[0].split(",")[1:3]==["18412","20254"], lines
print("verify: PASS (brute-force + independent C++ agree; OEIS checkpoints match)")
