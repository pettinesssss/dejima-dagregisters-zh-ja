# junk lists whose numbers were lost: Sol reads the rows again, the entries are corrected and translated again.  usage: bash tools/redo_lists.sh 103 entry,entry
cd /c/NTH/dejima-dagregisters-pipeline; export PYTHONUTF8=1
python tools/sol_numbers.py $1 only=$2 | tail -1
python - $1 $2 <<'P'
import sys
sys.path.insert(0, "src")
from common import db
c = db()
for e in sys.argv[2].split(","): c.execute("update entries set status='pending', corrected_dutch=null, zh_hant_translation=null, jp_translation=null where entry_id=?", (e,))
c.commit()
P
python src/run_stage.py s1 $1 --only $2; python src/run_stage.py s2 $1 --only $2; ONLY=$2 python tools/apply_review.py $1 | head -1; python tools/jpfix.py $1; python src/qa_validator.py $1 | tail -1; python src/build_exports.py $1 | grep -o "entries.*"
