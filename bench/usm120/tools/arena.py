import sys; sys.path.insert(0,'out'); from io_ import *
for s in ('slots','suburb'):
    h.host('ar'+s,3,'--state-in',h.state(s),'--dump','2.5')
    f=glob.glob(f'{h.OUT}/ar{s}_*.ram')[0]; d=np.fromfile(f,'<u4')[:0x100000]; os.remove(f)
    b=0x3FFDA0//4; print(s,'lo',[hex(x) for x in d[b:b+9]],'hi',[hex(x) for x in d[b+9:b+18]])
    m=d[0x3D8000//4:0x400000//4]; nz=np.nonzero(m)[0]*4+0x23D8000; print([hex(x) for x in nz[:6]],[hex(x) for x in nz[nz>0x23D89A4][:6]], len(nz))
