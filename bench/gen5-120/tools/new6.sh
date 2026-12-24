cd "$(dirname "$0")"; export G=$1
./py shake.py map box > w_$1.txt 2>&1
./py rev.py map box shop dex pre card >> w_$1.txt 2>&1
