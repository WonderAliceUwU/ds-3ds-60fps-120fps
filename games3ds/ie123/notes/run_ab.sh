#!/bin/sh
# even120.py for both fields, normal and with a slower emulated CPU (passes that miss VBlanks), 3 jobs at a time.
# Usage: run_ab.sh "<cpu list>" [n60]   (SC=script, V=1 full report)
cd "$(dirname "$0")" || exit 1
PY=../../../.venv/bin/python; H=../../../out/ie123/hz120; N=${2:-60}
export IE_HZ120=1 IE_INTERP120=1
$PY -c "import even120 as e;e.words('1');e.words('2')" || exit 1
for c in $1; do
  ( $PY even120.py $H/field_m2boot.st "$N" "${SC:-RIGHT+B*60}" --game 2 --tag ie2_$c --cpu "$c" > $H/ab_ie2_$c.txt 2>&1
    $PY even120.py $H/field_rf.st "$N" "${SC:-RIGHT+B*60}" --tag ie1_$c --cpu "$c" > $H/ab_ie1_$c.txt 2>&1 ) &
done
wait
for c in $1; do for g in ie1 ie2; do echo "== $g cpu $c %"; [ -n "$V" ] && cut -c1-170 $H/ab_${g}_$c.txt; $PY -c "import even120 as e;e.pace('${g}_$c')"; done; done
