# front of a volume, start positions, one page in the middle, last scans.  usage: bash tools/op2.sh 111
cd /c/NTH/dejima-dagregisters-pipeline; export PYTHONUTF8=1
bash tools/o.sh $1 | cut -c1-150; N=$(ls data/01_raw_htr/inv$1/*.xml | wc -l); python tools/pg.py $1 $((N-5)),$((N-4)),$((N-3)),$((N-2)),$((N-1)),$N 5 | cut -c1-100
