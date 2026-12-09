"""Places inside entries where a day may begin: day number first, or a weekday.  usage: cand.py 141 1731-02-21 1731-03-30 [after=0]"""
import json, re, sys, datetime
sys.stdout.reconfigure(encoding="utf-8"); v, a, b = sys.argv[1:4]; W = ["ma", "di", "wo", "do", "vr", "za", "zo"]
R = re.compile(r"(?i)\W{0,3}(?:p\W{0,3}(?:mo|ro|rimo|r)\W|\d{1,2}\W{0,3}(?:e|en|n|d\W?o|:|do|d)?\W{0,3}(?:[^\d\W]|$)|\d{1,2}\W{0,3}$)|.*\b(?:maan|ding|din[gx]s|woens|donder|vrij|vry|satur|sater|zatur|zater|son|zon)\W?d\W?a|.*\d{1,2}\W{1,3}(?:e|en|n)\b")
for e in json.load(open("C:/NTH/dejima-dagregisters-pipeline/data/02_parsed_entries/inv%s.json" % v, encoding="utf-8")):
    if not e["date"] or not a <= e["date"] <= b: continue
    print("=====", e["date"], W[datetime.date.fromisoformat(e["date"]).weekday()], "s%d" % e["scan_start"], len(e["lines"]), "|", e["lines"][0]["t"][:70])
    for k, l in enumerate(e["lines"][1:], 1):
        if not l["m"] and R.match(l["t"]): print("  ", k, l["t"][:80])
