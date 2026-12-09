# vol_a's log for judging: summary, CHECK rows with our weekday, names part.  usage: bash tools/namesview.sh 142
cd /c/NTH/dejima-dagregisters-pipeline; export PYTHONUTF8=1; n=$(grep -n "=== names" data/vol_a_$1.log | cut -d: -f1)
head -$n data/vol_a_$1.log | grep -E "answered|batch|read|FAILED|Error|put into" | cut -c1-200
python - $1 <<'P'
import datetime, re, sys
W = {"maan": 0, "maen": 0, "ding": 1, "dins": 1, "dijn": 1, "woen": 2, "woon": 2, "dond": 3, "vrij": 4, "vrij": 4, "vryd": 4, "satu": 5, "sate": 5, "zatu": 5, "sond": 6, "zond": 6, "dond": 3}
for l in open("data/vol_a_%s.log" % sys.argv[1], encoding="utf-8"):
    if l.startswith("CHECK"):
        p = l.split(); w = datetime.date.fromisoformat(p[3]).weekday(); t = l.split("|")[1].lower(); m = re.search("|".join(W), t[:60])
        print(("same weekday" if m and W[m[0]] == w else "LOOK        "), p[2], p[3], "model", p[4], t[:50] if not (m and W[m[0]] == w) else "")
P
tail -n +$n data/vol_a_$1.log
