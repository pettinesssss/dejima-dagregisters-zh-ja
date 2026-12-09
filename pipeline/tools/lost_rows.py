"""Entries with a list of junks in which two or more rows have no number. usage: lost_rows.py 090 103   -> per volume the entries"""
import re, sys
sys.path.insert(0, "C:/NTH/dejima-dagregisters-pipeline/src"); sys.stdout.reconfigure(encoding="utf-8")
from common import db
src = open("C:/NTH/dejima-dagregisters-pipeline/tools/sol_numbers.py", encoding="utf-8").read()
exec(src[src.index("JUNK ="):src.index("jobs, key, cache")])
for v in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
    for e, d, r, z in db().execute("select entry_id, normalized_date, raw_htr, zh_hant_translation from entries where inv_nr=? and type='day' order by seq", ("%03d" % v,)):
        T = r.split("\n"); B = [t for k, t in enumerate(T) if in_list(T, k)]
        if B: print("%03d" % v, e, d, len(B), B[:4])
