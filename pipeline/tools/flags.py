"""QA flags of a volume. usage: flags.py 081"""
import sys,json
sys.path.insert(0,"C:/NTH/dejima-dagregisters-pipeline/src")
from common import db
sys.stdout.reconfigure(encoding="utf-8")
for r in db().execute("select * from entries where inv_nr=? order by seq",(sys.argv[1],)):
    F=json.loads(r["qa_flags"] or "[]")
    if F: print(r["normalized_date"] or r["entry_id"],r["status"],"; ".join(f["flag"]+" "+f["detail"] for f in F)[:260])
