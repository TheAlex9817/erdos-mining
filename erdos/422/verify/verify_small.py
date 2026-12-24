#!/usr/bin/env python3
import os
os.makedirs("/tmp/opencode/422", exist_ok=True)
import subprocess, os
# Independent Python reference for first N terms, compare to C++ dump
N=2000
Q=[0]*(N+1)
Q[1]=Q[2]=1
for n in range(3,N+1):
    Q[n]=Q[n-Q[n-1]]+Q[n-Q[n-2]]
# write
with open('/tmp/opencode/422/pyref.txt','w') as f:
    for n in range(1,N+1):
        f.write(f"{n} {Q[n]}\n")
print("done")
