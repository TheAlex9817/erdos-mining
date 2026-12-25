\\ independent PARI/GP verification of new terms
newterms = [18350080, 20971520, 24641536, 25165824, 29360128, 33554432, 36700160, 41943040, 49283072, 50331648, 58720256, 67108864, 73400320, 83886080, 98566144, 100663296, 117440512, 134217728];
for(i=1, #newterms, {
  m=newterms[i];
  pm=eulerphi(m);
  n=m+pm;
  pn=eulerphi(n);
  ok = (pm+pn==m);
  print(m, " phi(m)=", pm, " n=", n, " phi(n)=", pn, " sum=", pm+pn, " OK=", ok);
});
