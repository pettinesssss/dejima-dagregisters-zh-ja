"""data/02_parsed_entries/invNNN.json -> entries table. usage: python load_db.py 068 [--reset]
Existing rows are kept unless the HTR text changed or --reset is given. need_jp from config/jp_coverage.tsv."""
import json, sys, datetime as dt
from common import ROOT, db
inv, reset = sys.argv[1], "--reset" in sys.argv
cov = [l.split("\t")[:2] for l in (ROOT / "config/jp_coverage.tsv").read_text(encoding="utf-8").splitlines()[1:] if l.strip()]
c = db()
if reset:
    c.execute("DELETE FROM entries WHERE inv_nr=?", (inv,))
new = kept = 0
for i, e in enumerate(json.loads((ROOT / "data/02_parsed_entries" / ("inv%s.json" % inv)).read_text(encoding="utf-8"))):
    raw = "\n".join(l["t"] for l in e["lines"])
    margin = json.dumps([k + 1 for k, l in enumerate(e["lines"]) if l["m"]])
    old = c.execute("SELECT raw_htr, normalized_date FROM entries WHERE entry_id=?", (e["entry_id"],)).fetchone()
    if old and old["raw_htr"] == raw and old["normalized_date"] == e["date"]:
        c.execute("UPDATE entries SET seq=? WHERE entry_id=?", (i, e["entry_id"]))
        kept += 1
        continue
    need = int(not any(a <= (e["date"] or "1655") <= b for a, b in cov))
    c.execute("INSERT OR REPLACE INTO entries(entry_id,seq,inv_nr,type,scan_start,scan_end,image_url,normalized_date,date_confidence,need_jp,raw_htr,margin_lines)"
              " VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
              (e["entry_id"], i, inv, e["type"], e["scan_start"], e["scan_end"], e["image_url"], e["date"], e["date_conf"], need, raw, margin))
    new += 1
c.commit()
print("new/changed", new, "kept", kept, "need_jp", c.execute("SELECT sum(need_jp) FROM entries WHERE inv_nr=?", (inv,)).fetchone()[0])
