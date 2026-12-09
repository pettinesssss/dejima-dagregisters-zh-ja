"""Manuscript lines -> numbered pictures -> GPT Sol (codex exec, read-only) reads them -> JSON.
read(jobs, name): jobs = [(inv "089", scan "0017", line dict of layout.parse, W)], returns {index: reading}. Pictures and answers are kept in data/05_sol/<name>/, finished ones are not asked again.
Scans stay in WSL (work/invNN_full); WSL must be running."""
import hashlib, json, os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, "C:/NTH/dejima-dagregisters-pipeline/src")
from PIL import Image, ImageDraw, ImageFont
ROOT = Path("C:/NTH/dejima-dagregisters-pipeline/data/05_sol")
SRC = "//wsl.localhost/Ubuntu-24.04/home/USER/nth-htr/work/inv%d_full/NL-HaNA_1.04.21_%d_%s.jpg"
WID, PER = 1700, 8
PROMPT = """The attached picture shows numbered strips cut from a 17th/18th-century Dutch manuscript (diary of the VOC factory at Deshima, Nagasaki). Each strip holds one line of writing in its middle; parts of the lines above and below may be visible, ignore them.
Transcribe the middle line of each strip exactly as written, letter by letter, in old Dutch spelling. Do not modernise, do not complete, do not run any command or open any file.
Take great care with numbers and with the signs next to them:
- the tael sign (a T-like letter with a bar or loop above, often looking like a 3, 5, 2, G or E standing before or after an amount): write T
- the guilder sign: write ƒ
- the thousand sign (a small raised or looped sign after a number, often like O, @, C or m): write {000}
- the pikul sign: write picol; mas: write m; conderijn: write c
- a ditto mark: write "
- a digit or sign you cannot decide: put ? behind it
Strips in this picture: %s
Answer with JSON only: {"lines":[{"n":1,"text":"..."}]}"""


def strip(job):
    v, n, l, W = job
    im = Image.open(SRC % (int(v), int(v), n))
    k = im.width / W
    c = im.crop([int(q * k) for q in (max(0, l["x0"] - 40), max(0, l["y"] - 85), l["x1"] + 40, l["y"] + 55)]).convert("RGB")
    w = min(WID - 90, int(c.width * 130 / c.height * 1.15))
    return c.resize((w, int(c.height * w / c.width)), Image.LANCZOS)


def ask(args):
    d, b, idx, jobs, effort = args
    out = d / ("%03d_%s.json" % (b, hashlib.md5(repr([(i, jobs[i][1], jobs[i][2]["id"]) for i in idx]).encode()).hexdigest()[:8]))  # another split gives other lines: ask again
    if not (out.exists() and out.stat().st_size > 10):
        S = [strip(jobs[i]) for i in idx]
        I = Image.new("RGB", (WID, sum(s.height + 14 for s in S)), "white")
        g, y, f = ImageDraw.Draw(I), 0, ImageFont.truetype("arial.ttf", 34)
        for i, s in zip(idx, S):
            g.text((8, y + s.height // 2 - 18), str(i), fill="red", font=f)
            I.paste(s, (88, y)); y += s.height + 14
            g.line((0, y - 7, WID, y - 7), fill="red", width=3)
        png = d / ("%03d.png" % b); I.save(png)
        r = subprocess.run([shutil.which("codex.cmd"), "exec", "--sandbox", "read-only", "--skip-git-repo-check", "-m", "gpt-6.2-sol", "-c", "model_reasoning_effort=" + effort,
                            "-C", str(d), "-i", str(png), "-o", str(out), "-"], input=(PROMPT % ", ".join(map(str, idx))).encode(), capture_output=True, timeout=900)
        if not out.exists() or out.stat().st_size < 10:
            print("FAILED", b, r.stderr.decode(errors="replace")[-300:], flush=True); return {}
    m = re.search(r"\{.*\}", out.read_text(encoding="utf-8"), re.S)
    try:
        return {int(x["n"]): x["text"] for x in json.loads(m[0])["lines"]}
    except Exception as e:
        print("BAD", b, e, flush=True); return {}


def read(jobs, name, effort="medium", workers=3):
    d = ROOT / name; d.mkdir(parents=True, exist_ok=True)
    R, N = {}, list(range(len(jobs)))
    with ThreadPoolExecutor(workers) as p:
        for x in p.map(ask, [(d, b, N[b * PER:(b + 1) * PER], jobs, effort) for b in range((len(N) + PER - 1) // PER)]):
            R.update(x)
    return R
