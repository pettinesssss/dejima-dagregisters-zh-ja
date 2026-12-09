"""Every entry: date, real weekday, scan, first words - to check the month when the weekdays do not fit.  usage: wk.py 147"""
import json, sys, datetime
sys.stdout.reconfigure(encoding="utf-8")
W = "ma di wo do vr za zo".split()
for e in json.load(open("C:/NTH/dejima-dagregisters-pipeline/data/02_parsed_entries/inv%s.json" % sys.argv[1], encoding="utf-8")):
    d = e["date"]; t = " ".join(l["t"] for l in e["lines"] if not l["m"])[:60]
    print(d, W[datetime.date.fromisoformat(d).weekday()] if d else "--", "s%s" % e["scan_start"], len(e["lines"]), t)
