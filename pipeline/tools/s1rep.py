import json,re,collections,sys
sys.path.insert(0,"C:/NTH/dejima-dagregisters-pipeline/src")
from common import db
import qa_validator as q
inv=sys.argv[1]
R=[dict(r) for r in db().execute("SELECT * FROM entries WHERE inv_nr=? ORDER BY seq",(inv,))]
print(collections.Counter(r["status"] for r in R),"corr",sum(len(json.loads(r["corrections"] or "[]")) for r in R),"unm",sum(len(json.loads(r["unmatched"] or "[]")) for r in R),"ill",sum(len(json.loads(r["illegible"] or "[]")) for r in R),collections.Counter(r["htr_quality_score"] for r in R))
print("date mismatch",[(r["entry_id"],r["normalized_date"],r["model_date"]) for r in R if r["type"]=="day" and r["model_date"] and r["normalized_date"]!=r["model_date"]])
for r in R:
    for c in json.loads(r["corrections"] or "[]"):
        if re.findall(r"\d",c["from"])!=re.findall(r"\d",c["to"]): print("NUM",r["normalized_date"],c["from"],"->",c["to"],"|",c["reason"][:50])
P=collections.defaultdict(list)
skip=re.compile(r"(?i)^(de |den |een |'s |s |des )?(gouverneur|stadt|stads|tolck|tael|bong|bonj|burge|ottona|coop|japan|regent|secret|raets|keijs|dien|wacht|schrijv|casere|doct|heer|huijs)")
for r in R:
    for p in json.loads(r["persons"] or "[]"):
        if any(t[0].search(p["as_written"]) for t in q.TERMS) or skip.match(p["as_written"]): continue
        k=re.sub(r"[^a-z ]","",re.sub(r"(?i)\s*(d[:=„'. ]*[osr]?[:.']?|s[=:]?a|s[=:.]r|donne|samma|samia|sama)\s*$","",p["as_written"].lower())).strip()
        P[k].append((r["normalized_date"] or r["entry_id"],p["role"]))
print("not in glossary:",len(P))
for k,v in sorted(P.items()): print(k,"|%d|"%len(v),v[0][0][2:],v[0][1][:60])
