#!/bin/bash
export PATH=$HOME/.elan/toolchains/leanprover--lean4---v4.34.1/bin:$PATH
cd /home/alexis/erdos184-verify/replay
start=$(date -u +%FT%TZ)
nice -n 19 lake env leanchecker --fresh OAI.Combinatorics.CycleDecomposition.Main > /home/alexis/erdos184-verify/leanchecker-main.log 2>&1
rc=$?
end=$(date -u +%FT%TZ)
echo "start=$start end=$end rc=$rc" > /home/alexis/erdos184-verify/leanchecker-main-result.txt
