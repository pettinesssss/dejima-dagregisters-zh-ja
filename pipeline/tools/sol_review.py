"""GPT Sol compares the Dutch with both translations and lists mistakes (read-only; nothing is changed). Run after stage 2 and qa_validator.py.
usage: sol_review.py 090 [packs=N] [effort=medium] [all]   default: days with amounts, flagged days, the long days, and every third of the rest; "all" = every day
-> data/05_sol/review090/*.json and review090.json (list of findings); finished packs are not asked again."""
import json, random, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, "C:/NTH/dejima-dagregisters-pipeline/src")
sys.stdout.reconfigure(encoding="utf-8")
from common import db
ROOT = Path("C:/NTH/dejima-dagregisters-pipeline/data/05_sol")
v = sys.argv[1]; opt = dict(a.split("=") for a in sys.argv[2:] if "=" in a)
PROMPT = """你在審校十七、十八世紀荷蘭東印度公司出島商館長日記的譯文。下面每條有荷蘭語原文（機器轉寫、已改過一遍錯字）、正體中文譯文 zh、日文譯文 jp。只讀不改，不要跑任何命令、不要打開任何檔案。

逐句對照，只報**真的錯**，每條錯單列一項：
- meaning：意思譯反、主語或賓語弄錯、句子接錯、詞義錯（注意荷蘭語舊拼寫、否定詞、誰對誰做了什麼）
- number：數字、單位、錢的單位（T = 兩／テール，ƒ = 盾，m = 錢／匁，c = 分，picol = 擔）和原文不同，或加總、單價明顯對不上
- omission：整句或要緊的成分漏譯；addition：原文沒有的內容
- name：同一個人、地、船在中日文裡不是同一個，或譯成了別的人
- mixed：中文欄混進日文、日文欄混進中文，或中日文意思不同

只報會讓讀者弄錯事實的錯：誰、對誰、何時、何地、多少、做了什麼、成不成、因為什麼。語氣輕重、「一名」「某些」這類小差別、近義詞（大部分／相當一部分、蒸餾液／蒸餾藥水）不報；兩種讀法都說得通的不報。

轉寫裡錢數後面（或前面）單獨的 `g.` `G` `E` `C` `h` `3` `5` `§` `ƒ` 多半是「兩」的記號 T 認錯，`O` `0.` `@` 是「千」；譯文作兩、作千倍時不要報。`ton gouts` = 100000 盾，中文寫「噸金」、日文寫「トンの黄金」不算錯。日文「親しく」可作「親自」。damasten 緞子、opperchirurgijn 商館醫師、Canton 可指廣東省或廣州，不算錯。

不要報：文風、可譯可不譯的說法、專名用哪個漢字、換行、稱謂、頁邊批註的位置、舊拼寫本身、原文就讀不通的地方。`casjens` 是銅錢，`Keijser` 一般是將軍，`gouverneur` 是長崎奉行，`ottena` 是乙名，`bongioisen` 是檢使，這些不是錯。拿不準的標 sure=1，有把握的標 sure=2，確定的標 sure=3。沒有錯的條目不用列。

只輸出 JSON：{"findings":[{"id":"條目編號","type":"meaning","sure":3,"nl":"相關的荷蘭語片段（照抄，不超過 25 詞）","zh":"中文裡錯的片段（照抄；中文沒錯就留空）","jp":"日文裡錯的片段（照抄；日文沒錯就留空）","why":"一句中文說錯在哪","zh_fix":"中文片段改成什麼","jp_fix":"日文片段改成什麼"}]}
zh、jp 要能在譯文裡逐字找到，zh_fix、jp_fix 正好用來替換它們。

"""
E = [dict(r) for r in db().execute("select entry_id id, normalized_date d, type y, corrected_dutch nl, zh_hant_translation zh, jp_translation jp, status, seq from entries where inv_nr=? order by seq", (v,))]
E = [e for e in E if e["zh"] and len(e["nl"].split()) > 12]
if "all" not in sys.argv:
    rnd = random.Random(int(v)); long = sorted(len(e["nl"].split()) for e in E)[int(len(E) * 0.8)]
    E = [e for e in E if e["status"] == "needs_review" or re.search(r"\d[\d:. ]*\s?(?:兩|盾|錢|分)(?![之鐘])", e["zh"]) or len(e["nl"].split()) >= long or rnd.random() < 0.34]
packs, n = [[]], 0
for e in E:
    w = len(e["nl"].split())
    if packs[-1] and n + w > 2200: packs.append([]); n = 0
    packs[-1].append(e); n += w
packs = packs[:int(opt.get("packs", 999))]
d = ROOT / ("review" + v); d.mkdir(parents=True, exist_ok=True)
print(v, len(E), "entries", len(packs), "packs", flush=True)


def ask(a):
    k, p = a
    out = d / (p[0]["id"] + "_%d.json" % len(p))
    if not (out.exists() and out.stat().st_size > 10):
        t = PROMPT + json.dumps([{"id": e["id"], "date": e["d"], "nl": e["nl"], "zh": e["zh"], "jp": e["jp"]} for e in p], ensure_ascii=False, indent=1)
        r = subprocess.run([shutil.which("codex.cmd"), "exec", "--sandbox", "read-only", "--skip-git-repo-check", "-m", "gpt-6.2-sol", "-c", "model_reasoning_effort=" + opt.get("effort", "medium"),
                            "-C", str(d), "-o", str(out), "-"], input=t.encode(), capture_output=True, timeout=1800)
        if not out.exists() or out.stat().st_size < 10:
            print("FAILED", k, r.stderr.decode(errors="replace")[-300:], flush=True); return []
    try:
        return json.loads(re.search(r"\{.*\}", out.read_text(encoding="utf-8"), re.S)[0])["findings"]
    except Exception as x:
        L = []  # one broken item: take the others
        for m in re.findall(r'\{\s*"id".*?"jp_fix".*?\}', out.read_text(encoding="utf-8"), re.S):
            try: L.append(json.loads(m))
            except Exception: pass
        print("BAD", out.name, x, "; kept", len(L), flush=True); return L


with ThreadPoolExecutor(4) as ex:
    R = [f for x in ex.map(ask, enumerate(packs)) for f in x]
D = {e["id"]: e for e in E}
for f in R:
    e = D.get(f["id"], {}); f["date"] = e.get("d")
    f["found"] = [bool(f.get(k)) and f[k] in (e.get(k) or "") for k in ("zh", "jp")]
(ROOT / ("review%s.json" % v)).write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(R), "findings", {t: sum(f["type"] == t for f in R) for t in {f["type"] for f in R}}, "sure", [sum(f.get("sure") == s for f in R) for s in (1, 2, 3)])
for f in R:
    print("\n%s %s sure%s %s\n  NL %s\n  ZH %s -> %s\n  JP %s -> %s\n  %s" % (f["date"], f["type"], f.get("sure"), f["found"], f.get("nl"), f.get("zh"), f.get("zh_fix"), f.get("jp"), f.get("jp_fix"), f.get("why")))
