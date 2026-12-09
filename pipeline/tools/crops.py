"""Any pieces of scans on one picture in two columns.  usage: crops.py 178 37L:.3-.65 34R:.7-.9 ...  (side L/R, y from-to) -> data/look/crops.jpg"""
import sys
from PIL import Image
v=sys.argv[1]; T=[]
for a in sys.argv[2:]:
    p,y=a.split(':'); s,q=int(p[:-1]),p[-1]; y0,y1=map(float,y.split('-')); im=Image.open("//wsl.localhost/Ubuntu-24.04/home/USER/nth-htr/work/inv%s_full/NL-HaNA_1.04.21_%s_%04d.jpg"%(v,v,s)); w,h=im.size
    x0,x1=(.02,.5) if q=='L' else (.5,.98); t=im.crop((int(x0*w),int(y0*h),int(x1*w),int(y1*h))); T.append(t.resize((1000,int(t.height*1000/t.width))))
H=[0,0]; pos=[]
for t in T:
    k=0 if H[0]<=H[1] else 1; pos.append((k,H[k])); H[k]+=t.height+8
o=Image.new('RGB',(2010,max(H)),'red')
for t,(k,y) in zip(T,pos): o.paste(t,(k*1010,y))
o.save('C:/NTH/dejima-dagregisters-pipeline/data/look/crops.jpg'); print(o.size)
