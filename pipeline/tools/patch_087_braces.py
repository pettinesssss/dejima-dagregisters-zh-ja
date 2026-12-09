"""Volume 87: several days joined by a brace beside one longer note (scans 18, 47, 58, read from the manuscript). Run after ingest.py and merge_quiet.py, before load_db.py; can be run again."""
import json, re, sys, datetime as dt
sys.stdout.reconfigure(encoding="utf-8")
P = "C:/NTH/dejima-dagregisters-pipeline/data/02_parsed_entries/inv087.json"
E = json.load(open(P, encoding="utf-8"))
DAYS = ["maendagh", "dijnsdagh", "woensdagh", "donderdagh", "vrijdagh", "saterdagh", "sondagh"]
D = {e["date"]: e for e in E if e["date"]}
DATE = re.compile(r"^\W*(?:\d{1,2}[\W_]*)?(?:maa?n|me?a?en|din|dyn|dij|woo?n|don|vrij|sat|son)\w*da[gc]h\W*", re.I)
for a, b in (("1674-03-01", "1674-03-09"), ("1674-03-12", "1674-03-16"), ("1674-03-22", "1674-03-23"), ("1674-08-06", "1674-08-08"), ("1674-09-28", "1674-09-29")):
    x, y = dt.date.fromisoformat(a), dt.date.fromisoformat(b)
    days = [x + dt.timedelta(k) for k in range((y - x).days + 1)]
    if a not in D or len([d for d in days if str(d) in D]) < 2:
        print("skip", a); continue
    e, text = D[a], []
    for d in days:
        if str(d) in D:
            for k, l in enumerate(D[str(d)]["lines"]):
                t = DATE.sub("", l["t"]) if k == 0 else l["t"]
                if t.strip(" .-—)"):
                    text.append({**l, "t": t})
            if str(d) != a:
                E.remove(D[str(d)])
    if a == "1674-03-01" and D["1674-02-28"]["lines"][-1]["t"].startswith("dese dagen"):
        text.insert(0, D["1674-02-28"]["lines"].pop())
    e["lines"] = [{**e["lines"][0], "t": ", ".join("%d: %s" % (d.day, DAYS[d.weekday()]) for d in days)}] + sorted(text, key=lambda l: l["m"])
    print(a, b, "|", " / ".join(l["t"] for l in e["lines"]))
L = D["1674-02-22"]["lines"]
D["1674-02-22"]["lines"] = [l for l in L if not re.match(r"Iapan op|Februarij 23", l["t"])]
for e in E:
    if e["type"] == "day":
        e["lines"] = [l for k, l in enumerate(e["lines"]) if not k or not re.fullmatch("[^A-Za-z0-9]*A[^A-Za-z0-9]{0,3}o?[^A-Za-z0-9]*16[0-9][0-9][^A-Za-z0-9]*|.*apan Paele Stadt.*", l["t"])]
json.dump(E, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(E))
