"""Number columns side by side at readable size.  usage: cols.py 171 41L 41R 42L 42R 43L 43R [x0 width, fractions of the page side, default .17 .42] -> data/look/cols.jpg"""
import sys
from PIL import Image
v=sys.argv[1]; P=[a for a in sys.argv[2:] if a[-1] in "LR"]; q=[float(a) for a in sys.argv[2:] if a[-1] not in "LR"] or [.17,.42]; T=[]
for a in P:
    im=Image.open(f"//wsl.localhost/Ubuntu-24.04/home/USER/nth-htr/work/inv{v}_full/NL-HaNA_1.04.21_{v}_{int(a[:-1]):04d}.jpg"); W,H=im.size; o=0 if a[-1]=="L" else .5
    c=im.crop((int((o+q[0]*.95+.02)*W) if o==0 else int((.5+q[0]*.95-.01)*W),int(.06*H),int((o+q[0]+q[1]*.55)*W),int(.95*H))); c=c.resize((int(c.width*1400/c.height),1400)); T.append(c)
w=sum(c.width for c in T); o=Image.new("RGB",(w,1400)); x=0
for c in T: o.paste(c,(x,0)); x+=c.width
o.save("C:/NTH/dejima-dagregisters-pipeline/data/look/cols.jpg"); print(o.size)
