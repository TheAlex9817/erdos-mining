import json, os, re
BASE="/home/alexis/Documentos/git/General/erdos/1095"
log=os.path.join(BASE,"logs","scan","run.log")
out=os.path.join(BASE,"results","scan_records.jsonl")
recs=[]
with open(log) as f:
    for line in f:
        line=line.strip()
        if line.startswith("{"):
            try:
                recs.append(json.loads(line))
            except Exception:
                pass
with open(out,"w") as f:
    for r in recs:
        f.write(json.dumps(r)+"\n")
print("records:", len(recs))
# summary
lb={}
for r in recs:
    lb[r["k"]]=r
json.dump(lb, open(os.path.join(BASE,"results","lower_bounds.json"),"w"), indent=2)
print("unique k:", len(lb))
