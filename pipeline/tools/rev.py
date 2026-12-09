"""Print entries for review. usage: rev.py nl|zh|jp|all 078:1665-01-21 ..."""
import sys
sys.path.insert(0,"C:/NTH/dejima-dagregisters-pipeline/src")
from common import db
sys.stdout.reconfigure(encoding="utf-8")
k=sys.argv[1]; c=db()
for a in sys.argv[2:]:
    v,d=a.split(":")
    for r in c.execute("select * from entries where inv_nr=? and normalized_date=? order by seq",(v,d)):
        print("=====",v,d,r["entry_id"],r["status"],r["qa_flags"] if k!="nl" else "")
        if k in("nl","all"): print(r["corrected_dutch"])
        if k in("zh","all"): print("--zh",r["zh_hant_translation"])
        if k in("jp","all"): print("--jp",r["jp_translation"])
