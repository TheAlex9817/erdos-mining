\\ independent PARI/GP verification of new terms beyond 2^27
newterms = [146800640, 167772160, 197132288, 201326592, 234881024, 268435456];
for(i=1, #newterms, {
  m=newterms[i];
  pm=eulerphi(m);
  n=m+pm;
  pn=eulerphi(n);
  ok = (pm+pn==m);
  print(m, " phi(m)=", pm, " n=", n, " phi(n)=", pn, " sum=", pm+pn, " OK=", ok);
});
