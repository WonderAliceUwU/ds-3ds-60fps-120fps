A="A*4 _*20"; 
./py go.py - lang "_*840" 420 o/m1.png
./py go.py lang t1 "A*6 _*120 A*6 _*120 START*6 _*120 A*6 _*120 A*6 _*120 A*6 _*120" 90 o/m2.png
./py go.py t1 g1 "A*6 _*100 A*6 _*100 A*6 _*100 A*6 _*100 A*6 _*100 A*6 _*100 A*6 _*100 A*6 _*100 A*6 _*200" 90 o/m3.png
S=""; for i in {1..24}; do S="$S A*6 _*64"; done; ./py go.py g1 g2 "$S START*6 _*120" 200 o/m4.png
S=""; for i in {1..110}; do S="$S A*4 _*20"; done; ./py go.py g2 g3 "$S" 265 o/m5.png
./py go.py g3 room "A*4 _*40 A*4 _*40 A*4 _*40 A*4 _*40 A*4 _*40 _*30 DOWN*90 RIGHT*60 _*30" 38 o/m6.png
