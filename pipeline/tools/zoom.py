"""Zoomed bits of scans under each other.  usage: zoom.py 175 35R:.22-.30 36L:.14-.2 ... [x0 x1 of the page side, default .18 .85] -> data/look/zoom.jpg"""
import sys
from PIL import Image
v=sys.argv[1]; P=[a for a in sys.argv[2:] if ":" in a]; q=[float(a) for a in sys.argv[2:] if ":" not in a] or [.18,.85]; T=[]
for a in P:
    p,r=a.split(":"); y0,y1=map(float,r.split("-")); im=Image.open(f"//wsl.localhost/Ubuntu-24.04/home/USER/nth-htr/work/inv{v}_full/NL-HaNA_1.04.21_{v}_{int(p[:-1]):04d}.jpg"); W,H=im.size; o=0 if p[-1]=="L" else .5
    c=im.crop((int((o+q[0]/2)*W),int(y0*H),int((o+q[1]/2)*W),int(y1*H))); T.append(c.resize((1100,int(c.height*1100/c.width))))
n=max(1,len(T)//2+len(T)%2) if len(T)>3 else len(T); C=[T[:n],T[n:]]; h=max(sum(c.height+8 for c in k) for k in C); o=Image.new("RGB",(1100*(2 if C[1] else 1),h),"red")
for i,k in enumerate(C):
    y=0
    for c in k: o.paste(c,(i*1100,y)); y+=c.height+8
o.save("C:/NTH/dejima-dagregisters-pipeline/data/look/zoom.jpg"); print(o.size)
