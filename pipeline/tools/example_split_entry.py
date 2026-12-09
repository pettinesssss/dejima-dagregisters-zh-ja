import json,sys
from common import db
c=db(); cols=[r[1] for r in c.execute("pragma table_info(entries)")]
# (old entry date, inventory, start of the line that begins the missing day, new date)
for d,v,st,nd in (("1658-03-30","071","7: April des nachts","1658-04-07"),("1660-01-28","073","P=mo Februarij Des","1660-02-01"),("1660-05-25","073","28: 29: 30: ende 31=en","1660-05-28"),("1660-09-30","073","P=r d. o desen dagh","1660-10-01")):
    r=dict(c.execute("select * from entries where inv_nr=? and normalized_date=?",(v,d)).fetchone())
    L=r["raw_htr"].split("\n"); k=next(i for i,l in enumerate(L) if l.startswith(st)); M=json.loads(r["margin_lines"])
    nxt=c.execute("select seq from entries where inv_nr=? and seq>? order by seq limit 1",(v,r["seq"])).fetchone()
    print(d,len(L),"split at",k,"margin",[L[m-1] for m in M],"| last",L[-1][:50],"| scans",r["scan_start"],r["scan_end"])
    if "--do" in sys.argv:
        blank=dict(corrections=None,unmatched=None,illegible=None,corrected_dutch=None,htr_quality_score=None,persons=None,zh_hant_translation=None,jp_translation=None,new_entities=None,status="pending",qa_flags="[]",model_date=None)
        ma=[m for m in M if m<=k]; mb=[m-k for m in M if m>k]
        c.execute("update entries set seq=seq+1 where inv_nr=? and seq>?",(v,r["seq"]))
        n={**r,**blank,"entry_id":r["entry_id"]+"b","seq":r["seq"]+1,"normalized_date":nd,"raw_htr":"\n".join(L[k:]),"margin_lines":json.dumps(mb),"scan_start":r["scan_end"]}
        c.execute("insert into entries(%s) values(%s)"%(",".join(cols),",".join("?"*len(cols))),[n[x] for x in cols])
        o={**blank,"raw_htr":"\n".join(L[:k]),"margin_lines":json.dumps(ma)}
        c.execute("update entries set %s where entry_id=?"%",".join(x+"=?" for x in o),[*o.values(),r["entry_id"]])
        print("   new",n["entry_id"])
c.commit()
