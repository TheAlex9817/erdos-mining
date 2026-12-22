#!/usr/bin/env node
// search_extend.js - exact extension tester for Erdos #813 witnesses.
// Given a witness G on m vertices (every 7-set contains a triangle), enumerate
// EXHAUSTIVELY (with a node budget) every X subset of V(G) such that G+X is
// still a witness and has clique number <= 4 (X must be K4-free).
// alpha<=4 prune: an independent 5-set forces the remaining vertices to be a
// clique (see MINI-INFORME), so any 18-vertex witness has alpha <= 4; X is
// rejected if {new vertex} + independent 4-set of (prefix \ X) is independent.
// Usage: node search_extend.js
const fs = require('fs');

function lcg(seed){ let s = seed>>>0; return ()=>{ s = (s*1664525 + 1013904223)>>>0; return s/4294967296; }; }

function loadWitnesses(path){
  const W = {}; let cur = null;
  for (const raw of fs.readFileSync(path,'utf8').split('\n')){
    const line = raw.trim();
    if (!line || line.startsWith('#')) continue;
    const parts = line.split(/\s+/);
    if (parts[0]==='E17' || parts[0]==='E18K6'){ cur = parts[0]; W[cur] = {n: parseInt(parts[1]), edges: []}; }
    else W[cur].edges.push(...parts);
  }
  return W;
}
function build(edges,n){ const adj = new Array(n).fill(0); for (const e of edges){ const [u,v] = e.split('-').map(Number); adj[u] |= 1<<v; adj[v] |= 1<<u; } return adj; }
function hasTriangleIn(adj,S){ let t=S; while(t){ const a=t&-t; t^=a; const ai=31-Math.clz32(a); let x=adj[ai]&S; while(x){ const b=x&-x; x^=b; const bi=31-Math.clz32(b); if(adj[bi]&x) return true; } } return false; }
function hasIndep4(adj,Y){ let y=Y; while(y){ const a=y&-y; y^=a; const ai=31-Math.clz32(a); let y2=y&~adj[ai]; while(y2){ const b=y2&-y2; y2^=b; const bi=31-Math.clz32(b); let y3=y2&~adj[bi]; while(y3){ const c=y3&-y3; y3^=c; const ci=31-Math.clz32(c); if(y3&~adj[ci]) return true; } } } return false; }
function nextComb(m){ const c=m&-m, r=m+c; return (((m^r)>>2)/c)|r; }

function findXs(adj, m, {cap=100, budget=3000000, alphaPrune=true, seed=1}={}){
  const rnd = lcg(seed);
  const Ts = [];
  for (let T=(1<<6)-1; T<(1<<m); T=nextComb(T)) if (!hasTriangleIn(adj,T)) Ts.push(T);
  const nT = Ts.length;
  const Tlast = Ts.map(S=>31-Math.clz32(S));
  const inc = Array.from({length:m},()=>[]);
  const byLast = Array.from({length:m},()=>[]);
  for (let t=0;t<nT;t++){ const S=Ts[t]; for(let u=0;u<m;u++) if(S>>u&1) inc[u].push(t); byLast[Tlast[t]].push(t); }
  const Tused = new Array(nT).fill(0), Thit = new Array(nT).fill(0);
  const undo = Array.from({length:m},()=>[]);
  const found = []; let local = 0, complete = true;
  function rec(u,X){
    if (found.length>=cap) return;
    if (local>budget){ complete=false; return; }
    local++;
    if (u===m){ if (alphaPrune && hasIndep4(adj,((1<<m)-1)&~X)) return; found.push(X); return; }
    const order = rnd()<0.5 ? [0,1] : [1,0];
    for (const ch of order){
      if (ch===0){ let dead=false; for (const t of byLast[u]) if(!Thit[t]){dead=true;break;} if(!dead) rec(u+1,X); }
      else if (!hasTriangleIn(adj,X&adj[u])) {
        let nu=0;
        for (const t of inc[u]){ Tused[t]|=1<<u; if(!Thit[t]&&(Tused[t]&adj[u])){ Thit[t]=1; undo[u][nu++]=t; } }
        let dead=false; for (const t of byLast[u]) if(!Thit[t]){dead=true;break;}
        if(!dead) rec(u+1, X|(1<<u));
        for (const t of inc[u]) Tused[t]&=~(1<<u);
        for (let q=0;q<nu;q++) Thit[undo[u][q]]=0;
      }
      if (found.length>=cap || !complete) return;
    }
  }
  rec(0,0);
  return {Xs:found, complete, nT, nodes:local};
}

function main(){
  const W = loadWitnesses('WITNESSES.txt');
  const g17 = build(W.E17.edges, W.E17.n);
  let tf6 = 0;
  for (let T=(1<<6)-1; T<(1<<17); T=nextComb(T)) if (!hasTriangleIn(g17,T)) tf6++;
  console.log('E17: triangle-free 6-sets =', tf6);
  const r = findXs(g17, 17, {cap:100, budget:3000000, alphaPrune:true, seed:1});
  console.log('extension to 18: numX =', r.Xs.length, 'complete =', r.complete, 'nodes =', r.nodes, 'nT =', r.nT);
  if (r.Xs.length===0 && r.complete) console.log('RESULT: E17 does not extend to any K5-free 18-vertex witness (exhaustive).');
}
main();
