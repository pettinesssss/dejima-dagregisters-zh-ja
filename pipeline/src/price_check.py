"""Price entries -> a sheet where a reader without Dutch compares the units (project document, section 5 item 8).
usage: python price_check.py 068   (10% of the price entries, at least 1, random with a fixed seed; the others folded below)"""
import html, math, random, re, sys
from common import ROOT, db
from qa_validator import MONEY, ints
inv = sys.argv[1]
AMOUNT = re.compile(r"\d+\s*[.:]\s*(?:[-—–]+|\d{1,2})\s*(?:[.:/]|$)", re.M)
UNITS = [  # regex in the source, meaning, zh words that count as the same unit, jp words
    (r"(?:\bt\s?|\bp:?r\s?|½ ?t)?\bt?pico?l\w*|\bp:l\b|\btpl\b|\bp:o\b", "每擔（100 斤）", ["擔"], ["ピクル", "担"]),
    (r"\btcatt?ij\w*|\bp:?r\s?catt?ij", "每斤", ["每斤", "斤"], ["斤"]),
    (r"\btstuck\w*|\bt?ps\b(?=[.„ ]*[-–.=„]| a\b)|\btp=s\b|\btps\b|\bijder\b|\bjder\b|\belck\b", "每匹（每件、每個）", ["每匹", "每件", "每頂", "每張", "每個", "每枚", "每支", "每"], ["反", "枚", "挺", "個", "本", "ごと", "つき", "各"]),
    (r"\bd'el\b|\bp:?r ell?e?\b", "每厄爾（布的長度）", ["厄爾"], ["エル"]),
    (r"\bt ?cento\b|\bp:?r ?cento\b|\btcento\b", "每百", ["每百", "百", "%"], ["百", "100", "%", "パーセント"]),
    (r"\bde bael\b|\bp:?r bael\w*|\bper bael\w*", "每包（俵）", ["包", "俵"], ["俵"]),
]


def segs(t):
    return [x.strip() for x in re.split(r"[。；;\n]|，(?=[^，]{0,40}\d)|、(?=[^、]{0,40}\d)", t) if x.strip()]


def best(seg_list, nums, pos):
    sc = [(sum(min(v, ints(x)[k]) * (1 + len(str(k))) for k, v in nums.items()), -abs(i / max(1, len(seg_list)) - pos), i) for i, x in enumerate(seg_list)]
    s, _, i = max(sc)
    return " ".join(seg_list[i:i + 1]) if s else ""


E = [dict(r) for r in db().execute("SELECT * FROM entries WHERE inv_nr=? ORDER BY seq", (inv,))]
P = [e for e in E if len(MONEY.findall(e["corrected_dutch"])) + len(AMOUNT.findall(e["corrected_dutch"])) >= 5]
print("price entries", len(P), [(e["entry_id"], e["normalized_date"]) for e in P])


def table(e):
    src = e["corrected_dutch"]
    cut = (lambda t: [x for x in t.split("\n") if x.strip()]) if e["type"] == "list" else segs
    zs, js = cut(e["zh_hant_translation"]), cut(e["jp_translation"])
    rows, bad = [], 0
    for rx, mean, zw, jw in UNITS:
        for m in re.finditer(rx, src, re.I):
            a = src.rfind("\n", 0, m.start()) + 1
            if m.start() - a < 12 and a > 1 and e["type"] != "list":
                a = src.rfind("\n", 0, a - 1) + 1  # the amount stands at the end of the line before
            b = src.find("\n", m.end())
            b = len(src) if b < 0 else b
            line = src[a:b]
            near = src[max(0, m.start() - 60):m.end() + 60] if e["type"] != "list" else line
            nums = ints(near)
            if not nums:
                continue
            z, j = best(zs, nums, m.start() / len(src)), best(js, nums, m.start() / len(src))
            if not z:
                continue
            okz, okj = any(w in z for w in zw), any(w in j for w in jw)
            bad += not (okz and okj)
            hl = html.escape(line[:m.start() - a]) + "<mark>" + html.escape(m[0]) + "</mark>" + html.escape(line[m.end() - a:])
            rows.append((m.start(), "<tr%s><td class=nl>%s</td><td><b>%s</b></td><td>%s</td><td>%s</td><td>%s</td></tr>" % (
                "" if okz and okj else " class=w", hl, mean, html.escape(z), html.escape(j), "" if okz and okj else "單位詞沒對上，請細看")))
    rows = [r for _, r in sorted(rows)]
    return "<h2>%s　<small><a href='%s' target=_blank>手稿原圖（掃描 %d）</a></small></h2><table><tr><th>原文那一行（標黃的是單位詞）</th><th>單位詞的意思</th><th>中文譯文</th><th>日文譯文</th><th>腳本提醒</th></tr>%s</table>" % (
        e["normalized_date"] or "附錄貨單", e["image_url"], e["scan_start"], "".join(rows)), len(rows), bad


T = [(e, *table(e)) for e in P]
T = [t for t in T if t[2]]  # entries that name a unit at all
pick = set(random.Random("price" + inv).sample([t[0]["entry_id"] for t in T], max(1, math.ceil(0.1 * len(T))))) if T else set()
print("with unit words:", [(t[0]["entry_id"], t[2], "unit not found %d" % t[3]) for t in T], "picked", pick)
top, rest = [t[1] for t in T if t[0]["entry_id"] in pick], [t[1] for t in T if t[0]["entry_id"] not in pick]
doc = """<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><title>價目表單位抽查 第 %d 卷</title><style>body{font-family:"Microsoft JhengHei","Yu Gothic",sans-serif;max-width:1300px;margin:20px auto;padding:0 16px}
table{border-collapse:collapse;width:100%%}td,th{border:1px solid #ccc;padding:5px 8px;font-size:14px;vertical-align:top;text-align:left}.nl{color:#555;font-size:13px;width:30%%}mark{background:#ffe066}.w td{background:#fff3e6}summary{font-size:17px;cursor:pointer;margin-top:26px}</style>
<h1>價目表單位抽查（第 %d 卷）</h1><p>不用讀荷蘭語。每一行只看一件事：<b>第 2 欄的單位</b>，和中文、日文裡寫的單位是不是同一個（每擔、每斤、每匹、每百……）。不一致就把日期和那一行告訴 Claude。橙色行是腳本沒找到對應單位詞的，不一定錯，先看這些。</p>
<h1 style="color:#b00">這次抽中的（必看）</h1>%s<details><summary>這一卷其他的價目表（%d 條，想多看再打開）</summary>%s</details></html>""" % (int(inv), int(inv), "".join(top), len(rest), "".join(rest))
(ROOT / "output" / ("第%d卷_價目表單位抽查.html" % int(inv))).write_text(doc, encoding="utf-8")
