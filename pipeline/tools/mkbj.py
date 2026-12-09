"""data/mkNNN?.txt -> data/bjNNN.txt, with a list of edits that look nothing like the line they replace.  usage: mkbj.py 177 1766   (second number: year of November and December)
mk: a line MM-DD (or YYYY-MM-DD, for October of the first year) starts a day, then "number new text" (empty = drop, " // " = two lines) and "M margin note" (added, replaces nothing), "> newday day:lines" goes on to bjfix.py as it is; numbers as in ln_dump.py / bjfix.py dump"""
import difflib,glob,json,os,re,sys
sys.stdout.reconfigure(encoding='utf-8'); v,y=sys.argv[1],int(sys.argv[2]); R='C:/NTH/dejima-dagregisters-pipeline/data/'; o=[]; d=None; seen=set()
q=R+f'inv{v}_before_bj.json'; D={e['date']:e for e in json.load(open(q if os.path.exists(q) else R+f'inv{v}_before_join.json',encoding='utf-8')) if e['date']}
for f in sorted(glob.glob(R+f'mk{v}?.txt')):
    for l in open(f,encoding='utf-8').read().split('\n'):
        l=l.rstrip()
        if not l or l[0]=='#': continue
        if re.fullmatch(r'\d{4}-\d\d-\d\d',l): d=l; assert d in D,d; continue
        if re.fullmatch(r'\d\d-\d\d',l): d=f'{y if l[:2] in("11","12") else y+1}-{l}'; assert d in D,d; continue
        if l[0]=='>': o.append(l); continue
        n,_,t=l.partition(' ')
        if n=='M': o.append(f'{d} M {t}'); continue
        if (d,n) in seen: print('twice',d,n,t)
        seen.add((d,n)); o.append(f'{d}:{n} {t}'); s=D[d]['lines'][int(n)]['t']; r=difflib.SequenceMatcher(None,s.lower(),t.lower(),autojunk=False).ratio()
        if r<.7 and t or not t and len(s)>28: print('%.2f'%r,d,n,'|',s,'|',t)
open(R+f'bj{v}.txt','w',encoding='utf-8').write('\n'.join(o)+'\n'); print(len(o))
