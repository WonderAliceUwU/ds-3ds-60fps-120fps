# rt.sh "<targets>" "<k:g:state:script:id> ..." : steps of animated sheets asked per VBlank, by caller (0x1B1818)
. out/wide/env.sh; unset WORDS CORE
for T in ${=1}; do for q in ${=2}; do IFS=: read k g st s id <<< $q; (RATE=1 SV=$k CORE=out/wide/pic2.dylib MODD=mod120wm FROM=mod120wm TO=$T $PY out/wide/town.py $g out/wide/st/$st.st.xz x$k "$s" ${id:-5E} > out/wide/rt_$k.log 2>&1)& done; wait
for q in ${=2}; do k=${q%%:*}; echo "== $T $k"; grep "rate\|Err\|unexp" out/wide/rt_$k.log; done; done
