"""Volume 85: days joined by a brace beside "niets voorgevallen" become one entry dated by the first day; the first day is cut off the title page.
Run after ingest.py, before load_db.py (reads of scans 3, 9, 26 and 30)."""
import json, re
P = "C:/NTH/dejima-dagregisters-pipeline/data/02_parsed_entries/inv085.json"
E = json.load(open(P, encoding="utf-8"))
body = lambda e: [l for l in e["lines"] if not l["m"]]
if E[0]["type"] == "title" and E[1]["date"] == "1671-10-23":
    t = E[0]
    k = next(k for k, l in enumerate(t["lines"]) if l["t"].startswith("donderdagh"))
    day = {**t, "entry_id": "inv085_s0003_02", "type": "day", "date": "1671-10-22", "date_conf": "high", "scan_end": 4,
           "lines": t["lines"][k:k + 1] + [l for l in t["lines"][k + 1:] if not l["m"]] + [l for l in t["lines"] if l["m"] and not l["t"].startswith("A=o 1671")]}
    t["lines"], t["scan_end"] = [l for l in t["lines"][:k] if not l["m"]], 3
    E.insert(1, day)
BY = {e["date"]: e for e in E if e["date"]}
for d, start in (("1672-02-01", "Maendagh 1:"), ("1672-03-15", "dijnsdagh 15:"), ("1672-03-15", "so"), ("1672-05-16", "dijnsdagh. 17:"), ("1672-11-10", "donderdagh 10"), ("1672-11-10", "en"),
                 ("1672-01-31", "Febr:"), ("1671-11-30", "Dijrsdagh")):  # catchwords
    k = next((k for k, l in enumerate(BY[d]["lines"]) if l["t"].startswith(start) and len(l["t"]) < 16), None)
    if k is not None:
        BY[d]["lines"].pop(k)
for l in BY["1672-04-28"]["lines"]:  # the end of the sentence was read together with the summary beside it
    if l["m"] and l["t"].endswith("de revier leggende."):
        l["t"] = "vertrecken uijt osacca"
        BY["1672-04-28"]["lines"].insert(1, {**l, "t": "de revier leggende.", "m": False})
        break
for e in E:  # loose ends of a brace or of the next "d:o" read as a line of their own
    while len(body(e)) > 1 and re.fullmatch(r"\W*(?:[1-9]?d\W?[eo]o?|de|te|so|no|ge|o|en|do)\W*", body(e)[-1]["t"], re.I) and print("loose end", e["date"], body(e)[-1]["t"]) is None:
        e["lines"].remove(body(e)[-1])
NIETS = re.compile(r"\W*(?:o\s)?\W*nie(?:t|ts)\b.{0,40}(?:ge?passeert|gepasseert|gevallen)\W*", re.I)
def empty(e):
    if e["type"] != "day" or any(l["m"] for l in e["lines"]):
        return None
    t = " ".join(l["t"] for l in body(e))
    m = re.search(r"\bniet", t)
    head, rest = (t[:m.start()], t[m.start():]) if m else (t, "")
    return (head, rest) if len(re.sub(r"[\W\d]", "", head)) < 16 and (not rest or NIETS.fullmatch(rest)) else None
out, run = [], []
def flush():
    if len(run) > 1 and any(not empty(e)[1] for e in run):
        a = run[0]
        rest = max((empty(e)[1] for e in run), key=len)
        l0 = a["lines"][0]
        heads = ", ".join(re.sub(r"[\s(,„]+$", "", empty(e)[0]) for e in run)
        a["lines"] = [{**l0, "t": heads}] + ([{**l0, "t": rest}] if rest else [])
        a["scan_end"] = run[-1]["scan_end"]
        print("brace", a["date"], run[-1]["date"], heads, "|", rest)
        out.append(a)
    else:
        out.extend(run)
    run.clear()
for e in E:
    if empty(e):
        run.append(e)
    else:
        flush()
        out.append(e)
flush()
D = {e["date"]: e for e in out if e["date"]}  # two braces with more beside them than "nothing happened" (scans 19, 36)
for days, heads, start in ((["1672-02-26", "1672-02-27", "1672-02-28"], "Vrijdagh 26: d=o, Saterdagh 27: d=o, Sondagh 28: d=o, Maendagh 29: d=o", "leggen voor"),
                           (["1672-08-24", "1672-08-25"], "Woonsdagh 24: d=o, Donderdagh 25: d=o", "niet voorgevallen")):
    if days[1] in D:
        l = next(l for d in days for l in D[d]["lines"] if start in l["t"])
        D[days[0]]["lines"] = [{**l, "t": heads}, {**l, "t": l["t"][l["t"].index(start):]}]
        for d in days[1:]:
            out.remove(D[d])
json.dump(out, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(E), "->", len(out), "still without text:", [(e["date"], body(e)[0]["t"]) for e in out if empty(e) and not empty(e)[1]])
