import sys;sys.path.insert(0,'out')
import hang,struct
a=sys.argv[:]; sys.argv=['soak.py','55']
exec(open('out/soak.py').read().split('with T(4)')[0])
b=hang.dump(a[4],a[3],'c.txt',str(float(a[3])+.1),keys(int(a[2]),55),a[1],'hs'); open('out/usm/hs.bin','wb').write(b); hang.show(b)
