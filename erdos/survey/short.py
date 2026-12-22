import pathlib, re
d=pathlib.Path('survey/pages')
nums=open('survey/cands_nums.txt').read().split()
out=[]
for n in nums:
    f=d/(n+'.txt')
    if not f.exists(): out.append(f'### {n} MISSING'); continue
    t=f.read_text()
    # cut nav: after last 'Random' before statement
    i=t.find('Random')
    if i!=-1: t=t[i+len('Random'):]
    # cut at 'Recent developments' or 'Expositions' or 'More information'
    j=min([x for x in [t.find('Recent developments'),t.find('Expositions ('),t.find('More information')] if x!=-1] or [len(t)])
    t=t[:j]
    t=re.sub(r'\n+','\n',t).strip()
    out.append(f'### {n}\n{t[:1400]}')
open('survey/short.txt','w').write('\n\n'.join(out))
print('ok')
