import sys; sys.path.insert(0,'out'); from act import *
h.host('tm',9.2,'--state-in',h.state('suburb'),'--keys','20:1:.1','--dump','1,3,5,7,9',arm9='2')
f=sorted(glob.glob(f'{h.OUT}/tm_*.ram')); D=np.array([np.fromfile(x,'<i4')[:0x100000] for x in f]).astype(np.int64); [os.remove(x) for x in f]
d=np.diff(D,axis=0); m=(np.abs(d-d[0]).max(0)<=np.abs(d[0])*.03+2)&(np.abs(d[0])>=8)&(np.abs(D[0])<1<<26)
for i in np.nonzero(m)[0][:60]: print(hex(0x2000000+4*int(i)),D[:,i].tolist())
fl=D.astype(np.int32).view(np.float32) if False else None
