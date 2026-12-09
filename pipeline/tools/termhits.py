"""What each glossary row actually matches in the corrected Dutch. usage: termhits.py 078,079 terms.json (rows named in that file only)"""
import sys,json,re,collections
sys.path.insert(0,"C:/NTH/dejima-dagregisters-pipeline/src")
from common import db
import qa_validator as q
J=json.load(open(sys.argv[2],encoding="utf-8"))
first=set(J.get("variants",{}))|{r[0][0] for k in J if k!="variants" for r in J[k]}
R=[(r[0],r[1]) for r in db().execute("SELECT inv_nr,corrected_dutch FROM entries WHERE corrected_dutch is not null AND inv_nr in (%s)"%",".join("'%s'"%v for v in sys.argv[1].split(",")))]
for rx,key,zs,js,name in q.TERMS:
    if key not in first: continue
    c=collections.Counter()
    for v,t in R:
        for m in rx.finditer(t):
            a=t[m.start():m.end()+10]; c[re.sub(r"\s+"," ",re.match(r"(?s).{%d}[a-z]*"%(m.end()-m.start()),a)[0]).lower()]+=1
    print(zs[0],"|",dict(c.most_common(40)))
