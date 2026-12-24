S=$PWD; H=$S/../../../../ds-60fps-spongebob-120/out/sb/t/gl/b/host
for a in "$@"; do for c in "1 orig $S/none.txt" "0 c120 $S/c.txt"; do set -- $c
REFRESH=$1 ARM9X=4 timeout 50 $H "$ROM" --secs 4 --state-in $S/st/$a.mln --codes $3 --clip 0.1:4 --clipout $S/o/g_$a.$2 --out $S/o/gl_$2 </dev/null 2>&1 | grep -iE "gl error|abort|assert" | head -2; done; done
