# first look at a new volume: front pages in short, columns, date lines.  usage: bash tools/open.sh 093 [pages to look at]
cd /c/NTH/dejima-dagregisters-pipeline; export PYTHONUTF8=1; v=$1; n=$(ls data/01_raw_htr/inv$v | wc -l); echo "$v: $n scans, $(python -c "
import glob
for l in open(glob.glob('C:/NTH/資料/1.04.21_日記*.tsv')[0],encoding='utf-8'):
    p=l.split(chr(9))
    if p[1]=='$((10#$v))': print(p[2])")"
python tools/peek.py $v 1-${2:-24} 3 | cut -c1-72 | awk '/^##/{h=$0;k=0;next}{k++; if(k<3) print h" |"$0; h=""}'
python tools/peek.py $v $((n-4))-$n 2 | cut -c1-72
python tools/xhist.py $v $((n/4))-$((n-5)); python tools/dupscans.py $v | tail -5; echo "-- page $((n/2))"
python tools/peek.py $v $((n/2)) 300 | cut -c1-66 | awk 'NR<14 || ($1>"0.5" && m++<10)'
