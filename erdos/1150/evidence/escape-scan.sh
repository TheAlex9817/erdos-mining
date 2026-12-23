#!/bin/bash
# Scan the exact-commit closure for proof-escape constructs, with a positive control.
set -u
W=/home/alexis/erdos1150-verify
SRC=$W/replay/OAI
PAT='\b(sorry|admit|axiom|unsafe|opaque|partial|extern|native_decide|implemented_by|maxHeartbeats|run_cmd|elab|macro|initialize|addDecl)\b|@\[extern'
echo "regex: $PAT"
echo "files scanned: $(find $SRC -name '*.lean' | wc -l), lines: $(cat $(find $SRC -name '*.lean') | wc -l)"
total=0
for p in sorry admit axiom unsafe opaque partial extern native_decide implemented_by maxHeartbeats run_cmd elab macro initialize addDecl; do
  n=$(grep -rE "\b$p\b" $SRC --include='*.lean' | wc -l)
  total=$((total+n))
  echo "  $p: $n"
done
n=$(grep -rE '@\[extern' $SRC --include='*.lean' | wc -l); total=$((total+n)); echo "  @[extern: $n"
echo "TOTAL HITS: $total"
echo '--- every hit with file:line ---'
grep -rnE "$PAT" $SRC --include='*.lean'
echo '--- positive control (planted escapes in a scratch file) ---'
CTRL=$(mktemp -d)/Control.lean
cat > "$CTRL" <<'LEAN'
theorem a : True := by sorry
axiom b : False
unsafe def c : Nat := 0
opaque d : Nat
partial def e : Nat → Nat := fun n => e n
def f : Nat := native_decide
@[implemented_by f] def g : Nat := 0
@[extern "foo"] def h : Nat := 0
set_option maxHeartbeats 1 in
theorem i : True := trivial
LEAN
grep -cE "$PAT" "$CTRL" | xargs echo 'control hits (expect > 0):'
rm -rf "$(dirname "$CTRL")"
