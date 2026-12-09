# split a volume and show what is left to do by hand.  usage: bash tools/cutlook.sh 124 1712-10-20 1713-11-07 23 164 0.155,0.533,0.840
cd /c/NTH/dejima-dagregisters-pipeline; export PYTHONUTF8=1
bash tools/split.sh $1 $2 $3 $4 $5 $6 - | grep -v "^cut" | cut -c1-500 | tail -30; cp data/02_parsed_entries/inv$1.json data/inv$1_before_ops.json
python tools/gaps.py $1
python - $1 <<'P'
import json, re, sys
sys.stdout.reconfigure(encoding="utf-8")
for e in json.load(open("data/02_parsed_entries/inv%s.json" % sys.argv[1], encoding="utf-8")):
    if e["date"] and len(e["lines"]) > 250:  # perhaps the log kept on Deshima during the court journey
        print("LONG", e["date"], len(e["lines"]))
        for k, l in enumerate(e["lines"]):
            if not l["m"] and (re.match(r"\W{0,3}\d{1,2}\W{1,4}[^\d\W]", l["t"]) and re.search(r"d\W{0,3}o|_\W{0,3}o|den\b|deze[rn]|deser", l["t"][:22]) or re.match(r"(?i)\W*(?:p\W{0,3}(?:r|mo|ro|m)\W|dag\w*lij\w+|aant|aent|(?:maan|ding|woens|donder|vrij|satur|son|zon)+d)", l["t"])): print(k, l["t"][:60])
P
