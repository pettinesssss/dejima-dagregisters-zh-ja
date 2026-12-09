"""running heads of every scan (first lines at the top: year, month, folio). usage: python tools/heads.py 111 [from-to] [height 0.2]"""
import sys,re
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8"); v=sys.argv[1]; a,b=map(int,(sys.argv[2] if len(sys.argv)>2 else "1-999").split("-")); h=float(sys.argv[3]) if len(sys.argv)>3 else .17
for i,f in enumerate(sorted(Path("C:/NTH/dejima-dagregisters-pipeline/data/01_raw_htr/inv"+v).glob("*.xml")),1):
    if not a<=i<=b: continue
    x=f.read_text(encoding="utf-8"); W=int(re.search(r'imageWidth="(\d+)"',x)[1]); H=int(re.search(r'imageHeight="(\d+)"',x)[1]); L=[]
    for m in re.finditer(r"<TextLine.*?</TextLine>",x,re.S):
        P=[tuple(map(int,p.split(","))) for p in re.search(r'<Coords points="([^"]+)"',m[0])[1].split()]; u=re.findall(r"<Unicode>(.*?)</Unicode>",m[0],re.S)
        L.append((min(p[1] for p in P)/H,min(p[0] for p in P)/W,u[-1] if u else ""))
    T=sorted(l for l in L if l[0]<h); print(i,len(L),"|"," ¦ ".join(l[2][:26] for l in T if l[1]<.5),"||"," ¦ ".join(l[2][:26] for l in T if l[1]>=.5))
