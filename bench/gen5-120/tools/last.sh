cd "$(dirname "$0")"; export G=$1; A="main party bag dex card save opt map box name shop entry"
[ $1 = black ] && F="route1 city surf" || F="castelia surf nimbasa"
D=LEFT; 
echo "== shake"; ./py shake.py $A; ./py shake.py -a 2 map box party
echo "== reversals"; ./py rev.py pre $A
echo "== flashes"; GL=1 ./py glf.py title walk pre $A 2>/dev/null
echo "== OpenGL"; GL=1 ./py glb.py title walk surf pre $A 2>/dev/null
echo "== field with and without menus"; ./py fld.py 4 $F
echo "== battle"; ./py bcmp.py $D 4
echo "== start, continue, reset"; ./py final.py
echo "== 60"; ./py hz60.py main bag map box pre
echo "== end"
