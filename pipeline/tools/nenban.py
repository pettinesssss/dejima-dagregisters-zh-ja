"""rapporteur tolk = 年番通詞 (the interpreters on duty for the year), not 大通詞; rapporteur burgermeester = 年番町年寄.
usage: nenban.py 117 [dry]      run by vol_c.sh; may be run again"""
import collections, re, sys
sys.path.insert(0, "C:/NTH/dejima-dagregisters-pipeline/src"); sys.stdout.reconfigure(encoding="utf-8")
from common import db
G = r"[\W_]{0,4}"; T = r"t[ou]" + r"[\W_]{0,3}" + r"l+[ckq]?\w*|t[ou]e?[cl][ckq]\w*|taalsm\w+|colc?q"
RAP = r"r?r?ap+" + r"(?:" + G + r"\w+){0,2}?" + G
NL = re.compile(r"(?i)\b(?:(?P<U>onder" + G + RAP + r"(?:" + T + r")?|" + RAP + r"onder" + G + r"(?:" + T + r"))|(?P<P>" + RAP + r"op+er" + G + r"(?:" + T + r")|op+er" + G + RAP + r"(?:" + T + r"))|(?P<R>" + RAP + r"(?:" + T + r"))|(?P<O>(?:op+er|groot)" + G + r"(?:" + T + r")))")
BM = re.compile(r"(?i)\br?ap+" + r"(?:" + G + r"\w+){0,3}?" + G + r"b[ou]r" + G + r"g")
ZM = r"(?:(?:負責|擔任|擔當)?(?:(?<![來去向命便先令處])(?:傳報|通報|稟報|呈報|彙報|申報|回報|報信|傳話|通報消息)|報告|報知|值班|當值|當番|輪值|輪番|年番|值年)(?:官|役|人|員)?(?:的|兼)?)"
JM = r"(?:(?:報告|報知|通報|当番|当直|年番|輪番|申告|報告を担当する)(?:役|番|人|係|員|担当)?(?:の|である)?)"
ZT, JT = re.compile(ZM + r"?大通詞|" + ZM + r"小?通詞"), re.compile(JM + r"?大通詞|" + JM + r"小?通詞")
W = {"U": "年番小通詞", "P": "年番大通詞", "R": "年番通詞", "O": "大通詞"}


def fix(t, rx, K):
    m = rx.findall(t)
    if len(set(K)) == 1: return rx.sub(W[K[0]], t), "all"
    if len(m) == len(K): it = iter(K); return rx.sub(lambda x: W[next(it)], t), "order"
    def one(x):  # only what carries the word "on duty" itself
        s = x[0]
        if s == "大通詞": return s
        return W["U"] if "小通詞" in s else W["P"] if "大通詞" in s and "P" in K else W["R"]
    return rx.sub(one, t), "part" if "大通詞" in m else "marked"


if __name__ == "__main__":
    v, dry, c, C, n = sys.argv[1], "dry" in sys.argv, db(), collections.Counter(), 0
    for e, d, r, z, j in c.execute("select entry_id,normalized_date,corrected_dutch,zh_hant_translation,jp_translation from entries where inv_nr=?", (v,)).fetchall():
        if not r or not z: continue
        j = j or ""; K = [m.lastgroup for m in NL.finditer(r)]; a, b = z, j
        if set(K) - {"O"}: (a, p), (b, q) = fix(z, ZT, K), fix(j, JT, K); C["zh " + p] += 1; C["jp " + q] += 1
        if BM.search(r): a = re.sub(ZM + "町年寄", "年番町年寄", a); b = re.sub(JM + "町年寄", "年番町年寄", b)
        if (a, b) != (z, j):
            n += 1
            if dry: print(d, K, ZT.findall(z), "->", ZT.findall(a), "|", JT.findall(j), "->", JT.findall(b))
            else: c.execute("update entries set zh_hant_translation=?,jp_translation=? where entry_id=?", (a, b, e))
    c.commit(); print("nenban", v, n, dict(C))
