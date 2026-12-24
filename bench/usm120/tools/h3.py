import sys;sys.path.insert(0,'out')
import hang
a=sys.argv[:]; sys.argv=['soak.py','55']
src=open('out/soak.py').read().split('with T(4)')[0]; exec(src)
hang.show(hang.dump(a[4],a[3],'c.txt',str(float(a[3])+.1),keys(int(a[2]),55),a[1],'h3'+a[1]))
