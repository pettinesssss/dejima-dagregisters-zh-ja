"""Edit raw lines of an entry already in the database before stage 2 (corrections keep pointing at the right line)."""
import json,sys
sys.path.insert(0,"C:/NTH/dejima-dagregisters-pipeline/src")
from common import db
from run_stage import apply_corrections
c=db()
def get(v,d): return dict(c.execute("select * from entries where inv_nr=? and normalized_date=?",(v,d)).fetchone())
def edit(v,d,drop=(),prepend=(),newdate=None):
    r=get(v,d); L=r["raw_htr"].split("\n"); keep=[]; J=lambda k: json.loads(r[k] or "[]")
    dropped=[next(i for i,l in enumerate(L) if l.startswith(x)) for x in drop]
    m={}
    for i in range(len(L)):
        if i not in dropped: m[i+1]=len(prepend)+len(keep)+1; keep.append(L[i])
    raw="\n".join([*prepend,*keep])
    sh=lambda A:[{**x,"line":m[int(x["line"])]} for x in A if int(x["line"]) in m]
    co=sh(J("corrections")); cor=apply_corrections(raw,co)[0] if r["corrections"] is not None else None
    c.execute("update entries set raw_htr=?,corrected_dutch=?,corrections=?,illegible=?,unmatched=?,margin_lines=?,normalized_date=?,model_date=? where entry_id=?",
      (raw,cor,json.dumps(co,ensure_ascii=False),json.dumps(sh(J("illegible")),ensure_ascii=False),json.dumps(sh(J("unmatched")),ensure_ascii=False),
       json.dumps([m[x] for x in J("margin_lines") if x in m]),newdate or r["normalized_date"],newdate or r["model_date"],r["entry_id"]))
    print(r["entry_id"],d,"->",newdate or d,"|",cor[:80].replace("\n"," / ") if cor else "", "...", cor[-50:] if cor else "")
