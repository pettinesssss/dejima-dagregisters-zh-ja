"""Reading order for two-page spreads: Loghi (single region) sorts lines by height across the whole
scan, so left- and right-page lines interleave. This splits lines at the gutter and reads the left
page top-to-bottom, then the right page. Single pages (portrait) keep top-to-bottom order.
ordered_lines(xml) -> [(line_id, text, side)]"""
import re
import xml.etree.ElementTree as ET

def _parse(path):
    root = ET.parse(path).getroot()
    page = next(e for e in root.iter() if e.tag.endswith("}Page"))
    W, H = int(page.get("imageWidth")), int(page.get("imageHeight"))
    out = []
    for tl in root.iter():
        if not tl.tag.endswith("}TextLine"):
            continue
        bl = next((e.get("points") for e in tl if e.tag.endswith("}Baseline")), "") or ""
        pts = [tuple(map(int, p.split(","))) for p in bl.split() if "," in p]
        txt = ""
        for te in tl:
            if te.tag.endswith("}TextEquiv"):
                for u in te:
                    if u.tag.endswith("}Unicode"):
                        txt = u.text or ""
        if not pts:
            continue
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        out.append({"id": tl.get("id"), "t": txt, "x0": min(xs), "x1": max(xs), "y": sum(ys) / len(ys)})
    return W, H, out

def gutter(W, L):
    """x of the emptiest vertical strip in the middle 30-70% of the width (fewest baselines crossing it)."""
    best, bx = None, W // 2
    for x in range(int(W * 0.30), int(W * 0.70), max(1, W // 200)):
        n = sum(1 for l in L if l["x0"] < x < l["x1"])
        if best is None or n < best or (n == best and abs(x - W / 2) < abs(bx - W / 2)):
            best, bx = n, x
    return bx

DATEISH = re.compile(r"^\s*((maen|ding|dins|woens|donder|vrij|sater|saeter|son)d\w*|januar\w*|februar\w*|febr\w*|maert\w*|april\w*|"
                     r"meij\w*|juni\w*|juli\w*|august\w*|septemb\w*|octob\w*|novemb\w*|decemb\w*|primo|p[=„:.]?r?[=„:.]?mo|"
                     r"ult[=„:.]?\w*|\d{1,2}\s*[e.:„=]*\s*(d[:„=.°]?\s?o\b|dito\b)|\d{1,2}[.:]?\s*$)", re.I)

def _page_order(L, side):
    """Main text column top-to-bottom, then margin notes (lines mostly outside the main column)."""
    if not L:
        return []
    widths = sorted(l["x1"] - l["x0"] for l in L)
    big = [l for l in L if l["x1"] - l["x0"] >= 0.5 * widths[int(len(widths) * 0.8)]] or L
    mx0 = sorted(l["x0"] for l in big)[len(big) // 2]
    mx1 = sorted(l["x1"] for l in big)[len(big) // 2]
    main, margin = [], []
    for l in L:
        ov = min(l["x1"], mx1) - max(l["x0"], mx0)
        # dates / month names written in the margin stay in the flow at their height
        (main if ov > 0.5 * (l["x1"] - l["x0"]) or DATEISH.match(l["t"]) else margin).append(l)
    out = [(l["id"], l["t"], side) for l in sorted(main, key=lambda l: (l["y"], l["x0"]))]
    out += [(l["id"], l["t"], "%s-margin" % side) for l in sorted(margin, key=lambda l: (l["y"], l["x0"]))]
    return out

def ordered_lines(path):
    """side is 0/1 (left/right page) or '0-margin'/'1-margin' for margin notes, which come after the page text."""
    W, H, L = _parse(path)
    if W <= H or not L:  # single page
        return _page_order(L, 0)
    g = gutter(W, L)
    left = [l for l in L if (l["x0"] + l["x1"]) / 2 < g]
    right = [l for l in L if (l["x0"] + l["x1"]) / 2 >= g]
    return _page_order(left, 0) + _page_order(right, 1)
