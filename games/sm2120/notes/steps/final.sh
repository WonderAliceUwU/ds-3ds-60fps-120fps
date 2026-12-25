#!/bin/zsh
# The final pass: final.sh 1|2 (two halves, for two emulators at a time) > a file. Makes the states first with states.py.
cd ${0:A:h}/../../../..
b() { .venv/bin/python tools/bench120.py sm2120 "$@" | grep -v "own?\|before, flash" | cut -c1-330 }
n=games/sm2120/notes/steps
P="RIGHT*60 RIGHT+B*20 RIGHT*40 A*8 _*12 A*8 _*12 X*8 _*20 Y*20 LEFT*60 _*20 UP*40 _*60 B*20 _*60 L*40 _*60"
if [[ $1 == 1 ]] {
  for s in street thugs ch01 ch02 ch03 ch04 ch05p ch06; do b rate $s "$P"; b shake $s "$P"; done
  .venv/bin/python $n/rnd.py 900 0 thugs ch05p ch07p ch09 ch11 ch13 ch12p ch04 ch01 | cut -c1-330
  for s in 1 2 3; do b random ch01 $s --secs 40; b random menu $s --secs 40; done
  for s in ch01 menu; do b gl $s "$P"; done; .venv/bin/python $n/others.py
} else {
  for s in ch07p ch08 ch09 ch10p ch11 ch12p ch13; do b rate $s "$P"; b shake $s "$P"; done
  for s in menu select intro ch05 ch07 ch10 ch12; do b rate $s "_*100 B*4 _*100"; done
  .venv/bin/python $n/traj.py run leftwall runjump jumpH swing fight | cut -c1-330; .venv/bin/python $n/slow.py run jumpH fight swing | cut -c1-200
  .venv/bin/python $n/events.py 600 3 thugs ch01 ch07p ch11 ch13 ch04
  for s in 1 2 3; do b random ch07p $s --secs 40; b random mg02 $s --secs 40; done
  for s in ch07p mg02; do b gl $s "$P"; done; .venv/bin/python $n/others.py long
}
