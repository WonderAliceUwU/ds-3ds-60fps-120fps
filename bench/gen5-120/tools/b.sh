#!/bin/sh
cd <repo>
g=${1:-black}
for b in "build_codes.py $g 4" "build_battle.py $g" "build_menu.py $g"; do .venv/bin/python games/black/notes/$b 2>&1 | grep -v wrote; done
