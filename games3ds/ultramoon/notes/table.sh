#!/bin/sh
# check.py over places.txt, lines $1..$2 (not counting the comment)
cd "$(dirname "$0")"
grep -v '^#' places.txt | sed -n "$1,$2p" | while IFS='|' read -r n s k; do
  printf '%-20s ' "$n"; python check.py $(echo $s) "$(echo $k)" $3 </dev/null
done
