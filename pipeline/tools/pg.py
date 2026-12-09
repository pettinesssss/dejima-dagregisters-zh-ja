"""Parts of pages under each other.  usage: pg.py 177 45R:.68-.98 50L:.05-.4 [scale .5] -> data/look/pg.jpg (PG_OUT=path: elsewhere, for a second session; Claude 2026-12-06) (from 4 parts on in two columns)"""
import sys
from PIL import Image
v=sys.argv[1]; A=[a for a in sys.argv[2:] if ':' in a]; s=[float(a) for a in sys.argv[2:] if ':' not in a] or [.5]; T=[]
for a in A:
    p,r=a.split(':'); y0,y1=map(float,r.split('-')); im=Image.open(f'//wsl.localhost/Ubuntu-24.04/home/USER/nth-htr/work/inv{v}_full/NL-HaNA_1.04.21_{v}_{int(p[:-1]):04d}.jpg'); W,H=im.size; o=0 if p[-1]=='L' else W//2
    c=im.crop((o,int(y0*H),o+W//2,int(y1*H))); T.append(c.resize((int(c.width*s[0]),int(c.height*s[0]))))
n=1 if len(T)<4 else 2; k=(len(T)+n-1)//n; G=[T[i*k:(i+1)*k] for i in range(n)]; w=max(t.width for t in T); o=Image.new('RGB',(w*n,max(sum(t.height for t in g) for g in G)))
for i,g in enumerate(G):
    y=0
    for t in g: o.paste(t,(w*i,y)); y+=t.height
import os; o.save(os.environ.get('PG_OUT','C:/NTH/dejima-dagregisters-pipeline/data/look/pg.jpg'),quality=80); print(o.size)
