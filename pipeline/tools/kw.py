"""keyword in context over corrected Dutch. usage: kw.py 078[,079|all] regex [max]"""
import sys,re
sys.path.insert(0,"C:/NTH/dejima-dagregisters-pipeline/src")
from common import db
v=sys.argv[1]; n=int(sys.argv[3]) if len(sys.argv)>3 else 12
q="SELECT inv_nr v,normalized_date d,corrected_dutch t,zh_hant_translation z FROM entries WHERE corrected_dutch is not null"+("" if v=="all" else " AND inv_nr in (%s)"%",".join("'%s'"%x for x in v.split(",")))+" ORDER BY inv_nr,seq"
k=0
for e in db().execute(q):
    t=re.sub(r"\s+"," ",e["t"])
    for m in re.finditer(sys.argv[2],t):
        k+=1
        if k<=n: print(e["v"],e["d"],"|",t[max(0,m.start()-70):m.end()+60])
print(k,"hits")
