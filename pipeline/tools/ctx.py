"""A spelling in its sentence.  usage: ctx.py 100 "spelling" "spelling" ...   (first hit in the corrected Dutch)"""
import re, sys
sys.path.insert(0, "C:/NTH/dejima-dagregisters-pipeline/src"); sys.stdout.reconfigure(encoding="utf-8")
from common import db
L = [(d, re.sub(r"\s+", " ", t or "")) for d, t in db().execute("select normalized_date, corrected_dutch from entries where inv_nr=? order by seq", (sys.argv[1],))]
for p in sys.argv[2:]:
    h = [(d, t, m) for d, t in L for m in re.finditer(r"\W*\s*".join(map(re.escape, p.split())), t, re.I)]
    print("#", p, len(h), *("%s …%s…" % (d, t[max(0, m.start() - 120):m.end() + 80]) for d, t, m in h[:1]))
