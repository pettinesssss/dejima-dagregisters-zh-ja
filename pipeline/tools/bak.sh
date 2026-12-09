# copy of the database before a volume goes in.  usage: bash tools/bak.sh 143
cd /c/NTH/dejima-dagregisters-pipeline; python -c "import sqlite3,sys; a=sqlite3.connect('file:db/pipeline.sqlite?mode=ro',uri=True); b=sqlite3.connect('db/pipeline_before_%s.sqlite'%sys.argv[1]); a.backup(b); b.close(); print('copy made', sys.argv[1])" $1
