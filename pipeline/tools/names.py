"""Japanese persons found by stage 1 that the glossary does not know yet, grouped by similar spelling, with the nearest known name. usage: names.py 090 [091 ...] [auto]"""
import json, os, re, sys, collections
sys.path.insert(0, "C:/NTH/dejima-dagregisters-pipeline/src"); sys.stdout.reconfigure(encoding="utf-8")
from difflib import SequenceMatcher
from common import db, glossary
K = lambda t: re.sub(r"[^a-z]", "", re.sub(r"(donn?e?|samm?a|s[ae]m|mond?e?)$", "", re.sub(r"[^a-z]", "", t.lower().replace("ij", "i").replace("y", "i").replace("z", "s").replace("ck", "k").replace("c", "k").replace("w", "u").replace("v", "u").replace("j", "i"))))
G = {}
for a, z, j, n in glossary():
    for x in re.sub(r"[`※]", "", a).split("/"):
        if len(K(x)) > 2: G.setdefault(K(x), (x.strip(), z))
C = collections.OrderedDict(); vols = [a for a in sys.argv[1:] if a.isdigit()]
for r in db().execute("select normalized_date d, persons p from entries where inv_nr in (%s) order by inv_nr, seq" % ",".join("?" * len(vols)), vols):
    for p in json.loads(r["p"] or "[]"):
        w = re.sub(r"\s+", " ", p["as_written"]).strip(); k = K(w)
        if not k or k in G or any(len(g) > 4 and g == k[:len(g)] for g in ()): continue
        C.setdefault(k, {"w": collections.Counter(), "r": [], "d": []}); C[k]["w"][w] += 1; C[k]["r"].append(p["role"]); C[k]["d"].append(r["d"])
used, V, done, L = set(), {}, [], []
AUTO = "auto" in sys.argv; sys.argv = [a for a in sys.argv if a != "auto"]  # close spellings go into terms_NNN.json unasked
GEN = re.compile(r"(?i)^\W*(?:d\W|de |den |het |'?t |h\W{0,2}r |h. r )*(?:nieuwe |opper|onder|sta[dt]t?s[. ]+|4[. ]+|3[. ]+|nangasaw+ )*(?:g?ouvern|gouv|tolcq?|tolk|burgerm|bong|bonj|banj|ottena|ottona|otona|secret|secrt|wijckm|keijser|keizer|comm?iss|gro+t.{0,2}[rl]e|coo?per|wij[ck]+|onsen|compradoo|soon|kenni|kanni|lack|huis|huij|casero|cassero|oppergel|ge?weken|gewesen|vertrocken|waart|camph|rijcx|rijx|raad|raat|dienaar|coulij|huijswaart|doctor|chines|japan|coopl)")
for k in sorted(C, key=lambda k: -len(C[k]["d"])):
    if k in used: continue
    grp = [k] + [q for q in C if q not in used and q != k and SequenceMatcher(None, k, q).ratio() > 0.78]; used.update(grp)
    near = sorted(((SequenceMatcher(None, k, g).ratio(), g) for g in G), reverse=True)[:2]
    n = sum(len(C[q]["d"]) for q in grp); left = []
    for q in grp:
        r, g = max((SequenceMatcher(None, q, g).ratio(), g) for g in G)
        if r >= 0.85 and len(q) >= 5 and q[0] == g[0] and AUTO and SequenceMatcher(None, next(iter(C[q]["w"])).lower(), G[g][0].lower()).ratio() > 0.72: V.setdefault(G[g][0], []).extend(w for w in C[q]["w"]); done.append("%s=%s" % (next(iter(C[q]["w"])), G[g][1]))
        else: left.append(q)
    if not left or GEN.search(next(iter(C[left[0]]["w"]))): continue
    L.append("%d× %s | %s | %s" % (n, "; ".join(w for q in left for w in list(C[q]["w"])[:3]), " ".join("≈%s=%s" % (G[g][0], G[g][1][:8]) for r, g in near[:1] if r > 0.7),
                               " ‖ ".join("%s %s" % ((C[q]["d"][0] or "")[5:], C[q]["r"][0][:30 if n > 1 else 18]) for q in left[:2])))
print("AUTO", "; ".join(done)); print("\n".join(L))
if AUTO:
    P = "C:/NTH/dejima-dagregisters-pipeline/data/04_reference/terms_%s.json" % sys.argv[1]
    J = json.load(open(P, encoding="utf-8")) if os.path.exists(P) else {"variants": {}, "persons": [], "places": []}
    for a, b in V.items(): J["variants"][a] = sorted(set(J["variants"].get(a, []) + b))
    json.dump(J, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
