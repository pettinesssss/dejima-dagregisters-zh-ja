"""small hand corrections in the database, then export again. usage: python tools/rep.py 107 <<'X'   lines:  entry_id | old | new   (both languages are searched; must occur exactly once in a text, or add | all)"""
import sys; sys.path.insert(0,"C:/NTH/dejima-dagregisters-pipeline/src"); sys.stdout.reconfigure(encoding="utf-8"); sys.stdin.reconfigure(encoding="utf-8")
import subprocess; from common import db
c=db(); n=0
for l in sys.stdin.read().split("\n"):
    if not l.strip(): continue
    p=[x.strip(" ") for x in l.split("|")]; e,a,b=p[:3]; a=a.replace("\n","\n"); b=b.replace("\n","\n"); r=c.execute("select zh_hant_translation,jp_translation from entries where entry_id=?",(e,)).fetchone(); hit=0
    for k,col in ((0,"zh_hant_translation"),(1,"jp_translation")):
        t=r[k] or ""
        if t.count(a)==1 or (t.count(a) and p[3:]==["all"]): c.execute("update entries set %s=? where entry_id=?"%col,(t.replace(a,b),e)); hit+=1
        elif t.count(a): print("MANY",t.count(a),col,l)
    if not hit: print("NOT DONE",l)
    n+=hit
c.commit(); print("changed",n); subprocess.run([sys.executable,"C:/NTH/dejima-dagregisters-pipeline/src/build_exports.py",sys.argv[1]])
