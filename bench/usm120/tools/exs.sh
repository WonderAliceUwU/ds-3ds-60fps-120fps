export PYTHONPATH=out
S=1 NS=190,200,215 .venv/bin/python out/exact.py fight > out/e1 &
.venv/bin/python out/exact.py walk swing > out/e2 & wait
.venv/bin/python out/exact.py wall > out/e3 & .venv/bin/python out/exact.py venom > out/e4 & wait
cat out/e1 out/e2 out/e3 out/e4
