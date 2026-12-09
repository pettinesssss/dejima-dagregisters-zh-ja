# after data/04_reference/terms_NNN.json is written and terms_for.py was run on it: stage 2 (a second time if entries are missing), checks, Sol's review.  usage: bash tools/vol_b.sh 091
cd /c/NTH/dejima-dagregisters-pipeline; export PYTHONUTF8=1; v=$1
python src/run_stage.py s2 $v --batch | tail -1
python tools/langfix.py $v
python src/run_stage.py s2 $v --batch | tail -1
python src/run_stage.py s2 $v --batch | tail -1
python src/qa_validator.py $v | tail -1
python src/build_exports.py $v | cut -c1-250 | tail -1
python tools/sol_review.py $v > data/05_sol/review$v.txt 2>&1; grep -E "findings|FAILED|BAD" data/05_sol/review$v.txt
python tools/brief.py $v
