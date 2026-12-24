#!/bin/zsh
# runall.sh script args... : one process per stage, 6 at a time
s=$1; shift
for z in 11 12 13 21 22 23 31 32 33 41 42 43 51 52 53 61 62 63 71 72 73 81 82 83; do echo z$z; done | xargs -P 10 -I{} sh -c "./py $s {} $* > out_{}.txt 2>&1"
for z in 11 12 13 21 22 23 31 32 33 41 42 43 51 52 53 61 62 63 71 72 73 81 82 83; do cat out_z$z.txt | grep -v "0207D[3-6]\|023FFC3C" | cut -c1-150 | head -${H:-5}; done
