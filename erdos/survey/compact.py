import json, re, pathlib
root = pathlib.Path('/home/alexis/Documentos/git/General/erdos')
data = {p['number']: p for p in json.load(open(root/'survey/problems.json'))}
txt = open(root/'survey/statements.txt').read()
blocks = txt.split('\n\n')
rows = []
for b in blocks:
    m = re.match(r'# (\d+) \[(\w+)\] DOC: (.*)\nSIG: (.*)', b, re.S)
    if not m: continue
    n, st, doc, sig = m.groups()
    if st != 'OPEN': continue
    tags = ','.join((data.get(n,{}).get('tags') or [])[:2])
    doc = re.sub(r'\$([^$]*)\$', r'\1', doc)
    doc = re.sub(r'\\[a-zA-Z]+', '', doc)
    doc = re.sub(r'\s+', ' ', doc)[:220]
    rows.append(f"{n} [{tags}] {doc}")
open(root/'survey/compact.txt','w').write('\n'.join(rows))
print(len(rows))
