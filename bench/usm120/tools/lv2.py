import sys; sys.path.insert(0,'out'); from act import *
h.host('l2',6.2,'--state-in',h.state('levels'),'--keys','1:20:.15,3:20:.15','--dump','.9,2.9,4.9,6.1',arm9='2')
f=sorted(glob.glob(f'{h.OUT}/l2_*.ram')); D=np.array([np.fromfile(x,'<i4')[:0x100000] for x in f]); open('out/l2.bin','wb').write(open(f[0],'rb').read()); [os.remove(x) for x in f]
d=np.diff(D,axis=0); m=(np.abs(d[0])==np.abs(d[1]))&(d[0]==d[1])&(d[0]!=0)&(np.abs(d[0])<100)&(d[2]==0)
for i in np.nonzero(m)[0]: print(hex(0x2000000+4*int(i)),D[:,i].tolist())
b=D.view(np.int8).reshape(4,-1).astype(int); d=np.diff(b,axis=0); m=(d[0]==d[1])&(np.abs(d[0])==1)&(d[2]==0)
print([(hex(0x2000000+int(i)),b[:,i].tolist()) for i in np.nonzero(m)[0]][:40])
