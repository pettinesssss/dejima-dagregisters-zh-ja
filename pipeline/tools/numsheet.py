"""Contact sheet of the lines numdiff.py lists: label = number, HTR > corrected.  usage: numsheet.py 164 -> data/look/ns164_k.jpg (40 to a sheet)"""
import glob, re, sys, subprocess
from PIL import Image, ImageDraw, ImageFont
sys.stdout.reconfigure(encoding="utf-8"); v = sys.argv[1]; R = "C:/NTH/dejima-dagregisters-pipeline/"
o = subprocess.run([sys.executable, R + "tools/numdiff.py", v], capture_output=True, encoding="utf-8").stdout.split("\n"); T = []; F = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 22)
for l in o:
    m = re.match(r"\d+ (\S+) s(\d{4})_\w+ (\[.*?\]) > (\[.*?\]) \| (.*)", l)
    if m: T.append((m[1], int(m[2]), m[3], m[4], m[5].split("/")[0][:22]))
L = {}; S = []
for f in sorted(glob.glob(R + f"data/01_raw_htr/inv{v}/*.xml")):
    n = int(re.search(r"_(\d{4})\.xml", f)[1])
    for m in re.finditer(r"<TextLine.*?</TextLine>", open(f, encoding="utf8").read(), re.S):
        u = re.findall(r"<Unicode>(.*?)</Unicode>", m[0], re.S)
        if u: L.setdefault(n, []).append((u[-1], [tuple(map(int, p.split(","))) for p in re.search(r'<Coords points="([^"]+)"', m[0])[1].split()]))
for k, (d, s, a, b, t) in enumerate(T):
    h = next(((n, P) for n in range(s, s + 6) for u, P in L.get(n, []) if t.replace("&", "&amp;") in u), None)
    print(k, d, a, b, t, "" if h else "NOT FOUND")
    if not h: continue
    n, P = h; X = [p[0] for p in P]; Y = [p[1] for p in P]; im = Image.open(f"//wsl.localhost/Ubuntu-24.04/home/USER/nth-htr/work/inv{v}_full/NL-HaNA_1.04.21_{v}_{n:04d}.jpg")
    im = im.crop((max(0, min(X) - 60), max(0, min(Y) - 15), min(im.width, min(X) + 900), min(im.height, max(Y) + 15))); im = im.resize((int(im.width * 110 / im.height), 110)) if im.height > 110 else im
    c = Image.new("RGB", (760, 150), "white"); c.paste(im.crop((0, 0, 760, 120)), (0, 28)); ImageDraw.Draw(c).text((4, 2), f"{k} {a} > {b}".replace("'", ""), fill="red", font=F); S.append(c)
for q in range(0, len(S), 40):
    g = S[q:q + 40]; W = Image.new("RGB", (1520, 150 * ((len(g) + 1) // 2)))
    for i, c in enumerate(g): W.paste(c, (760 * (i % 2), 150 * (i // 2)))
    W.save(R + f"data/look/ns{v}_{q // 40}.jpg", quality=80)
