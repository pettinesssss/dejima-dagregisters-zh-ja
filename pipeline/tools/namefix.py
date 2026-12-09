"""config/name_fixes.json -> translations of finished volumes. Rows whose "why" says 逐條看 are left for reading by eye. Latin names are replaced as whole words.
usage: namefix.py 139-141 [write]      (then qa_validator.py and build_exports.py for these volumes)"""
import json, re, sys
sys.path.insert(0, "C:/NTH/dejima-dagregisters-pipeline/src"); sys.stdout.reconfigure(encoding="utf-8")
from common import db
R = "C:/NTH/dejima-dagregisters-pipeline/"; a, _, b = sys.argv[1].partition("-"); VS = range(int(a), int(b or a) + 1)
def inv(t):
    o = set()
    for p in filter(None, t.split(",")):
        x, _, y = p.strip().partition("-"); o |= set(range(int(x), int(y or x) + 1))
    return o
def rx(w, jp):
    m = re.search(r"[A-Za-zé'][A-Za-zé' \-]*[A-Za-zé]", w); lat = m and not re.search(r"[一-龥]", w)
    if not lat: return re.compile(re.escape(w))
    n = r"(?<![A-Za-z])" + re.escape(m[0]) + r"(?![A-Za-z])"
    return re.compile((r"(?:[ァ-ヶー・＝]+（" + n + r"）|" + n + r"（[ァ-ヶー・＝]+）|" + n + ")") if jp else n)
def kana(f):
    m = re.match(r"([ァ-ヶー・]{4,})（", f["from_jp"]); w = f.get("jp_kana") or (m and m[1])
    return re.compile(r"(?<![ァ-ヶー・])(?:" + w + r")(?![ァ-ヶー・])(?:（[^）]{0,30}）)?") if w else None
C = "[一-龥，。、；：（）「」]"
def tight(t, w): return re.sub("(?<=%s) (?=%s)" % (C, re.escape(w)), "", re.sub("(?<=%s) (?=%s)" % (re.escape(w), C), "", t))
F = [f for f in json.load(open(R + "config/name_fixes.json", encoding="utf-8")) if "逐條看" not in f["why"] and "逐条看" not in f["why"]]; c = db(); tot = {}
for v in VS:
    G = [(f["from_zh"], rx(f["from_zh"], 0), f["to_zh"], rx(f["from_jp"], 1), f["to_jp"], kana(f)) for f in F if v in inv(f["vols"])]
    for e in c.execute("select entry_id, zh_hant_translation z, jp_translation j from entries where entry_id like ?", ("inv%03d%%" % v,)).fetchall():
        z, j = e["z"] or "", e["j"] or ""; y, k = z, j
        for w, rz, tz, rj, tj, ka in G:
            y, n1 = rz.subn(tz, y.replace(tz, chr(1))); k, n2 = rj.subn(tj, k.replace(tj, chr(1))); y, k = y.replace(chr(1), tz), k.replace(chr(1), tj); y = tight(y, tz); n3 = 0
            if ka: k, n3 = ka.subn(tj, k.replace(tj, chr(1))); k = k.replace(chr(1), tj)
            if n1 or n2 or n3: q = tot.setdefault((v, w + ">" + tz), [0, 0]); q[0] += n1; q[1] += n2 + n3
        if (y, k) != (z, j) and "write" in sys.argv: c.execute("update entries set zh_hant_translation=?, jp_translation=? where entry_id=?", (y, k, e["entry_id"]))
if "write" in sys.argv: c.commit()
for k, q in sorted(tot.items()): print(k[0], k[1], "zh %d jp %d" % tuple(q), "" if q[0] == q[1] else "<<")
