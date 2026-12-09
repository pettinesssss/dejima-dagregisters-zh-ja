# first look at a new volume, short.  usage: bash tools/look.sh 123
cd /c/NTH/dejima-dagregisters-pipeline; export PYTHONUTF8=1; v=$1; n=$(ls data/01_raw_htr/inv$v/*.xml | wc -l)
awk -F'\t' -v n=$((10#$v)) '$2==n{print $2,$3,$4}' /c/NTH/資料/1.04.21_日記*.tsv
python tools/heads.py $v 1-45 0.15 | cut -c1-62 | grep -v " 0 | *||"; echo ----; python tools/heads.py $v $((n-9))-$n 0.15 | cut -c1-80
bash tools/op2.sh $v | grep -E "^starts" | tail -1 | tr ' ' '\n' | awk -F: '$2>60' | tr '\n' ' '; echo
