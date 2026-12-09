"""Take wrong automatic spellings out of terms_NNN.json again. usage: unauto.py 094 ginseijmon Sussimi"""
import json, sys
P = "C:/NTH/dejima-dagregisters-pipeline/data/04_reference/terms_%s.json" % sys.argv[1]; J = json.load(open(P, encoding="utf-8")); n = 0
for k in list(J["variants"]):
    a = [x for x in J["variants"][k] if not any(x.lower().startswith(b.lower()) for b in sys.argv[2:])]; n += len(J["variants"][k]) - len(a)
    J["variants"][k] = a
    if not a: del J["variants"][k]
json.dump(J, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("out", n)
