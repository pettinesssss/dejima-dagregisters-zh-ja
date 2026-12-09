"""One picture for every number (3+ digits, not a year) that the corrected Dutch has different from the HTR with the same count of digits, for many volumes.
usage: numsheet_all.py 100 162 [big k,k,k] -> data/look/na_K.jpg, data/na_list.tsv (no, entry, date, HTR, corrected, line);  big = only these, larger -> data/look/nb_K.jpg"""
import difflib, glob, os, re, sqlite3, sys
from PIL import Image, ImageDraw, ImageFont
sys.stdout.reconfigure(encoding="utf-8"); a0, b0 = int(sys.argv[1]), int(sys.argv[2]); big = set(map(int, sys.argv[4].split(","))) if len(sys.argv) > 4 else None
R = "C:/NTH/dejima-dagregisters-pipeline/"; F = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 22); S = []; T = []; c = sqlite3.connect("file:%sdb/pipeline.sqlite?mode=ro" % R, uri=True); P = re.compile(r"\d[\d'’.]*")
src = R + ("data/na_list.tsv" if big else "")
if big:
    for l in open(src, encoding="utf-8"): k, e, d, x, y, t, sc, fr = l.rstrip("\n").split("\t"); T.append((int(k), e, d, x, y, t, int(sc)))
else:
    for v in range(a0, b0 + 1):
        for d, e, sc, a, b in c.execute("select normalized_date,entry_id,scan_start,raw_htr,corrected_dutch from entries where inv_nr=? order by seq", ("%03d" % v,)):
            A, B = list(P.finditer(a or "")), list(P.finditer(b or "")); x, y = [[re.sub(r"\D", "", m.group()) for m in q] for q in (A, B)]
            for op, i, j, k, l in difflib.SequenceMatcher(None, x, y, autojunk=False).get_opcodes():
                if op != "replace" or j - i != l - k: continue
                for p, q in zip(range(i, j), range(k, l)):
                    if x[p] == y[q] or len(x[p]) != len(y[q]) or len(x[p]) < 3 or re.fullmatch("1[67]..", x[p]) and re.fullmatch("1[67]..", y[q]): continue
                    m = A[p]; s = a.rfind("\n", 0, m.start()) + 1; z = a.find("\n", m.start()); T.append((len(T), e, d, x[p], y[q], a[s:z if z > 0 else None], sc, m.start() - s))
    with open(R + "data/na_list.tsv", "w", encoding="utf-8") as o:
        for t in T: print(*t, sep="\t", file=o)
L = {}; bad = []; W0, H0 = (940, 170) if big else (640, 118); N = 24 if big else 45; C = 2 if big else 3
def lines(v, n):
    if (v, n) not in L:
        L[v, n] = []; f = R + f"data/01_raw_htr/inv{v}/"; f = (glob.glob(f + f"*_{n:04d}.xml") or [None])[0]
        if f:
            for m in re.finditer(r"<TextLine.*?</TextLine>", open(f, encoding="utf8").read(), re.S):
                u = re.findall(r"<Unicode>(.*?)</Unicode>", m[0], re.S)
                if u: L[v, n].append((u[-1].replace("&amp;", "&"), [tuple(map(int, p.split(","))) for p in re.search(r'<Coords points="([^"]+)"', m[0])[1].split()]))
    return L[v, n]
for t in T:
    k, e, d, x, y, tx, sc = t[:7]
    if big and k not in big: continue
    v = e[3:6]; tx = tx.strip(); pos = re.search(r"['’.]*".join(x), tx); key = tx[pos.start():][:22] if pos else tx[:22]
    h = next(((n, q, (u.index(key)) / len(u)) for n in range(sc, sc + 7) for u, q in lines(v, n) if key in u), None)
    if not h: bad.append((k, e, x, y, tx[:30])); continue
    n, q, fr = h; X = [p[0] for p in q]; Y = [p[1] for p in q]; im = Image.open(f"//wsl.localhost/Ubuntu-24.04/home/USER/nth-htr/work/inv{v}_full/NL-HaNA_1.04.21_{v}_{n:04d}.jpg")
    x0 = int(max(0, min(X) + fr * (max(X) - min(X)) - 130)); im = im.crop((x0, max(0, min(Y) - 12), min(im.width, x0 + 900), min(im.height, max(Y) + 12))); g = H0 - 26; im = im.resize((int(im.width * g / im.height), g))
    w = Image.new("RGB", (W0, H0), "white"); w.paste(im.crop((0, 0, min(W0, im.width), g)), (0, 26)); ImageDraw.Draw(w).text((4, 1), f"{k}: {x} > {y}  ({v})", fill="red", font=F); S.append(w)
for q in range(0, len(S), N):
    g = S[q:q + N]; W = Image.new("RGB", (W0 * C, H0 * ((len(g) + C - 1) // C)))
    for i, w in enumerate(g): W.paste(w, (W0 * (i % C), H0 * (i // C)))
    W.save(R + "data/look/%s_%d.jpg" % ("nb" if big else "na", q // N), quality=82)
print(len(T), len(S), "not found:", bad)
