const fs=require('fs');
const d=JSON.parse(fs.readFileSync('survey/problems.json','utf8'));
const st=p=>((p.informal_status||{}).state)||'?';
const open=d.filter(p=>st(p)==='open');
console.log('total',d.length,'open',open.length);
const keys=new Set(); d.forEach(p=>Object.keys(p).forEach(k=>keys.add(k)));
console.log('keys',[...keys].join(','));
const tagc={};
open.forEach(p=>(p.tags||[]).forEach(t=>tagc[t]=(tagc[t]||0)+1));
console.log('tags',Object.entries(tagc).sort((a,b)=>b[1]-a[1]).slice(0,25).map(x=>x.join(':')).join(' | '));
for(const p of open){
  const parts=[p.number, (p.tags||[]).join('/')];
  if(p.oeis&&p.oeis.length) parts.push('OEIS:'+p.oeis.join(','));
  const fs_=p.formal_status||{};
  if(fs_.note) parts.push('NOTE:'+String(fs_.note).replace(/\s+/g,' ').slice(0,140));
  console.log(parts.join(' :: '));
}
