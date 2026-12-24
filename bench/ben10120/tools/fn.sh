#!/bin/sh
cd <repo>/out/ben10120/ghidra/fn
for a in "$@"; do cut -c1-200 $a.c | grep -v '^ *undefined[0-9]* .Var[0-9]*;$' | grep -v '^ *[a-z0-9]* [a-z]*Var[0-9]*;$'| grep -v '^$'; done
