"""Entries whose written weekday does not fit the date. usage: weekday.py 108   (all volumes in the database: weekday.py)"""
import datetime as D, re, sys
sys.path.insert(0, "C:/NTH/dejima-dagregisters-pipeline/src"); sys.stdout.reconfigure(encoding="utf-8")
from common import db
W = ["maan|mae?n", "din|dijn|dijs", "woe|woo|wou", "don", "vr", "sat|zat", "son|zon"]; n = {}; bad = []
for v, d, t in db().execute("select inv_nr,normalized_date,raw_htr from entries where normalized_date is not null and type='day' order by inv_nr,seq"):
    if len(sys.argv) > 1 and v.zfill(3) != sys.argv[1]: continue
    m = re.search(r"\b(maan|maen|din|dijn|woe|woo|don|vri|vrij|sat|zat|son|zon)[a-z]{0,6}da[cg]", t.split("\n")[0].lower())
    if m:
        a = n.setdefault(v, [0, 0]); a[0] += 1
        if not re.match(W[D.date.fromisoformat(d).weekday()], m[1]): a[1] += 1; bad.append((v, d, t.split("\n")[0][:60]))
print({v: "%d/%d" % (b, a) for v, (a, b) in n.items() if b})
for b in bad[:60] if len(sys.argv) > 1 else []: print(*b)
