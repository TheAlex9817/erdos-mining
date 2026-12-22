import yaml, collections
d = yaml.safe_load(open('problems.yaml'))
print('total', len(d))
keys = collections.Counter()
for p in d:
    keys.update(p.keys())
print('keys:', dict(keys))
def state(p): return p.get('informal_status',{}).get('state')
openp = [p for p in d if state(p)=='open']
print('open informal:', len(openp))
tagc = collections.Counter()
for p in openp:
    for t in p.get('tags') or []: tagc[t]+=1
print('open tags:', tagc.most_common(30))
for p in openp:
    print(p['number'], p.get('prize'), p.get('tags'), p.get('oeis'))
