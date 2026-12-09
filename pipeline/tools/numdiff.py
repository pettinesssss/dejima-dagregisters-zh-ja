"""Numbers (3 digits or more) that the corrected Dutch has different from the HTR. A second reading can be worse than the first in a hand where 1 looks like v, 4 like a, 8 like 0: look at the manuscript (linecrop.py) before translating.  usage: numdiff.py 168 [167 ...]"""
import sqlite3, re, sys, difflib
sys.stdout.reconfigure(encoding="utf-8"); c = sqlite3.connect("file:C:/NTH/dejima-dagregisters-pipeline/db/pipeline.sqlite?mode=ro", uri=True)
P = re.compile(r"\d[\d'’.]*")
for v in sys.argv[1:]:
    n = 0
    for d, e, sc, a, b in c.execute("select normalized_date,entry_id,scan_start,raw_htr,corrected_dutch from entries where inv_nr=? order by seq", (v,)):
        A, B = list(P.finditer(a or "")), list(P.finditer(b or "")); x, y = [[re.sub(r"\D", "", m.group()) for m in q] for q in (A, B)]
        for op, i, j, k, l in difflib.SequenceMatcher(None, x, y, autojunk=False).get_opcodes():
            if op == "replace" and any(len(q) >= 3 for q in x[i:j] + y[k:l]):
                n += 1; m = A[i]; print(v, d, e[7:], x[i:j], ">", y[k:l], "|", (a[m.start():m.end() + 28]).replace("\n", "/"))
    print(v, n)
