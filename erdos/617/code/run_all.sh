#!/bin/sh
# Exact reproduction of the certificates in erdos/617.
# Tools (built outside this repository; see README):
#   CaDiCaL    commit 601d873c26b9061c6f35a5a39d59a18ed175010e  (build/cadical)
#   drat-trim  commit 2e3b2dc0ecf938addbd779d42877b6ed69d9a985   (drat-trim)
# Usage: CAD=/path/to/cadical DRAT=/path/to/drat-trim sh code/run_all.sh
set -e
cd "$(dirname "$0")/.."
: "${CAD:?set CAD to the cadical binary}"
: "${DRAT:?set DRAT to the drat-trim binary}"
mkdir -p logs certs

# --- generator/checker cross-validation on 93,634 tiny colourings + planted violation
python3 code/balance.py selftest

# --- explicit extremal constructions at n = r^2 for prime powers q (AG(2,q))
for q in 2 3 4 5; do python3 code/balance.py ag $q certs/ag$q.col; done

# --- r=2: K_5 SAT (control), K_6 UNSAT + DRAT verification
python3 code/balance.py gen-cnf 5 2 certs/k5_r2.cnf
$CAD -q certs/k5_r2.cnf > logs/k5_r2.cadical.log 2>&1 || test $? = 10
python3 code/balance.py read-model 5 2 logs/k5_r2.cadical.log certs/k5_r2.col
python3 code/balance.py gen-cnf 6 2 certs/k6_r2.cnf
$CAD -q --binary=false certs/k6_r2.cnf certs/k6_r2.drat > logs/k6_r2.cadical.log 2>&1 || test $? = 20
$DRAT certs/k6_r2.cnf certs/k6_r2.drat > logs/k6_r2.drat-trim.log 2>&1

# --- r=3: K_9 SAT (control, with the same symmetry-breaking units), K_10 UNSAT
python3 code/balance.py gen-cnf 9 3 certs/k9_r3_sym.cnf --sym-break
$CAD -q certs/k9_r3_sym.cnf > logs/k9_r3_sym.cadical.log 2>&1 || test $? = 10
python3 code/balance.py read-model 9 3 logs/k9_r3_sym.cadical.log certs/k9_r3_sym.col
python3 code/balance.py gen-cnf 10 3 certs/k10_r3_sym.cnf --sym-break
$CAD -q --binary=false certs/k10_r3_sym.cnf certs/k10_r3_sym.drat > logs/k10_r3_sym.cadical.log 2>&1 || test $? = 20
$DRAT certs/k10_r3_sym.cnf certs/k10_r3_sym.drat > logs/k10_r3_sym.drat-trim.log 2>&1

# --- circulant (Z_n-invariant) sub-family: control n=5,r=2 (SAT), n=10,17,26 (UNSAT)
for spec in "5 2" "10 3" "17 4" "26 5"; do
  set -- $spec
  n=$1; r=$2
  python3 code/circulant.py $n $r certs/circ_${n}_r${r}.cnf
  $CAD -q --binary=false certs/circ_${n}_r${r}.cnf certs/circ_${n}_r${r}.drat > logs/circ_${n}_r${r}.cadical.log 2>&1 || echo "cadical exit $?" >> logs/circ_${n}_r${r}.cadical.log
done
for spec in "10 3" "17 4" "26 5"; do
  set -- $spec
  n=$1; r=$2
  $DRAT certs/circ_${n}_r${r}.cnf certs/circ_${n}_r${r}.drat > logs/circ_${n}_r${r}.drat-trim.log 2>&1
done

# --- r=4 K_17: time-capped attempt (900 s); outcome recorded, not guaranteed
python3 code/balance.py gen-cnf 17 4 certs/k17_r4_sym.cnf --sym-break
timeout 900 $CAD -q certs/k17_r4_sym.cnf certs/k17_r4_sym.drat > logs/k17_r4_sym.cadical.log 2>&1 || echo "exit $?" >> logs/k17_r4_sym.cadical.log

sha256sum certs/* logs/* > certs/SHA256SUMS
