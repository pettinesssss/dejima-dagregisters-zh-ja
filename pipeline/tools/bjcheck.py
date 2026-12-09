"""Hand edits in data/bjNNN.txt and data/spNNN.txt ("= MM-DD:n text") that look like they went to the wrong line: the new text is closer to a neighbouring line than to the line it replaces.  usage: bjcheck.py 176   (run before vol_a.sh; also after bjfix.py)"""
import json,re,sys,os,difflib
sys.stdout.reconfigure(encoding='utf-8'); R='C:/NTH/dejima-dagregisters-pipeline/data/'
q=lambda a,b:difflib.SequenceMatcher(None,a.lower(),b.lower(),autojunk=False).ratio()
def look(v,f,D,E):
    for (d,i),t in E.items():
        if d not in D: continue
        L=D[d]
        if len(t)<8 or i>=len(L): continue
        o=q(t.split(' // ')[0],L[i])
        for k in (i-2,i-1,i+1,i+2):
            if 0<=k<len(L) and q(t,L[k])>max(o+.15,.5) and q(E.get((d,k),L[k]),L[k])>.6 and not(re.match(r'\W*\d+\.? ?\W',t)): print(v,f,d,i,'|new',t,'|was',L[i],'|like',k,L[k])
for v in sys.argv[1:]:
    p=R+'bj%s.txt'%v
    if os.path.exists(p):
        D={e['date']:[l['t'] for l in e['lines']] for e in json.load(open(R+'inv%s_before_bj.json'%v,encoding='utf-8')) if e['date']}; E={}
        for r in open(p,encoding='utf-8').read().split('\n'):
            m=re.match(r'(\d{4}-\d\d-\d\d):(\d+) ?(.*)',r)
            if m: E[m[1],int(m[2])]=m[3]
        look(v,'bj',D,E)
    p=R+'sp%s.txt'%v
    if os.path.exists(p):
        D={e['date'][5:]:[l['t'] for l in e['lines']] for e in json.load(open(R+'inv%s_raw_cut.json'%v,encoding='utf-8')) if e['date']}; E={}
        for r in open(p,encoding='utf-8').read().split('\n'):
            m=re.match(r'= (\S+):(\d+) ?(.*)',r)
            if m: E[m[1],int(m[2])]=m[3]
        look(v,'sp',D,E)
