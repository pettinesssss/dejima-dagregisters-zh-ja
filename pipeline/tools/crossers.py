"""Lines where a note in the margin was joined to the text line at its height. usage: crossers.py 081"""
import sys,glob
sys.path.insert(0,"C:/NTH/dejima-dagregisters-pipeline/src")
sys.stdout.reconfigure(encoding="utf-8")
from layout import *
for x in sorted(glob.glob("C:/NTH/dejima-dagregisters-pipeline/data/01_raw_htr/inv%s/*.xml"%sys.argv[1])):
    W,H,L=parse(x); g=gutter(W,L); S=split_cross(L,g,W)
    for side in (0,1):
        P=[l for l in S if ((l["x0"]+l["x1"])/2>=g)==bool(side)]
        big=sorted(l["x0"] for l in P if l["x1"]-l["x0"]>0.2*W)
        if len(big)<8: continue
        m=big[len(big)*6//10]
        for l in sorted(P,key=lambda l:l["y"]):
            if l["x0"]<m-0.045*W and l["x1"]>m+0.1*W and l["y"]>0.086*H:
                c=int(len(l["t"])*(m-l["x0"])/(l["x1"]-l["x0"])); print(int(x[-8:-4]),side,"%.2f"%(l["y"]/H),"|",l["t"][:c],"^",l["t"][c:])
