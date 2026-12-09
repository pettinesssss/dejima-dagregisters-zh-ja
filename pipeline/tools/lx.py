"""Replace Latin spellings left in the translations of one volume by the settled name, both languages (kana next to it goes too).  usage: lx.py 156 "Sadaijko|Sadaiko=吉雄定次郎" "Nesa=寧波" "Rinso=Kinso:キンソ（Kinso）"   (:jp when different)"""
import re, sys
sys.path.insert(0, "C:/NTH/dejima-dagregisters-pipeline/src"); sys.stdout.reconfigure(encoding="utf-8")
from common import db
c = db(); v = sys.argv[1]; K = r"[一-龥，。、；：（）「」〔〕]"
for a in sys.argv[2:]:
    w, _, t = a.partition("="); zh, _, jp = t.partition(":"); jp = jp or zh; L = r"(?<![A-Za-z])(?:" + w + r")(?![A-Za-z])"; n = [0, 0]; ex = []
    rz = re.compile(r"(?:(?<=[，、從自於在和與由讓向號是來往（])(?![自從在於往為到是])[一-龥·]{2,6}（" + L + "）|" + L + ")"); rj = re.compile(r"(?:[ァ-ヶー・＝]+（" + L + r"）|" + L + r"（[ァ-ヶー・＝]+）|" + L + ")")
    for e, z, j in c.execute("select entry_id,zh_hant_translation,jp_translation from entries where inv_nr=?", (v,)).fetchall():
        y, p = rz.subn(zh, z or ""); k, q = rj.subn(jp, j or "")
        if p or q:
            if re.match(r"[一-龥]", zh): y = re.sub("(?<=%s) (?=%s)" % (K, re.escape(zh)), "", y); y = re.sub("(?<=%s) (?=%s)" % (re.escape(zh), K), "", y)
            if re.match(r"[一-龥]", jp): k = k.replace(jp + " ", jp)
            n[0] += p; n[1] += q; i = y.find(zh); ex.append(y[max(0, i - 8):i + len(zh) + 8].replace("\n", " ")); c.execute("update entries set zh_hant_translation=?,jp_translation=? where entry_id=?", (y, k, e))
    c.commit(); print(a, n, ex[:3])
