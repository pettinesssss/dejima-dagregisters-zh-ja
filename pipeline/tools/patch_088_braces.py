"""Volume 88: days joined by a brace or by "in dese 2 dagen" become one entry dated by the first day; the text of 1674-12-20 is cut off from the 19th
(scans 4, 8, 9, 10, 13, 45, read from the manuscript). Run after ingest.py and merge_quiet.py, before load_db.py; can be run again."""
import json, re, sys, datetime as dt
sys.stdout.reconfigure(encoding="utf-8")
P = "C:/NTH/dejima-dagregisters-pipeline/data/02_parsed_entries/inv088.json"
E = json.load(open(P, encoding="utf-8"))
DAYS = ["maendagh", "dijnsdagh", "woensdagh", "donderdagh", "vrijdagh", "saterdagh", "sondagh"]
D = {e["date"]: e for e in E if e["date"]}
name = lambda d: "%d: d:o %s" % (d.day, DAYS[d.weekday()])
span = lambda a, b: [dt.date.fromisoformat(a) + dt.timedelta(k) for k in range((dt.date.fromisoformat(b) - dt.date.fromisoformat(a)).days + 1)]
e = D.get("1674-12-19")
if e and "1674-12-20" not in D:
    k = next(k for k, l in enumerate(e["lines"]) if "donderdagh" in l["t"])
    new = {**e, "entry_id": "inv088_s0009_00", "date": "1674-12-20", "scan_start": 9, "lines": [{**e["lines"][k], "t": "donderdagh. 20: d:o"}] + e["lines"][k + 1:]}
    e["lines"], e["scan_end"] = e["lines"][:k], 8
    E.insert(E.index(e) + 1, new)
    D["1674-12-20"] = new
B = "1674-11-01 1674-11-03,1674-11-27 1674-11-28,1674-12-01 1674-12-03,1674-12-09 1674-12-10,1674-12-18 1674-12-19,1674-12-29 1674-12-30,1675-01-23 1675-01-25,1675-01-28 1675-01-29"
A = "1674-12-25 1674-12-26,1675-01-08 1675-01-09,1675-02-20 1675-02-21,1675-05-17 1675-05-18,1675-08-09 1675-08-12,1675-10-22 1675-10-24"
for kind, G in (("B", B), ("A", A)):
    for g in G.split(","):
        a, b = g.split()
        days = span(a, b)
        R = [D[str(d)] for d in days if str(d) in D and D[str(d)] in E]
        if not R or len(R[0]["lines"]) > 1 and ", " in R[0]["lines"][0]["t"] and R[0]["lines"][0]["t"].startswith(name(days[0])) and len(R) == 1:
            print("skip", g); continue
        f, l = R[0], R[-1]
        l0 = {**f["lines"][0], "m": False}
        if kind == "B":
            lines = [{**l0, "t": ", ".join(map(name, days))}, {**l0, "t": "Niets."}]
        else:
            lines = [{**l0, "t": ", ".join(map(name, days[:-1]))}] + l["lines"]
        f.update(lines=lines, date=a, scan_end=l["scan_end"])
        for r in R[1:]:
            E.remove(r)
        print(kind, a, b, len(R), "|", " / ".join(x["t"] for x in lines)[:160])
if "1675-05-26" in D and D["1675-05-26"] in E:  # two braces, scans 25 and 26
    a, b, c = D["1675-05-20"], D["1675-05-26"], D["1675-05-27"]
    l0 = a["lines"][0]
    a.update(scan_end=25, lines=[{**l0, "t": ", ".join(map(name, span("1675-05-20", "1675-05-23")))}, {**l0, "t": "niet besonders voorgevallen."}])
    l0 = b["lines"][0]
    b.update(date="1675-05-24", scan_end=26, lines=[{**l0, "t": ", ".join(map(name, span("1675-05-24", "1675-05-28")))}, {**l0, "t": "In alle dese dagen en is niets voorgevallen."}])
    E.remove(c)
json.dump(E, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(E))
