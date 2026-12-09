"""Volume 83, 1670-01-18: the governor's questions stand in the left column, the answers right of them (read from the manuscript, scan 12).
Run after ingest.py and before load_db.py: puts every answer behind its question."""
import json
P = "C:/NTH/dejima-dagregisters-pipeline/data/02_parsed_entries/inv083.json"
E = json.load(open(P, encoding="utf-8"))
e = next(x for x in E if x["date"] == "1670-01-18")
L = e["lines"]
if not any(l["t"].startswith("Vrage:") for l in L):
    def take(start):
        k = next(k for k, l in enumerate(L) if l["t"].startswith(start))
        l = L.pop(k)
        return {**l, "m": False}
    a1 = [take("den beantwoort"), take("het niet")]
    q2 = take("wie voor tweede")
    a2 = [take(x) for x in ("hierop zeijdenwe", "Putmans door", "gesonden, en dewijle", "dat de tweede persoon", "werden verand", "oock vtrouwden", "comen Stonde", "met behagen", "ick weet niet")]
    a3 = [take("antw=t wij weeten")]
    a4 = [take("anno„ wij geene")]
    q4b = take("ester op batavia")
    a4 += [take("noyt hadden")]
    q4c = take("nederlands waren die")
    a4 += [take(x) for x in ("maer wel dater", "en boozemon", "conden")]
    q5 = [take("ofser wel")]
    a5 = [take("antwt dat het")]
    q5 += [take("die javans conden")]
    a5 += [take("vtrouden datter"), take("te vinden weesen")]
    q1 = [take("wat voor opperhooft"), take("staat te comen")]
    q3 = [take("hoe veel scheepen"), take("Jaer zullen")]
    q4 = [q4b, take("ofte int vaderlamt"), q4c, take("wesen en schrijven")]
    q5 += [take("schrijven")]
    out = []
    for q, a in ((q1, a1), ([{**q2, "t": q2["t"] + " comen"}], a2), (q3, a3), (q4, a4), (q5, a5)):
        q[0] = {**q[0], "t": "Vrage: " + q[0]["t"]}
        a[0] = {**a[0], "t": "Antwoort: " + a[0]["t"]}
        out += q + a
    k = next(k for k, l in enumerate(L) if l["t"].startswith("poincten")) + 1
    L[k:k] = out
    json.dump(E, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for l in L:
    print(l["t"])
