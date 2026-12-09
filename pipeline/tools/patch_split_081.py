"""1668-08-09: its date in the margin was not seen by the HTR, so the day was glued to 1668-08-08. Split in the database, with translation."""
import json,sys
sys.path.insert(0,"C:/NTH/dejima-dagregisters-pipeline/src")
from common import db
c=db(); cols=[r[1] for r in c.execute("pragma table_info(entries)")]
r=dict(c.execute("select * from entries where entry_id='inv081_s0045_02'").fetchone())
assert not c.execute("select 1 from entries where entry_id='inv081_s0045_02b'").fetchone()
L,C=r["raw_htr"].split("\n"),r["corrected_dutch"].split("\n"); k=next(i for i,l in enumerate(L) if l.startswith("wast goet weer"))
assert len(L)==len(C) and r["margin_lines"]=="[]"
co=json.loads(r["corrections"]); z,j=r["zh_hant_translation"],r["jp_translation"]; zi,ji=z.index("天氣良好，風向不定"),j.index("天候は良好で")
a={"raw_htr":"\n".join(L[:k]),"corrected_dutch":"\n".join(C[:k]),"corrections":json.dumps([x for x in co if x["line"]<=k],ensure_ascii=False),"zh_hant_translation":z[:zi].strip(),"jp_translation":j[:ji].strip()}
b={**r,"entry_id":r["entry_id"]+"b","seq":r["seq"]+1,"normalized_date":"1668-08-09","model_date":"1668-08-09","scan_start":r["scan_end"],"raw_htr":"\n".join(L[k:]),"corrected_dutch":"\n".join(C[k:]),
   "corrections":json.dumps([{**x,"line":x["line"]-k} for x in co if x["line"]>k],ensure_ascii=False),"unmatched":"[]","illegible":"[]","persons":"[]","new_entities":"[]",
   "zh_hant_translation":"同月 9 日。"+z[zi:].strip().replace("停泊在港灣前，因...","到達港灣前。又因……"),"jp_translation":"同月9日。"+j[ji:].strip().replace("湾前に到着し、そして...","湾前に到着した。そして……")}
c.execute("update entries set seq=seq+1 where inv_nr='081' and seq>?",(r["seq"],))
c.execute("insert into entries(%s) values(%s)"%(",".join(cols),",".join("?"*len(cols))),[b[x] for x in cols])
c.execute("update entries set %s where entry_id=?"%",".join(x+"=?" for x in a),[*a.values(),r["entry_id"]])
c.commit()
