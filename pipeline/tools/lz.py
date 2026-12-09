"""Crops of given lines of the parsed (or raw cut) json, found again in the HTR xml, with label; to check doubtful readings before cutting.
usage: lz.py 177 02-11:20 02-11:65-66 ... -> data/look/lz.jpg   (date:line as in ln_dump; crop has one line above/below; add =raw to read data/invNNN_raw_cut.json, default if it exists)"""
import sys,re,json,os
from PIL import Image,ImageDraw,ImageFont
sys.stdout.reconfigure(encoding='utf-8'); v=sys.argv[1]; R='C:/NTH/dejima-dagregisters-pipeline/'; p=R+f'data/inv{v}_raw_cut.json'
D=json.load(open(p if os.path.exists(p) else R+f'data/02_parsed_entries/inv{v}.json',encoding='utf-8')); F=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',20); C={}; O=[]
def xml(n):
    if n not in C:
        C[n]=[(re.findall(r'<Unicode>(.*?)</Unicode>',m[0],re.S)[-1].replace('&amp;','&'),[tuple(map(int,q.split(','))) for q in re.search(r'<Coords points="([^"]+)"',m[0])[1].split()]) for m in re.finditer(r'<TextLine.*?</TextLine>',open(R+f'data/01_raw_htr/inv{v}/NL-HaNA_1.04.21_{v}_{n:04d}.xml',encoding='utf8').read(),re.S) if '<Unicode>' in m[0]]
    return C[n]
for a in sys.argv[2:]:
    d,_,r=a.partition(':'); i,_,j=r.partition('-'); e=next(x for x in D if x['date'] and x['date'][5:]==d)
    for k in range(int(i),int(j or i)+1):
        l=e['lines'][k]; h=next((P for u,P in xml(l['s']) if u.strip()==l['t'].strip()),None) or next((P for u,P in xml(l['s']) if l['t'].strip()[-12:] in u),None)
        if not h: print('?',a,k,l['t']); continue
        X=[q[0] for q in h]; Y=[q[1] for q in h]; im=Image.open(f'//wsl.localhost/Ubuntu-24.04/home/USER/nth-htr/work/inv{v}_full/NL-HaNA_1.04.21_{v}_{l["s"]:04d}.jpg'); cy=(min(Y)+max(Y))//2
        c=im.crop((max(0,min(X)-30),max(0,cy-75),min(im.width,max(X)+40),cy+75)); c=c.resize((int(c.width*.62),int(c.height*.62))); w=Image.new('RGB',(1150,c.height+22),'white'); w.paste(c.crop((0,0,1150,c.height)),(0,22)); ImageDraw.Draw(w).text((2,0),f'{d}:{k} '+l['t'][:90].encode('latin-1','replace').decode('latin-1'),fill='red',font=F); O.append(w)
n=(len(O)+1)//2; H=max(sum(c.height for c in O[:n]),sum(c.height for c in O[n:])); o=Image.new('RGB',(2300 if len(O)>6 else 1150,H if len(O)>6 else sum(c.height for c in O))); x=y=0
for i,c in enumerate(O):
    if len(O)>6 and i==n: x,y=1150,0
    o.paste(c,(x,y)); y+=c.height
o.save(R+'data/look/lz.jpg',quality=80); print(o.size)
