import sys,glob
sys.path.insert(0,"C:/NTH/dejima-dagregisters-pipeline/src")
sys.stdout.reconfigure(encoding="utf-8")
from layout import *
inv=sys.argv[1]; step=int(sys.argv[2]) if len(sys.argv)>2 else 1
F=sorted(glob.glob("C:/NTH/dejima-dagregisters-pipeline/data/01_raw_htr/inv%s/*.xml"%inv))
for x in F:
    W,H,L=parse(x); n=int(x[-8:-4])
    if n%step and 6<n<len(F)-9: continue
    g=gutter(W,L) if W>H else W; S=split_cross(L,g,W) if W>H else L
    for side in (0,1):
        P=[l for l in S if ((l["x0"]+l["x1"])/2>=g)==bool(side)]
        big=[l for l in P if l["x1"]-l["x0"]>0.2*W]
        if not P: continue
        xs=sorted(l["x0"] for l in big) or [0]; m=xs[len(xs)//2]
        P.sort(key=lambda l:l["y"])
        print(n,side,len(P),"m%.2f"%(m/W),"|",[l["t"][:24] for l in P if l["y"]<0.09*H][:3],"||"," / ".join(l["t"][:19] for l in P if l["x0"]<m-0.012*W and l["y"]>0.085*H)[:260])
