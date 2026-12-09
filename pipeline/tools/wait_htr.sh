# waits until a volume is transcribed.  usage: bash tools/wait_htr.sh 096
cd /c/NTH/dejima-dagregisters-pipeline/data/01_raw_htr; n=$(awk -F'\t' -v n=$((10#$1)) '$2==n{print $4}' /c/NTH/資料/1.04.21_日記*.tsv)
until [ "$(ls inv$1/*.xml 2>/dev/null | wc -l)" -ge "$n" ]; do sleep 20; done; echo "$1 ready, $n scans"; date
