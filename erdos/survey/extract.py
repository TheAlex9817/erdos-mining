import json, re, pathlib

root = pathlib.Path('/home/alexis/Documentos/git/General/erdos')
base = root/'survey/fc/FormalConjectures/ErdosProblems'
data = {p['number']: p for p in json.load(open(root/'survey/problems.json'))}
open_nums = {n for n,p in data.items() if (p.get('informal_status') or {}).get('state')=='open'}

def balanced(sig):
    # cut at := or 'by' at depth 0, keep balanced signature
    depth = 0
    out = []
    i = 0
    while i < len(sig):
        c = sig[i]
        if c in '([{': depth += 1
        elif c in ')]}': depth -= 1
        if depth == 0:
            if sig.startswith(':=', i): break
            if sig.startswith(' by', i) or sig.startswith('\nby', i): break
        out.append(c)
        i += 1
    return ''.join(out)

rows = []
for f in sorted(base.glob('*.lean'), key=lambda p: int(p.stem) if p.stem.isdigit() else 10**9):
    if not f.stem.isdigit(): continue
    n = f.stem
    txt = f.read_text()
    # main theorem: prefer exact 'theorem erdos_<n> ' or with args; else any decl named erdos_<n>
    pats = [rf'theorem erdos_{n}\b', rf'theorem erdos_{n}_\w+', rf'def erdos_{n}\b', rf'theorem \w*erdos{n}\w*']
    m = None
    for pat in pats:
        ms = list(re.finditer(pat, txt))
        if ms: m = ms[-1]; break
    if not m: continue
    start = m.start()
    # docstring before
    pre = txt[:start]
    di = pre.rfind('/--')
    doc = ''
    if di != -1 and pre.find('-/', di) != -1:
        doc = pre[di+3:pre.find('-/', di)]
    sig = balanced(txt[start:start+4000])
    doc = re.sub(r'\s+', ' ', doc).strip()
    sig = re.sub(r'\s+', ' ', sig).strip()
    st = 'OPEN' if n in open_nums else 'closed'
    rows.append((n, st, doc, sig))

with open(root/'survey/statements.txt','w') as fh:
    for n, st, doc, sig in rows:
        fh.write(f'# {n} [{st}] DOC: {doc}\nSIG: {sig}\n\n')
print('rows', len(rows), 'open rows', sum(1 for r in rows if r[1]=='OPEN'))
