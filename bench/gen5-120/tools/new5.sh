cd "$(dirname "$0")"; export G=$1
./py shake.py map box name shop entry > w_$1.txt 2>&1
./py rev.py map box name shop entry >> w_$1.txt 2>&1
GL=1 ./py glf.py map box name shop entry 2>/dev/null | grep software >> w_$1.txt
GL=1 ./py glk.py map box name shop entry 2>/dev/null >> w_$1.txt
