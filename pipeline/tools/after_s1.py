"""After stage 1: (1) an entry that covers several days is dated by its first day, the model reads the last one -> take over our date when the
gap is at most 12 days and both day numbers (or a run of days) stand at the head of the entry. (2) join two entries already in the database: after_s1.py 083 1670-02-08+1670-02-09
usage: after_s1.py 082 083 [...]"""
import json, re, sys, datetime as dt
sys.path.insert(0, "C:/NTH/dejima-dagregisters-pipeline/src")
from common import db
from run_stage import apply_corrections
c = db(); v = None
for a in sys.argv[1:]:
    if "+" in a:
        x, y = (dict(c.execute("select * from entries where inv_nr=? and normalized_date=?", (v, d)).fetchone()) for d in a.split("+"))
        n = len(x["raw_htr"].split("\n")); raw = x["raw_htr"] + "\n" + y["raw_htr"]
        J = lambda k: json.loads(x[k] or "[]") + [{**z, "line": int(z["line"]) + n} for z in json.loads(y[k] or "[]")]
        co = J("corrections"); W = lambda z: json.dumps(z, ensure_ascii=False)
        c.execute("update entries set raw_htr=?,corrections=?,illegible=?,unmatched=?,corrected_dutch=?,margin_lines=?,persons=?,scan_end=?,htr_quality_score=min(htr_quality_score,?) where entry_id=?",
                  (raw, W(co), W(J("illegible")), W(J("unmatched")), apply_corrections(raw, co)[0], W(json.loads(x["margin_lines"]) + [k + n for k in json.loads(y["margin_lines"])]),
                   W(json.loads(x["persons"] or "[]") + json.loads(y["persons"] or "[]")), y["scan_end"], y["htr_quality_score"], x["entry_id"]))
        c.execute("delete from entries where entry_id=?", (y["entry_id"],))
        print("joined", a)
        continue
    v = a
    for r in c.execute("select * from entries where inv_nr=? and type='day' and model_date is not null and model_date!='' and model_date!=normalized_date", (v,)).fetchall():
        d, m = dt.date.fromisoformat(r["normalized_date"]), None
        try:
            m = dt.date.fromisoformat(r["model_date"])
        except ValueError:
            pass
        head = r["corrected_dutch"][:110]
        ok = m and 0 < (m - d).days <= 12 and re.search(r"(?<!\d)%d(?!\d)|[pP]\W{0,2}r?\W?mo?\b" % d.day, head) and re.search(r"(?<!\d)%d(?!\d)|laetst|ult" % m.day, head)
        if ok:
            c.execute("update entries set model_date=normalized_date where entry_id=?", (r["entry_id"],))
        else:
            print("CHECK", v, r["entry_id"], d, r["model_date"], "|", head.replace("\n", " / "))
c.commit()
