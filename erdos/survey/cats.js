const fs=require('fs');
const d=JSON.parse(fs.readFileSync('survey/problems.json','utf8'));
const stmts={};
for(const b of fs.readFileSync('survey/statements.txt','utf8').split('\n\n')){
  const m=b.match(/^# (\d+) \[(\w+)\] DOC: (.*)\nSIG: (.*)$/s);
  if(m) stmts[m[1]]={st:m[2],doc:m[3],sig:m[4]};
}
for(const cat of ['decidable','falsifiable','verifiable','open']){
  const ps=d.filter(p=>((p.informal_status||{}).state)===cat);
  console.log('===== '+cat+' : '+ps.length);
  if(cat==='open') continue;
  for(const p of ps){
    const s=stmts[p.number]||{};
    console.log(p.number+' ['+(p.tags||[]).join(',')+'] '+(s.doc||'').slice(0,150));
  }
}
