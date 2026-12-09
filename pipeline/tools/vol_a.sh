# after the split is right: database, Sol's reading of amounts, stage 1, names.  usage: bash tools/vol_a.sh 091
cd /c/NTH/dejima-dagregisters-pipeline; export PYTHONUTF8=1; v=$1
python src/load_db.py $v
python tools/sol_numbers.py $v | tail -3
python src/run_stage.py s1 $v --batch | tail -3
python src/run_stage.py s1 $v --batch | tail -3
python tools/after_s1.py $v
python tools/sol_illegible.py $v | tail -3  # lines the model called illegible, read again by Sol
echo "=== names"; python tools/names.py $v auto
