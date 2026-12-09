"""Volume 89, after ingest.py and merge_quiet.py, before load_db.py; can be run again.
1. Days joined by a brace beside one note (scans 38, 60, 71, 77 and others, read from the manuscript) become one entry dated by the first day.
2. Folios 26 and 27 (1 to 4 January 1676) are missing from the archive's scans: scan 24 ends with fol. 25, scan 25 begins with fol. 28.
   What stands on scan 25 is the end of 4 January (the register in front of the volume: "4. Wegens den E. ten Rhijne, met Brasman gediscoureert, fol. 27")."""
import json, re, sys, datetime as dt
sys.stdout.reconfigure(encoding="utf-8")
P = "C:/NTH/dejima-dagregisters-pipeline/data/02_parsed_entries/inv089.json"
E = json.load(open(P, encoding="utf-8"))
DAYS = ["maendagh", "dijnsdagh", "woensdagh", "donderdagh", "vrijdagh", "saterdagh", "sondagh"]
D = {e["date"]: e for e in E if e["date"]}
DATE = re.compile(r"^\W*(?:\d{1,2}\W{0,3}(?:e\b)?[\W_]*)?(?:maa?n|me?a?en|maar|din|dyn|dij|woo?[nr]|woe|don|vrij|[sz]at|son)\w*(?:da[gc]h)?\W*", re.I)
for a, b in (("1676-01-27", "1676-01-28"), ("1676-02-21", "1676-02-22"), ("1676-03-06", "1676-03-09"), ("1676-03-26", "1676-03-27"), ("1676-05-24", "1676-05-25"), ("1676-05-27", "1676-05-31"),
             ("1676-07-04", "1676-07-05"), ("1676-07-08", "1676-07-09"), ("1676-08-23", "1676-08-24")):
    x, y = dt.date.fromisoformat(a), dt.date.fromisoformat(b)
    days = [x + dt.timedelta(k) for k in range((y - x).days + 1)]
    R = [D[str(d)] for d in days if str(d) in D and D[str(d)] in E]
    if not R or ", " in R[0]["lines"][0]["t"] and len(R) == 1:
        print("skip", a); continue
    text = []
    for e in R:
        for k, l in enumerate(e["lines"]):
            t = re.sub(r"^\W*\d\d?\.\s*(?=$)", "", DATE.sub("", l["t"])) if k == 0 else l["t"]
            if t.strip(" .-—)") and t != "niet besonders voorgevallen." and not re.fullmatch("[0-9]+: [a-z]+, [0-9]+: [a-z]+|A.o 1676.", t) and not re.fullmatch(r"\W*(?:\d\d?\W*|(?:Dijnsdagh|maandagh|Woonsdagh)\W*(?:[ce]|\^.*)?)", t) and not t.startswith("1 schepen"):
                text.append({**l, "t": t})
    if a == "1676-08-23":
        text.append({**R[0]["lines"][0], "t": "schepen moet stilstaan."})
    if not any(not l["m"] for l in text):
        text.insert(0, {**R[0]["lines"][0], "m": False, "t": "niet besonders voorgevallen."})
    R[0]["lines"] = [{**R[0]["lines"][0], "t": ", ".join("%d: %s" % (d.day, DAYS[d.weekday()]) for d in days)}] + sorted(text, key=lambda l: l["m"])
    R[0]["scan_end"] = R[-1]["scan_end"]
    for e in R[1:]:
        E.remove(e)
    print(a, b, len(R), "|", " / ".join(l["t"] for l in R[0]["lines"]))
e = D["1675-12-31"]
if e["scan_end"] == 25:
    late = [l for l in e["lines"] if l["s"] == 25]
    e["lines"], e["scan_end"] = [l for l in e["lines"] if l["s"] == 24] + [], 24
    k = max(i for i, l in enumerate(e["lines"]) if not l["m"])
    e["lines"].insert(k + 1, {**e["lines"][k], "t": "[fol. 26 en 27 ontbreken in de scans van het archief]"})
    E.insert(E.index(e) + 1, {**e, "entry_id": "inv089_s0025_00", "date": "1676-01-04", "scan_start": 25, "scan_end": 25,
                              "lines": [{**late[0], "t": "Saturdagh. 4. [het begin van deze dag ontbreekt: fol. 26 en 27 zijn niet gescand]"}] + [l for l in late if not re.match("A.o 1676", l["t"])]})
    print("split 1676-01-04", len(late))
for e in E:  # loose ends: the weekday of the next day with the "e" over its number
    while len(e["lines"]) > 1:
        k = max((i for i, l in enumerate(e["lines"]) if not l["m"]), default=0)
        if k and re.fullmatch(r"\W*(?:maandagh|dijnsdagh|dynsdagh|woonsdagh|donderdagh|vrijdagh|saturdagh|sondagh|maand)\W*(?:[ceo]\W*)?(?:\^.*)?", e["lines"][k]["t"], re.I):
            print("loose end", e["date"], e["lines"].pop(k)["t"])
        else:
            break
for e in E:
    if e["type"] == "day":
        e["lines"] = [l for k, l in enumerate(e["lines"]) if not k or not re.fullmatch("A.o 167[56][.,:]?|d Sondagh o  e dastee", l["t"])]
json.dump(E, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
ids = [e["entry_id"] for e in E]; ds = [e["date"] for e in E if e["date"]]
print(len(E), len(ids) == len(set(ids)), ds == sorted(set(ds)))
