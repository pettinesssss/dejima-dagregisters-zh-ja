# cand.py shortened: entries and the lines where a day may begin.  usage: bash tools/cands.sh 143 1732-11-07 1733-10-27
cd /c/NTH/dejima-dagregisters-pipeline
python tools/cand.py $1 $2 $3 | awk '/^=====/{print} /^ /{ if ($0 ~ /[Dd]ag|^ +[0-9]+ [0-9]{1,2}[:=„.]{1,2}[eoznrsd ]|^ +[0-9]+ [0-9]{1,2} ?d|^ +[0-9]+ [Pp][=:„.]?[mr]|rimo/ && $0 !~ /p[„=:]s|stux|Catt|picol|voeten/) print}' | cut -c1-82
