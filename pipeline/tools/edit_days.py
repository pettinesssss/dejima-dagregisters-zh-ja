"""Corrections of the day split, read by eye, kept in config/edit_days.json. Run after ingest.py (and first_day.py, merge_quiet.py), before load_db.py; run it on a fresh ingest.
usage: edit_days.py 090            apply
       edit_days.py 090 show 1676-11-17 [1676-11-24]    print the numbered lines of those entries
operations (in order):  ["join","1676-11-17","1676-11-24"]       lines of the second day go behind the first, the second disappears
                        ["split","1677-08-17","1d=o d=o woon","1677-08-18"]   from the line that starts like this (main text) on it is a new day
                        ["date","1676-12-03","1676-12-01"]       other date
                        ["drop","1677-04-15","17 do."]           line away      ["line","date","old start of line","new line"]
                        ["title","1677-01-01"]                   not a day: front matter without date"""
import json, re, sys
sys.stdout.reconfigure(encoding="utf-8")
R = "C:/NTH/dejima-dagregisters-pipeline/"
P = R + "data/02_parsed_entries/inv%s.json" % sys.argv[1]
E = json.load(open(P, encoding="utf-8"))
F = lambda d: next(e for e in E if d in (e["date"], e["entry_id"]))
if "show" in sys.argv:
    for d in sys.argv[3:]:
        e = F(d); print("==", e["entry_id"], e["date"])
        for k, l in enumerate(e["lines"]): print(k, l["s"], "M" if l["m"] else " ", l["t"])
    sys.exit()
for op in json.load(open(R + "config/edit_days.json", encoding="utf-8")).get(sys.argv[1], []):
    try:
        o, e = op[0], F(op[1])
        at = lambda t: next(k for k, l in enumerate(e["lines"]) if l["t"].startswith(t))
        if o == "join":
            b = F(op[2]); L = e["lines"] + b["lines"]; e["lines"] = [l for l in L if not l["m"]] + [l for l in L if l["m"]]
            e["scan_end"] = max(e["scan_end"], b["scan_end"]); E.remove(b)
        elif o == "split":
            k = at(op[2]); m = [l for l in e["lines"] if l["m"]]; a = [l for l in e["lines"][:k] if not l["m"]]; b = [l for l in e["lines"][k:] if not l["m"]]
            s = b[0]["s"]; ids = {x["entry_id"] for x in E}; n = next(i for i in range(1, 99) if "inv%s_s%04d_%02d" % (sys.argv[1], s, i) not in ids)
            # notes: those of later scans go with the new day; on the same scan they stay (no height is kept)
            mb = [l for l in m if l["s"] > s or (l["s"] == s and not any(x["s"] == s for x in a))]
            E.insert(E.index(e) + 1, {**e, "entry_id": "inv%s_s%04d_%02d" % (sys.argv[1], s, n), "date": op[3], "date_conf": "eye", "type": "day", "scan_start": s, "scan_end": e["scan_end"],
                                      "image_url": re.sub(r"\d{4}$", "%04d" % s, e["image_url"]), "lines": b + mb})
            e["lines"] = a + [l for l in m if l not in mb]; e["scan_end"] = s
        elif o == "date": e["date"] = op[2]
        elif o == "drop": e["lines"].pop(at(op[2]))
        elif o == "line": e["lines"][at(op[2])]["t"] = op[3]
        elif o == "title": e["date"], e["type"] = None, "title"
        print("ok", op)
    except StopIteration:
        print("NOT FOUND", op)
json.dump(E, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
ids = [e["entry_id"] for e in E]; ds = [e["date"] for e in E if e["date"]]
print(len(E), "ids unique", len(ids) == len(set(ids)), "dates rising", ds == sorted(set(ds)), [b for a, b in zip(ds, ds[1:]) if b <= a])
