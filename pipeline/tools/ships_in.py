import re,collections,sys
sys.path.insert(0,"C:/NTH/dejima-dagregisters-pipeline/src")
from common import db
import qa_validator as q
c=collections.Counter(); ex={}; pe=collections.Counter(); pex={}
for e in db().execute("SELECT normalized_date d,corrected_dutch t FROM entries WHERE corrected_dutch is not null AND inv_nr=?",(sys.argv[1],)):
    t=re.sub(r"\s+"," ",e["t"])
    for m in re.finditer(r"(?i)\b(?:jacht|jachje|jachten|f+l[uij]+t\w*|fluijtje|schip|scheepje|g\w*al[ij]+oot\w*|bodems?|pinas)\s+(?:genaemt\s+)?((?:(?:d['e]n?|'?t|te)\s+)?[a-zA-Z']+(?:\s+[a-zA-Z']+)?)",t):
        k=m[1].lower(); c[k]+=1; ex.setdefault(k,(e["d"],t[max(0,m.start()-15):m.end()+20]))
    for m in re.finditer(r"\b(?:S[:=„]?r|d'?\s?E:?|Coopman|schipper|adsistent|assistent|Chirurgijn|stierman|meester|boeckhouder|heer|Sr)\.?:?\s+([A-Z][a-zë]+(?:\s+(?:van\s+|der\s+|de\s+)?[A-Z][a-z]+z?)?)",t):
        pe[m[1]]+=1; pex.setdefault(m[1],e["d"])
stop=re.compile(r"^(en|is|met|van|in|op|dat|die|te |niet|om|soo|zoo|aan|was|hebben|had|voor|alhier|des|door|naer|naar|uijt|deser|dese|souden|weder|ende|of|oock|quam|comt|wiert|gaan|aen|noch|heden|wel|vaeren|geladen|als|dan|souw)\b")
print([(k,n,ex[k]) for k,n in c.most_common(400) if not stop.match(k)][:75])
print([(k,n,pex[k]) for k,n in pe.most_common(60) if not any(x[0].search(k) for x in q.TERMS)])
