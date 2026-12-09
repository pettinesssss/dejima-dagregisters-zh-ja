# dates and first cut of a volume whose weekday stands alone above each day.  usage: bash tools/start.sh 157 1746-11-03 9 63 1747-10-25   (dates are only shown first; add "write" to cut; last word 35.6-46.4 = leave the weekdays of the Deshima log out)
cd /c/NTH/dejima-dagregisters-pipeline; export PYTHONUTF8=1; v=$1
if [ "$6" != write ]; then python tools/wday.py $v $2 $3 $4 $6 | cut -c1-100; exit; fi
python tools/wday.py $v $2 $3 $4 $7 write | tail -1; python tools/textx_scan.py $v $3-$4 0,0 | tail -1 | cut -c1-120; bash tools/cutlook.sh $v $2 $5 $3 $4 0,0,0.86 2>&1 | tail -3 | cut -c1-200; python tools/headonly.py $v | tail -2 | cut -c1-200; python tools/elist.py $v
