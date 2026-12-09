"""Plain text of Japanese Wikipedia pages (names of historical people only).  usage: jawiki.py 吉雄耕牛 長崎奉行:17[34]\d   (after ':' only lines that match)"""
import json, re, sys, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding="utf-8")
for a in sys.argv[1:]:
    t, _, r = a.partition(":"); u = "https://ja.wikipedia.org/w/api.php?" + urllib.parse.urlencode({"action": "query", "prop": "extracts", "explaintext": 1, "format": "json", "redirects": 1, "titles": t})
    for p in json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60))["query"]["pages"].values():
        x = p.get("extract", "NONE"); print("===", t); print("\n".join(l for l in x.split("\n") if re.search(r, l))[:3500] if r else x[:900])
