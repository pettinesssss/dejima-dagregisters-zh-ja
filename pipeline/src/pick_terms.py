"""Only the glossary rows a pack can need: the whole table (780+ rows, 50,000 tokens) with every pack was most of the cost of stage 2 and filled the batch limit.
A row is taken if one of its spellings is roughly in the text (trigrams of the simplified spelling, so HTR slips do not matter). Of a long row only the closest spellings are sent."""
import re
from functools import lru_cache
from common import db, glossary

SUB = [("ij", "i"), ("y", "i"), ("j", "i"), ("sch", "sk"), ("ck", "k"), ("c", "k"), ("q", "k"), ("ph", "f"), ("v", "f"), ("oe", "u"), ("w", "u"), ("z", "s"), ("x", "ks"), ("g", "k"), ("h", ""), ("d", "t"), ("b", "p")]


def norm(t):
    t = re.sub(r"[^a-z]", "", t.lower())
    for a, b in SUB:
        t = t.replace(a, b)
    return re.sub(r"(.)\1+", r"\1", t)


def grams(t):
    return {t[i:i + 2] for i in range(len(t) - 1)}


@lru_cache(None)
def rows():
    R = []
    for a, z, j, n in glossary():
        V = [v.strip() for v in re.sub(r"[`※]", "", a).split(" / ") if v.strip()]
        R.append((V, [(v, norm(v)) for v in V], z, j, n))
    return R


def score(v, T, index):
    """best share of the letters pairs of v found inside one window of the text of the same length"""
    g = grams(v)
    if len(v) < 3 or not g:
        return 1.0 if v and v in T else 0.0
    if v in T:
        return 1.0
    pos = sorted(p for x in g for p in index.get(x, ()))
    best, i, W = 0, 0, len(v) + 1
    from collections import Counter
    c, d = Counter(), 0
    for q in pos:
        x = T[q:q + 2]; c[x] += 1; d += c[x] == 1
        while q - pos[i] > W:
            y = T[pos[i]:pos[i] + 2]; c[y] -= 1; d -= c[y] == 0; i += 1
        best = max(best, d)
    return best / len(g)


@lru_cache(None)
def core():
    """rows whose translation stands in at least 1.2 % of all entries translated so far: always sent"""
    T = [r[0] for r in db().execute("SELECT zh_hant_translation FROM entries WHERE zh_hant_translation<>''")]
    return {z for _, _, z, _, _ in rows() if sum(re.split(r"[（、／]", z)[0] in t for t in T) > 0.012 * len(T)}


def pick(text, low=0.68, keep=6):
    T = norm(re.sub(r"\s+|[⟦⟧]", "", text)); index = {}
    for i in range(len(T) - 1):
        index.setdefault(T[i:i + 2], []).append(i)
    memo, out = {}, []
    for V, N, z, j, n in rows():
        S = [(memo.setdefault(k, None) if memo.get(k) is not None else memo.__setitem__(k, score(k, T, index)) or memo[k], v) for v, k in N]
        b = max(s for s, _ in S)
        lim = low if max(len(k) for _, k in N) > 5 else 0.75
        if b >= lim or z in core():
            best = {v for s, v in sorted(S, key=lambda x: -x[0])[:keep]}
            out.append(([v for i, v in enumerate(V) if i == 0 or v in best], z, j, n))
    return out


def text(t):
    return "荷蘭語拼寫\t正體中文\t日文\t備註\n" + "\n".join("\t".join([" / ".join(V), z, j, n]) for V, z, j, n in pick(t)) + "\n"
