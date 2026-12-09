# the rest of vol_a.sh for a volume that is already in the database and whose amounts Sol has read.  usage: bash tools/vol_a2.sh 132
cd /c/NTH/dejima-dagregisters-pipeline; export PYTHONUTF8=1; v=$1
python src/run_stage.py s1 $v --batch | tail -12
python src/run_stage.py s1 $v --batch | tail -3
python tools/after_s1.py $v
python tools/sol_illegible.py $v | tail -3  # lines the model called illegible, read again by Sol
echo "=== names"; python tools/names.py $v auto
