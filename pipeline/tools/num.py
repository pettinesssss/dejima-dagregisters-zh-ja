"""Context of numbers the QA misses. usage: num.py 081"""
import sys,json,re
sys.path.insert(0,"C:/NTH/dejima-dagregisters-pipeline/src")
from common import db
sys.stdout.reconfigure(encoding="utf-8")
for r in db().execute("select * from entries where inv_nr=? order by seq",(sys.argv[1],)):
    F=[f["detail"] for f in json.loads(r["qa_flags"] or "[]") if f["flag"]=="qa_failed_number"]
    if not F: continue
    print("==",r["normalized_date"],F)
    t=re.sub(r"\s+"," ",r["corrected_dutch"])
    for n in sorted({x.split("×")[0] for f in F for x in re.findall(r"\d+(?:×\d+)?",f)}):
        for m in list(re.finditer(r"(?<!\d)%s(?!\d)"%n,t))[:4]: print("   NL",n,"|",t[max(0,m.start()-60):m.end()+45])
    if len(r["zh_hant_translation"])<420: print("   zh",r["zh_hant_translation"].replace("\n"," "))
