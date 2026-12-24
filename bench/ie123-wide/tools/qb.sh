# qb.sh core tag name... : the script picture near the start of each game replaced by each name
. out/wide/env.sh; unset WORDS CORE; C=$1 T=$2; shift 2
SCR=$(python3 -c "print(','.join(['A*4,-*46']*4))")
for n in $@; do
(HOOK=$n HG=2 SV=ng2 NOSAVE=1 CORE=out/wide/$C.dylib MODD=mod120wm RET=1.33333 timeout 250 $PY out/wide/newg.py "$SCR" 2$T$n 20 out/wide/st/a2.st.xz > out/wide/r2$T$n.log 2>&1) &
(HOOK=$n HG=1 SV=ng1 NOSAVE=1 CORE=out/wide/$C.dylib MODD=mod120wm RET=1.33333 timeout 250 $PY out/wide/newg.py "$SCR" 1$T$n 20 out/wide/st/a1.st.xz > out/wide/r1$T$n.log 2>&1) & wait; done
