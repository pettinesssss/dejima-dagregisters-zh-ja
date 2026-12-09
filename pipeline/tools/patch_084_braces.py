"""Volume 84: several dates joined by a brace beside one note (scans 9 and 24, read from the manuscript). Run after ingest.py, before load_db.py."""
import json
P = "C:/NTH/dejima-dagregisters-pipeline/data/02_parsed_entries/inv084.json"
E = json.load(open(P, encoding="utf-8"))
D = {e["date"]: e for e in E if e["date"]}
def brace(days, heads, body):
    a = D[days[0]]
    if len(a["lines"]) and a["lines"][0]["t"] == heads:
        return
    pool = [l for d in days for l in D[d]["lines"]]
    out = [{**pool[0], "t": heads}]
    for b in body:
        l = next(l for l in pool if b in l["t"])
        out.append({**l, "t": l["t"][l["t"].index(b):]})
    a["lines"] = out
    a["scan_end"] = D[days[-1]]["scan_end"]
    for d in days[1:]:
        E.remove(D[d])
x = D["1670-12-10"]["lines"]
for l in x:
    if l["t"].endswith("bleeven noch"):
        l["t"] = l["t"].split(":")[0] + ":"
        D["1670-12-11"]["lines"].insert(0, {**l, "t": "de 4 leste vertrockene joncken bleeven noch"})
k = next((k for k, l in enumerate(x) if l["t"] == "scheep"), None)  # written above the line: "by haer scheen fondament"
if k is not None:
    x.pop(k)
brace(["1670-12-11", "1670-12-12", "1670-12-13"], "donderdach 11e d=o, Vrijdach 12 d=o, Zaterdach 13 d=o",
      ["de 4 leste", "soo alleggen", "uijt en konde", "het houtweer", "isser niets", "den Noorden", "vermenght", "nieuwe maene", "naer gewoonte"])
brace(["1671-02-21", "1671-02-22", "1671-02-23", "1671-02-24"], "Saterdach 21=e d=o, sondach 22=e, maendach 23=e, dingsdach 24=e d=o",
      ["deser dagen niets", "kitsieseijmon mij", "vast gereesolveert", "vangen, waer", "na Gounemondonne", "28e deser", "spoedigh doendeln", "int believen", "om zulckx", "blijvens quam", "Gouvern=r den Laetsten", "hadt geordineert", "of son quats"])
json.dump(E, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for d in ("1670-12-10", "1670-12-11", "1671-02-21"):
    print(d, *[l["t"] for l in D[d]["lines"]][-14:], sep="\n   ")
