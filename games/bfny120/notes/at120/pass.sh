# pass.sh codes seconds lanes: the final pass, short random play in the 29 parts of the 22 missions, original and codes. One line each
c=$1; s=$2; n=$3
ls out/bfny120/st | sed -n 's/^\(p[0-9]*_[0-9]\)\.mln$/\1/p' | xargs -P $n -I{} python tools/bench120.py bfny120 random {} 3 --secs $s --codes $c 2>&1 | grep -v "^   before"
