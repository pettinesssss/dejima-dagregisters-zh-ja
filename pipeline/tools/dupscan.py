"""Pages photographed twice (neighbouring scans with the same text).  usage: dupscan.py 137"""
import sys,glob,re,difflib
import xml.etree.ElementTree as ET
sys.stdout.reconfigure(encoding="utf-8"); v=sys.argv[1]; T={}
for f in sorted(glob.glob("C:/NTH/dejima-dagregisters-pipeline/data/01_raw_htr/inv%s/*.xml"%v)):
    r=ET.parse(f).getroot(); n=r.tag.split("}")[0][1:]
    T[int(f[-8:-4])]=[re.sub(r"\W","",("".join(u.text or "" for u in tl.iter("{%s}Unicode"%n)))).lower()[:30] for tl in r.iter("{%s}TextLine"%n)]
K=sorted(T)
for a,b in zip(K,K[1:]):
    A=[x for x in T[a] if len(x)>12]; B=[x for x in T[b] if len(x)>12]
    h=sum(1 for x in A if difflib.get_close_matches(x,B,1,0.8))
    if A and h>len(A)*.25: print("scans",a,b,"same lines",h,"of",len(A),len(B))
