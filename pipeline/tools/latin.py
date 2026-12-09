"""Latin spellings still standing in the Chinese of a volume: count, spelling, first date, context.  usage: latin.py 153"""
import sqlite3, re, collections, sys
sys.stdout.reconfigure(encoding="utf-8"); c = sqlite3.connect("file:C:/NTH/dejima-dagregisters-pipeline/db/pipeline.sqlite?mode=ro", uri=True); C = collections.Counter(); W = {}
for d, z in c.execute("select normalized_date,zh_hant_translation from entries where inv_nr=?", (sys.argv[1],)):
    for m in re.finditer(r"[A-Za-z][A-Za-z'’\-]{3,}(?: [a-zA-Z][A-Za-z'\-]+)*", z or ""):
        C[m[0]] += 1; W.setdefault(m[0], (d or "", z[max(0, m.start()-14):m.end()+10].replace("\n", " ")))
for k, n in C.most_common(): print(n, k, W[k][0][2:], W[k][1], sep="|")
