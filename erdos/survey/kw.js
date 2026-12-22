const fs=require('fs');
const d=JSON.parse(fs.readFileSync('survey/problems.json','utf8'));
const kws=/comput|exhaust|search|SAT\b|check|verif|explicit|calculat|decid|finite case|small case|machine|program/i;
for(const p of d){
  if((p.informal_status||{}).state!=='open') continue;
  const c=JSON.stringify(p.comments||'');
  const m=c.match(kws);
  if(m){
    const i=c.indexOf(m[0]);
    console.log(p.number+' :: '+c.slice(Math.max(0,i-100), i+200).replace(/\\n/g,' '));
  }
}
