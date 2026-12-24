#!/bin/zsh
# all.sh steps seed areas... : mk.py on each, 5 at a time
N=$1; S=$2; shift 2; i=0
for a in "$@"; do ./py mk.py lv$a $S $N > o/all_$a 2>&1 & i=$((i+1)); [ $((i%6)) = 0 ] && wait; done; wait
for a in "$@"; do cut -c1-620 o/all_$a; done
