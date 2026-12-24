import sys; sys.path.insert(0,'out'); from act import *
D={}
for s in ('chinatown','park','suburb','football'):
    h.host('lv',.3,'--state-in',h.state(s),'--dump','.2',arm9='2'); f=glob.glob(f'{h.OUT}/lv_*.ram')[0]; D[s]=np.fromfile(f,'<i4')[:0x100000]; os.remove(f)
A=np.array(list(D.values())); lo=slice(0x140000//4,0x160000//4)
B=A[:,lo]; m=(B>=0).all(0)&(B<64).all(0)&np.array([len(set(B[:,i]))==4 for i in range(B.shape[1])])
for i in np.nonzero(m)[0]: print(hex(0x2140000+4*int(i)),B[:,i].tolist())
import re
for s,d in D.items():
    b=d.tobytes(); print(s,sorted({m.group().decode() for m in re.finditer(rb'[ -~]{5,40}',b[0x155000:]) if re.search(rb'(?i)level|\.lvl|thug|suburb|park|china|foot',m.group())})[:20])
