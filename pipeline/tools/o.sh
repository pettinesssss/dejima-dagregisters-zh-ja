# compact open.sh: bash tools/o.sh 104
bash /c/NTH/dejima-dagregisters-pipeline/tools/open.sh $1 2>&1 | python -c "
import sys,re
t=sys.stdin.buffer.read().decode('utf-8','replace').split('\n'); out=[]; page=0; n=0
for i,l in enumerate(t):
    if l.startswith('-- page'): page=1
    if page: 
        n+=1
        if n<28: print(l[:75])
    elif l.startswith('##'): print(l[:70], '||', t[i+1][:60] if i+1<len(t) else '')
    elif l.startswith('starts'): print(' '.join(x for x in l.split() if x[0]!='0' or int(x.split(':')[1])>60))
    elif i==0 or not re.match(r' \||ends| \d',l): print(l[:160])
"
