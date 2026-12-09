# after brief.py was read: take Sol's findings (except the numbers given), missing entries once more, checks, export.  usage: bash tools/vol_c.sh 091 123,45 24   (second list: unsure ones to take)
cd /c/NTH/dejima-dagregisters-pipeline; export PYTHONUTF8=1; v=$1
python tools/apply_review.py $v no=$2 sure=2 yes=$3 | cut -c1-180 | head -9
python tools/headday.py $v write | tail -1; python tools/wankan.py $v; python tools/nenban.py $v; python tools/zoelen.py $v; python tools/unify.py $v; python tools/ships.py $v | cut -c1-400; python tools/jpfix.py $v; python src/qa_validator.py $v | tail -1
python tools/kana.py $v | grep -v 'zh kana: \[\]' | cut -c1-140 | head -5
python tools/jpchars.py $v | grep "^$v" | grep -v "漳\|絓\|蔻\|廈\|籮\|驒\|舢" | cut -c1-60 | head -8
python -c "import sqlite3,sys; D=sqlite3.connect('file:db/pipeline.sqlite?mode=ro',uri=True); print('illegible places (zh):', sum((z or '').count('不清]') for z, in D.execute('select zh_hant_translation from entries where entry_id like ?',('inv%s%%'%sys.argv[1],))))" $v
python tools/leftover.py $v | grep -v "不清\|判読\|原文\|清楚\|\[原\|不明" | cut -c1-110 | head -8
python src/price_check.py $v | tail -1; python src/build_exports.py $v | grep -o "entries.*"
