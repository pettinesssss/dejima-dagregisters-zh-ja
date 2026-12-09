# whole split of a volume.  usage: bash tools/split.sh 092 1678-11-04 1679-10-24 13 63 0.12,0.55,0.875 1-12      (first scan, last scan, text_x or -, skip or -)
cd /c/NTH/dejima-dagregisters-pipeline; export PYTHONUTF8=1
[ "$6" != - ] && python tools/cfg.py text_x $1 $6 >/dev/null; [ "$7" != - ] && python tools/cfg.py skip $1 $7 > /dev/null
python src/ingest.py $1 $2 $3 $4 $5 "zzzz" --geom --margins > data/ingest_$1.log 2>&1; grep -iE "entries|error|Traceback|days" data/ingest_$1.log | tail -3 | cut -c1-300
python tools/first_day.py $1 | grep -v "^first"
grep -q "\"$1\"" config/edit_days.json && python tools/edit_days.py $1 | tail -2
python tools/autosplit.py $1 $2
python tools/missing.py $1 $2 $3 | grep -E "missing|^long" | cut -c1-900
