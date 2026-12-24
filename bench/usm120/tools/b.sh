.venv/bin/python games/usm/notes/build_codes.py 4 --labels && grep -v "^#\|^$" games/usm120/codes.txt | sed 's/ *#.*//' > out/new.txt
