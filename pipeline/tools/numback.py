"""Put numbers back that the second reading spoiled (after looking at numsheet).  usage: numback.py 174 "1764-05-16 580.=500." "1764-06-12 86. Catt=285. Catt" ...   Every old text must occur; first hit in the entry. Also sets model_date=normalized_date."""
import sqlite3, sys
v = sys.argv[1]; c = sqlite3.connect("C:/NTH/dejima-dagregisters-pipeline/db/pipeline.sqlite")
for a in sys.argv[2:]:
    d, _, r = a.partition(" "); x, _, y = r.partition("="); n = 0
    for e, t in c.execute("select entry_id,corrected_dutch from entries where inv_nr=? and normalized_date=?", (v, d)).fetchall():
        if t and x in t and not n: c.execute("update entries set corrected_dutch=? where entry_id=?", (t.replace(x, y, 1), e)); n = 1
    print("ok " if n else "NOT", a)
c.execute("update entries set model_date=normalized_date where inv_nr=? and model_date<>normalized_date", (v,)); c.commit()
