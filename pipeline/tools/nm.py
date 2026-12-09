"""Names check: nm.py 141 term w1|w2 ...      glossary rows with a spelling that contains w;      nm.py 141 ctx w1|w2 [n]   places in the Dutch of the volume"""
import glob, re, sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8"); v, m = sys.argv[1:3]; W = sys.argv[3].split("|"); n = int(sys.argv[4]) if len(sys.argv) > 4 else 3
if m == "term":
    S = open(glob.glob("C:/NTH/荷*正體中文版*.md")[0], encoding="utf-8").read().split("\n")
    for w in W:
        for l in S:
            c = l.split(" | ")
            if l.startswith("|") and len(c) > 3 and w.lower() in (c[0] + c[1]).lower():
                h = [x for x in c[0].strip("| ").split(" / ") if w.lower() in x.lower()]; print("##", w, ":", " ".join(h[:4])[:90], "=>", c[1][:30], "|", c[3][:110])
else:
    D = sqlite3.connect("file:C:/NTH/dejima-dagregisters-pipeline/db/pipeline.sqlite?mode=ro", uri=True)
    for w in W:
        R = [(d, re.sub(r"\s+", " ", t[max(0, x.start() - 90):x.end() + 90])) for d, t in D.execute("select normalized_date,coalesce(corrected_dutch,raw_htr) from entries where entry_id like ? order by normalized_date", ("inv%s%%" % v,)) for x in re.finditer(re.escape(w), t or "", re.I)]
        print("##", w, len(R)); [print("  ", d, t) for d, t in R[:n]]
