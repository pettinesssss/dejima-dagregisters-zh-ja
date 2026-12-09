"""Volume 86, in the database after stage 1: quiet days joined by a brace or by "in dese dagen" become one entry dated by the first day (as in 79, 84, 85).
Run once, before stage 2. A: the note stands with the last day. B: "niets voorgevallen" beside all of them."""
import json, sys, datetime as dt
sys.path.insert(0, "C:/NTH/dejima-dagregisters-pipeline/src")
from common import db
from run_stage import apply_corrections
WD = ["Maendach", "Dingsdach", "Woensdach", "Donderdach", "Vrijdach", "Saterdach", "Sondach"]
A = """1672-11-17 19,1672-11-21 23,1672-11-28 30,1672-12-05 07,1672-12-16 20,1672-12-21 24,1672-12-28 30,1673-02-03 05,1673-02-07 09,1673-02-18 23,1673-06-24 30,
1673-07-22 23,1673-08-10 12,1673-08-22 23,1673-08-30 31,1673-09-10 12,1673-09-28 30,1673-10-04 05"""
B = "1672-12-10 14,1673-01-04 05,1673-01-07 08,1673-01-10 13,1673-01-17 18,1673-01-25 26,1673-02-15 16,1673-06-09 12,1673-06-18 22,1673-07-13 15"
c = db()
W = lambda z: json.dumps(z, ensure_ascii=False)
for kind, G in (("A", A), ("B", B)):
    for g in G.replace("\n", "").split(","):
        a, z = g.split(" ")
        a = dt.date.fromisoformat(a); z = a.replace(day=int(z))
        days = [a + dt.timedelta(k) for k in range((z - a).days + 1)]
        R = [dict(r) for r in c.execute("select * from entries where inv_nr='086' and type='day' and normalized_date between ? and ? order by normalized_date", (str(a), str(z)))]
        if len(R) < 2:
            print("skip", g, len(R)); continue
        f, l = R[0], R[-1]
        name = lambda d: "%d: d=o %s" % (d.day, WD[d.weekday()])
        if kind == "A":
            raw = ", ".join(map(name, days[:-1])) + "\n" + l["raw_htr"]
            J = lambda k: [{**x, "line": int(x["line"]) + 1} for x in json.loads(l[k] or "[]")]
            co, il, un, mg, pe = J("corrections"), J("illegible"), J("unmatched"), [k + 1 for k in json.loads(l["margin_lines"])], l["persons"]
        else:
            raw = ", ".join(map(name, days)) + "\nniets voorgevallen."
            co, il, un, mg, pe = [], [], [], [], "[]"
        c.execute("update entries set raw_htr=?,corrections=?,illegible=?,unmatched=?,corrected_dutch=?,margin_lines=?,persons=?,scan_end=?,normalized_date=?,model_date=? where entry_id=?",
                  (raw, W(co), W(il), W(un), apply_corrections(raw, co)[0], W(mg), pe, l["scan_end"], str(a), str(a), f["entry_id"]))
        for r in R[1:]:
            c.execute("delete from entries where entry_id=?", (r["entry_id"],))
        print(kind, a, "-", z.day, len(R), "|", raw.replace("\n", " / ")[:150])
for d, bad in (("1673-07-29", "\nSondach d"), ("1673-07-01", "\nS Maendaechs.")):
    r = c.execute("select * from entries where inv_nr='086' and normalized_date=?", (d,)).fetchone()
    print(d, repr(r["raw_htr"][-60:]))
    if r["raw_htr"].endswith(bad):
        c.execute("update entries set raw_htr=?,corrected_dutch=? where entry_id=?", (r["raw_htr"][:-len(bad)], r["corrected_dutch"][:-len(bad)], r["entry_id"]))
c.commit()
print(c.execute("select count(*) from entries where inv_nr='086'").fetchone()[0])
