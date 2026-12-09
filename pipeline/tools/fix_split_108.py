"""Volume 108: between 1695-05-06 and 1695-06-07 the day split was wrong, because the log kept on Deshima during the court journey (27 Feb - 21 May) stands inside the diary after 22 May.
Cuts the stretch again at the headings below; run once after split.sh 108. The ids of the log entries go to config/absence_log.json (build_exports.py marks them)."""
import json, re, sys
sys.stdout.reconfigure(encoding="utf-8")
R = "C:/NTH/dejima-dagregisters-pipeline/"; P = R + "data/02_parsed_entries/inv108.json"; E = json.load(open(P, encoding="utf-8"))
A = next(i for i, e in enumerate(E) if e["date"] == "1695-05-06"); B = next(i for i, e in enumerate(E) if e["date"] == "1695-06-15")
H = "05-06 Vrijdagh. 6|05-07 Saturdagh. 7|05-08 Sondagh. 8|05-09 Maandagh. 9|05-10 Dingsdagh. 10|05-11 woensdagh. 11|05-12 Donderdagh. 12|05-13 Vrijdagh. 13|05-14 Saturdagh. 14|05-15 15. e|05-16 Maandagh. 16|05-17 Dingsdagh. 17|05-18 Woensdagh. 18|05-19 Donderdagh. 19|05-20 vrijdagh. 20|05-21 Saturdagh. 21|05-22 Sondagh. 22".split("|")
G = "02-27 Dagelijkse aantekening|02-28 28. e|03-01 P=mo|03-04 4. e|03-08 8. e|03-09 9.:e|03-10 10. e|03-12 12. e|03-13 13. e|03-16 16:e|03-18 18. e|03-20 20. e|03-22 22.:e|03-23 23. e|03-28 28:e|03-29 29:e|04-04 4. e|04-10 10. e|04-20 20:e|04-25 25.:e|04-29 29. e|04-30 30. e|05-02 2e.|05-03 3. e|05-04 4e.|05-05 5: e|05-06 6. e|05-08 8e.|05-09 9e.|05-12 12. e|05-14 14:e|05-15 15:e|05-16 16:e|05-17 17. e|05-18 18e|05-21 21:e".split("|")
K = "05-23 Maandagh. 23|05-24 Dingsdagh. 24|05-25 Woensdagh. 25|05-26 Donderdagh. 26|05-27 Vrijdagh. 27|05-28 Saturdagh. 28|05-29 Sondagh. 29|05-30 Maandagh. 30|05-31 Dingsdagh. 31|06-01 Woensdagh. Niets|06-02 2e Dito|06-03 3 e Dito|06-04 Saturdagh. 4|06-05 Sondagh. 5|06-06 Maandagh. 6|06-07 Dingsdagh. 7".split("|")
todo = [(h.split(" ", 1), n) for L, n in ((H, 0), (G, 1), (K, 0)) for h in L]
main = [(l, i) for i in range(A, B) for l in E[i]["lines"] if not l["m"]]; notes = [(l, i) for i in range(A, B) for l in E[i]["lines"] if l["m"]]
new, k = [], 0
for l, i in main:
    if k < len(todo) and l["t"].startswith(todo[k][0][1]): new.append({"d": "1695-" + todo[k][0][0], "log": todo[k][1], "L": [], "src": set()}); k += 1
    new[-1]["L"].append(l); new[-1]["src"].add(i)
assert k == len(todo), todo[k]
for l, i in notes:
    C = [n for n in new if i in n["src"] and any(x["s"] == l["s"] for x in n["L"])] or [n for n in new if any(x["s"] == l["s"] for x in n["L"])] or [new[-1]]
    C[0]["L"].append(l)
ids = {e["entry_id"] for e in E[:A] + E[B:]}; out, log = [], []
for n in new:
    s = n["L"][0]["s"]; c = next(i for i in range(1, 99) if "inv108_s%04d_%02d" % (s, i) not in ids); d = "inv108_s%04d_%02d" % (s, c); ids.add(d)
    out.append({**E[A], "entry_id": d, "date": n["d"], "date_conf": "eye", "type": "day", "scan_start": s, "scan_end": max(l["s"] for l in n["L"]), "image_url": re.sub(r"\d{4}$", "%04d" % s, E[A]["image_url"]), "lines": n["L"]})
    if n["log"]: log.append(d)
    print(n["d"], "LOG" if n["log"] else "   ", s, len(n["L"]), n["L"][0]["t"][:50])
E[A:B] = out; json.dump(E, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
Q = R + "config/absence_log.json"
try: o = json.load(open(Q, encoding="utf-8"))
except FileNotFoundError: o = {}
o["108"] = log; json.dump(o, open(Q, "w", encoding="utf-8"), indent=1)
