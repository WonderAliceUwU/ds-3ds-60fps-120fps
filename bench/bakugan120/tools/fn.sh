#!/bin/sh
# print decompiled functions, headers cut
cd <repo>/out/bakugan120/t/repo/out/bakugan120/ghidra/fn
for a in "$@"; do cut -c1-220 $a.c | grep -v '^ *undefined[0-9]* .Var[0-9]*;$' | grep -v '^$'; done
